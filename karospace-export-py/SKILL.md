---
name: karospace-export-py
description: Inspect spatial transcriptomics `.h5ad` datasets and scaffold KaroSpace export examples with sensible defaults. Use when Codex needs to onboard a new dataset into KaroSpace, choose section keys and color columns, diagnose `obsm` compatibility issues such as `umap` vs `X_umap`, or generate packaged binary-sidecar example scripts for the KaroSpace repo.
---

# KaroSpace Export Py

## Overview

Inspect a dataset first, then choose viewer defaults that are readable on first load and cheap to maintain. Reuse the helper script in `scripts/inspect_h5ad.py` and the heuristics in `references/heuristics.md` instead of rediscovering the same conventions each time.

## Workflow

1. Run `scripts/inspect_h5ad.py <path-to-h5ad>` to inspect shape, `obs`, `obsm`, `uns`, and candidate columns.
2. Read `references/heuristics.md` when selecting:
   - section key
   - primary and additional color columns
   - metadata columns
   - output file names
   - analysis groupings
3. Run `scripts/scaffold_example.py` to generate the initial packaged example script once you have chosen the dataset slug, section key, color columns, and metadata columns.
4. Keep the exporter shape consistent with existing packaged examples:
   - set `KMP_WARNINGS`, `NUMBA_CACHE_DIR`, and `MPLCONFIGDIR`
   - use `load_spatial_data(...)`
   - write both sidecar HTML and `.karospace`
   - use binary sidecar gene storage by default
5. Compile-check the new example with `python -m py_compile <script>`.

## Required Checks

- Verify that spatial coordinates exist, usually in `adata.obsm["spatial"]`.
- Verify whether UMAP is exposed as `adata.obsm["X_umap"]`.
- If only `adata.obsm["umap"]` exists, call that out explicitly because current KaroSpace loader logic checks `X_umap`.
- Prefer moderate-cardinality primary colors. Do not default to the noisiest label unless the user clearly wants that.
- Prefer section keys that correspond to samples, slides, or FOV-like units. Avoid grouping an entire dataset into one giant section unless that is intentional.

## Export Script Pattern

Use packaged binary-sidecar exports as the default unless the user asks for plain HTML only.

Recommended output pattern:
- `<dataset-slug>-binary-sidecar.html`
- `<dataset-slug>-binary.karospace`
- `<dataset-slug>-binary.genes.json`

Recommended defaults:
- `spot_size="auto"`
- `downsample=10_000_000`
- `theme="light"`
- `gene_storage="sidecar"`
- `gene_sidecar_format="binary-v1"`
- `gene_encoding="auto"`
- `gene_value_encoding="uint16"` unless the dataset is clearly low-range and the smaller encoding is a deliberate choice
- `gene_sidecar_shard_size=16`

## Validation

- Run `python -m py_compile` on every generated example script.
- If you add or edit helper scripts in this skill, run them on a real `.h5ad` file to verify output.
- When answering the user, state what you created, the key defaults you chose, and whether you ran a full export or only a compile check.

## Resources

### scripts/

- `inspect_h5ad.py`: print dataset shape, keys, and ranked candidate section/color columns.
- `scaffold_example.py`: generate a packaged binary-sidecar KaroSpace example script from chosen defaults.

### references/

- `heuristics.md`: selection rules for section keys, color columns, metadata columns, output names, and UMAP compatibility.
