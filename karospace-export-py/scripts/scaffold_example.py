#!/usr/bin/env python3
"""Generate a packaged KaroSpace binary-sidecar example script."""

from __future__ import annotations

import argparse
import re
from pathlib import Path
from textwrap import dedent


def slugify(value: str) -> str:
    slug = re.sub(r"[^a-z0-9]+", "-", value.lower()).strip("-")
    slug = re.sub(r"-{2,}", "-", slug)
    return slug


def py_list(items: list[str], indent: int = 0) -> str:
    if not items:
        return "[]"
    prefix = " " * indent
    item_prefix = " " * (indent + 4)
    return "[\n" + "".join(f'{item_prefix}"{item}",\n' for item in items) + f"{prefix}]"


def infer_env_var(output_script: Path) -> str:
    stem = output_script.stem.replace("-binary-sidecar-package", "")
    return f"{stem.upper().replace('-', '_')}_H5AD_PATH"


def build_script(
    dataset_path: str,
    env_var: str,
    groupby: str,
    spatial_key: str,
    title: str,
    slug: str,
    primary_color: str,
    additional_colors: list[str],
    metadata_columns: list[str],
) -> str:
    marker_groupby = [primary_color] + additional_colors[:2]
    neighbor_groupby = [primary_color] + additional_colors[:2]
    cluster_de_groupby = [primary_color] + additional_colors[:1]

    return dedent(
        f'''\
        """
        Example usage of KaroSpace with binary sidecar and .karospace export targets.

        This script is configured for the {title} companion-ready h5ad and writes:
        1. an unpacked binary sidecar viewer bundle
        2. a packaged .karospace bundle with matching settings
        """

        import os
        import sys
        from pathlib import Path

        REPO_ROOT = Path(__file__).resolve().parents[1]
        if str(REPO_ROOT) not in sys.path:
            sys.path.insert(0, str(REPO_ROOT))

        os.environ.setdefault("KMP_WARNINGS", "0")
        os.environ.setdefault("NUMBA_CACHE_DIR", "/tmp/numba-cache")
        os.environ.setdefault("MPLCONFIGDIR", "/tmp/karospace-mpl-cache")

        from karospace import export_to_html, load_spatial_data

        H5AD_PATH = os.environ.get(
            "{env_var}",
            "{dataset_path}",
        )

        PRIMARY_COLOR = "{primary_color}"
        ADDITIONAL_COLORS = {py_list(additional_colors, indent=8)}
        SIDECAR_OUTPUT = "{slug}-binary-sidecar.html"
        PACKAGE_OUTPUT = "{slug}-binary.karospace"
        GENE_AUX_PATH = "{slug}-binary.genes.json"

        if not Path(H5AD_PATH).exists():
            raise SystemExit(
                "{title} h5ad not found. Set {env_var} before running "
                "{output_script_name(slug)}."
            )

        dataset = load_spatial_data(
            H5AD_PATH,
            groupby="{groupby}",
            spatial_key="{spatial_key}",
            metadata_columns={py_list(metadata_columns, indent=12)},
        )

        print(f"Loaded {{dataset.n_sections}} sections with {{dataset.n_cells:,}} total cells")
        print(f"Available color columns: {{dataset.obs_columns[:10]}}...")

        common_kwargs = dict(
            color=PRIMARY_COLOR,
            title="{title}",
            min_panel_size=120,
            spot_size="auto",
            downsample=10_000_000,
            theme="light",
            outline_by=None,
            additional_colors=ADDITIONAL_COLORS,
            genes=[],
            use_hvgs=False,
            hvg_limit=50,
            gene_storage="sidecar",
            gene_sidecar_format="binary-v1",
            gene_encoding="auto",
            gene_value_encoding="uint16",
            gene_aux_path=GENE_AUX_PATH,
            gene_sidecar_shard_size=16,
            marker_genes_groupby={py_list(marker_groupby, indent=12)},
            marker_genes_top_n=30,
            neighbor_stats_groupby={py_list(neighbor_groupby, indent=12)},
            neighbor_stats_permutations=0,
            neighbor_stats_seed=42,
            cluster_de_groupby={py_list(cluster_de_groupby, indent=12)},
            cluster_de_top_n=20,
            cluster_de_method="t-test",
            cluster_de_layer=None,
            cluster_de_min_cells=20,
            interaction_markers_groupby=None,
        )

        export_to_html(
            dataset,
            output_path=SIDECAR_OUTPUT,
            **common_kwargs,
        )

        export_to_html(
            dataset,
            output_path=PACKAGE_OUTPUT,
            **common_kwargs,
        )

        print(f"\\nDone! Wrote unpacked binary sidecar viewer: {{SIDECAR_OUTPUT}}")
        print(f"  - gene manifest: {{GENE_AUX_PATH}}")
        print(f"  - shard directory: {{Path(GENE_AUX_PATH).with_suffix('')}}")
        print(f"Wrote packaged binary viewer: {{PACKAGE_OUTPUT}}")
        print(f"  - local opener: {{Path(PACKAGE_OUTPUT).with_suffix('.loader.html')}}")
        print("Share either route:")
        print(f"  - local web server flow: {{SIDECAR_OUTPUT}} + {{GENE_AUX_PATH}} + shard directory")
        print(
            "  - no-install local package flow: "
            f"{{PACKAGE_OUTPUT}} + {{Path(PACKAGE_OUTPUT).with_suffix('.loader.html')}}"
        )
        '''
    )


def output_script_name(slug: str) -> str:
    return f"examples/{slug}-binary-sidecar-package.py"


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("dataset_path", help="Path to the source h5ad")
    parser.add_argument("output_script", help="Where to write the generated example script")
    parser.add_argument("--groupby", required=True, help="obs column used as the section key")
    parser.add_argument("--primary-color", required=True, help="Primary categorical color column")
    parser.add_argument("--title", required=True, help="Human-readable dataset title")
    parser.add_argument("--slug", help="Output slug; defaults to the output script name")
    parser.add_argument("--env-var", help="Override the environment variable name for the dataset path")
    parser.add_argument("--spatial-key", default="spatial", help="obsm key for spatial coordinates")
    parser.add_argument("--additional-colors", nargs="*", default=[], help="Alternate color columns")
    parser.add_argument("--metadata-columns", nargs="*", default=[], help="Metadata columns for section chips")
    args = parser.parse_args()

    output_script = Path(args.output_script).expanduser().resolve()
    slug = args.slug or slugify(output_script.stem.replace("-binary-sidecar-package", ""))
    env_var = args.env_var or infer_env_var(output_script)

    script_text = build_script(
        dataset_path=str(Path(args.dataset_path).expanduser().resolve()),
        env_var=env_var,
        groupby=args.groupby,
        spatial_key=args.spatial_key,
        title=args.title,
        slug=slug,
        primary_color=args.primary_color,
        additional_colors=args.additional_colors,
        metadata_columns=args.metadata_columns,
    )

    output_script.parent.mkdir(parents=True, exist_ok=True)
    output_script.write_text(script_text)
    print(f"wrote: {output_script}")


if __name__ == "__main__":
    main()
