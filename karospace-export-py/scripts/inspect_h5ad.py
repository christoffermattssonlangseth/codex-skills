#!/usr/bin/env python3
"""Inspect a companion-ready h5ad for KaroSpace onboarding."""

from __future__ import annotations

import argparse
from pathlib import Path

import anndata as ad


SECTION_HINTS = ("sample", "slide", "section", "fov", "field", "orig.ident")
COLOR_EXCLUDE_HINTS = ("count", "feature", "percent", "mt", "qc")
COLOR_PREFERRED_HINTS = (
    "celltype",
    "cell_type",
    "subclass",
    "class",
    "cluster",
    "identity",
    "label",
    "pathology",
    "region",
    "module",
)
COLOR_SECTION_PENALTIES = ("sample", "slide", "section", "fov", "field", "orig.ident")


def score_section_column(name: str, nunique: int) -> tuple[int, int, str]:
    lowered = name.lower()
    hint_score = sum(1 for hint in SECTION_HINTS if hint in lowered)
    distance_penalty = abs(nunique - 24)
    return (-hint_score, distance_penalty, lowered)


def score_color_column(name: str, nunique: int) -> tuple[int, int, str]:
    lowered = name.lower()
    exclude_score = sum(1 for hint in COLOR_EXCLUDE_HINTS if hint in lowered)
    preferred_bonus = sum(1 for hint in COLOR_PREFERRED_HINTS if hint in lowered)
    section_penalty = sum(1 for hint in COLOR_SECTION_PENALTIES if hint in lowered)
    readable_penalty = abs(nunique - 16)
    return (exclude_score, section_penalty, -preferred_bonus, readable_penalty, lowered)


def candidate_columns(adata) -> tuple[list[tuple[str, int, str]], list[tuple[str, int, str]]]:
    section_candidates = []
    color_candidates = []
    for col in adata.obs.columns:
        series = adata.obs[col]
        dtype_name = str(series.dtype)
        if dtype_name == "category" or dtype_name.startswith(("string", "object", "bool")):
            nunique = int(series.nunique(dropna=True))
            if nunique >= 2:
                if 2 <= nunique <= 200:
                    section_candidates.append((col, nunique, dtype_name))
                if 2 <= nunique <= 80:
                    color_candidates.append((col, nunique, dtype_name))
    section_candidates.sort(key=lambda item: score_section_column(item[0], item[1]))
    color_candidates.sort(key=lambda item: score_color_column(item[0], item[1]))
    return section_candidates[:12], color_candidates[:12]


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("h5ad_path", help="Path to the .h5ad file to inspect")
    args = parser.parse_args()

    path = Path(args.h5ad_path).expanduser().resolve()
    if not path.exists():
        raise SystemExit(f"File not found: {path}")

    adata = ad.read_h5ad(path, backed="r")
    section_candidates, color_candidates = candidate_columns(adata)

    print(f"path: {path}")
    print(f"shape: {adata.n_obs} cells x {adata.n_vars} genes")
    print(f"obs columns ({len(adata.obs.columns)}): {list(adata.obs.columns)}")
    print(f"obsm keys: {list(adata.obsm.keys())}")
    print(f"uns keys (first 20): {list(adata.uns.keys())[:20]}")
    print()
    print("spatial:")
    print(f"  has spatial: {'spatial' in adata.obsm}")
    print(f"  has X_umap: {'X_umap' in adata.obsm}")
    print(f"  has umap: {'umap' in adata.obsm}")
    print()
    print("section candidates:")
    for name, nunique, dtype_name in section_candidates:
        print(f"  - {name}: {nunique} unique ({dtype_name})")
    print()
    print("color candidates:")
    for name, nunique, dtype_name in color_candidates:
        print(f"  - {name}: {nunique} unique ({dtype_name})")


if __name__ == "__main__":
    main()
