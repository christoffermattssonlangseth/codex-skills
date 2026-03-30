#!/usr/bin/env python3
from __future__ import annotations

import argparse
import json
import re
import shlex
import sys
from pathlib import Path


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Emit staging and R2 upload commands for a KaroSpace viewer bundle."
    )
    parser.add_argument("--repo-root", required=True, help="KaroSpaceSE repo root.")
    parser.add_argument("--html", required=True, help="Path to exported HTML viewer.")
    parser.add_argument(
        "--manifest", required=True, help="Path to exported .genes.json manifest."
    )
    parser.add_argument("--shards", required=True, help="Path to shard directory.")
    parser.add_argument(
        "--stage-name",
        default="",
        help="Optional short name for /tmp/<stage-name>-r2. Defaults to a sanitized HTML stem.",
    )
    parser.add_argument(
        "--include-validation",
        action="store_true",
        help="Also print the optional local validate_viewers_tree block.",
    )
    return parser.parse_args()


def sanitize_name(value: str) -> str:
    value = re.sub(r"[^A-Za-z0-9._-]+", "-", value).strip("._-")
    return value or "viewer-bundle"


def q(path: str) -> str:
    return shlex.quote(path)


def load_manifest(path: Path) -> dict:
    try:
        data = json.loads(path.read_text(encoding="utf-8"))
    except json.JSONDecodeError as exc:
        raise SystemExit(f"Invalid JSON manifest: {path}: {exc}") from exc
    if not isinstance(data, dict):
        raise SystemExit(f"Manifest must be a JSON object: {path}")
    return data


def infer_stage_name(html_path: Path, explicit: str) -> str:
    if explicit:
        return sanitize_name(explicit)
    stem = html_path.stem
    for suffix in ("-sidecar", "_sidecar"):
        if stem.endswith(suffix):
            stem = stem[: -len(suffix)]
            break
    return sanitize_name(stem)


def manifest_mentions_shards(manifest: dict, shard_dir_name: str) -> bool:
    shards = manifest.get("shards")
    if isinstance(shards, dict):
        return any(str(key).startswith(f"{shard_dir_name}/") for key in shards)
    if isinstance(shards, list):
        for item in shards:
            if isinstance(item, dict) and str(item.get("path", "")).startswith(
                f"{shard_dir_name}/"
            ):
                return True
    return False


def main() -> int:
    args = parse_args()
    repo_root = Path(args.repo_root).expanduser().resolve()
    html_path = Path(args.html).expanduser().resolve()
    manifest_path = Path(args.manifest).expanduser().resolve()
    shards_path = Path(args.shards).expanduser().resolve()

    if not repo_root.is_dir():
        raise SystemExit(f"Repo root is not a directory: {repo_root}")
    if not (repo_root / "scripts" / "upload_to_r2.py").is_file():
        raise SystemExit(f"Missing upload script under repo root: {repo_root / 'scripts' / 'upload_to_r2.py'}")
    if not html_path.is_file():
        raise SystemExit(f"Missing HTML viewer: {html_path}")
    if not manifest_path.is_file():
        raise SystemExit(f"Missing gene manifest: {manifest_path}")
    if not shards_path.is_dir():
        raise SystemExit(f"Missing shard directory: {shards_path}")
    if html_path.suffix.lower() != ".html":
        raise SystemExit(f"HTML viewer must end in .html: {html_path}")
    if not manifest_path.name.endswith(".genes.json"):
        raise SystemExit(f"Manifest should end in .genes.json: {manifest_path}")

    manifest = load_manifest(manifest_path)
    manifest_format = str(manifest.get("format", "")).strip()
    if manifest_format and manifest_format != "karospace-gene-sidecar-manifest-v3":
        print(
            f"Warning: unexpected manifest format {manifest_format!r}",
            file=sys.stderr,
        )
    if not manifest_mentions_shards(manifest, shards_path.name):
        print(
            f"Warning: manifest does not obviously reference shard directory {shards_path.name!r}",
            file=sys.stderr,
        )

    stage_name = infer_stage_name(html_path, args.stage_name)
    stage_dir = f"/tmp/{stage_name}-r2"

    print("```bash")
    print(f"cd {q(str(repo_root))}")
    print("")
    print(f"STAGE_DIR={q(stage_dir)}")
    print("")
    print('rm -rf "$STAGE_DIR"')
    print('mkdir -p "$STAGE_DIR"')
    print("")
    print(f"cp {q(str(html_path))} \"$STAGE_DIR/\"")
    print(f"cp {q(str(manifest_path))} \"$STAGE_DIR/\"")
    print("rsync -a --delete \\")
    print(f"  {q(str(shards_path))}/ \\")
    print(f"  \"$STAGE_DIR/{shards_path.name}/\"")
    print("")
    print('python scripts/upload_to_r2.py --viewers-dir "$STAGE_DIR" --dry-run')
    print('python scripts/upload_to_r2.py --viewers-dir "$STAGE_DIR"')
    print("```")

    if args.include_validation:
        print("")
        print("```bash")
        print(f"cd {q(str(repo_root))}")
        print(
            "python -c 'from pathlib import Path; import sys; sys.path.insert(0, \"scripts\"); "
            f"from portal_validation import validate_viewers_tree, format_report; "
            f"print(format_report(validate_viewers_tree(Path(\"{stage_dir}\"))))'"
        )
        print("```")

    return 0


if __name__ == "__main__":
    raise SystemExit(main())
