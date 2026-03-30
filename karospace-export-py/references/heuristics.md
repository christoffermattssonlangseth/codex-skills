# KaroSpace Dataset Onboarding Heuristics

## Section Key

Prefer columns that split the data into natural spatial panels:

- best: `sample`, `sample_id`, `slide`, `section`, `fov`, `sample.fov`
- acceptable: `orig.ident` if it behaves like a sample key
- avoid by default: donor-only columns that collapse multiple spatial panels into one section

Target shape:

- usually between 5 and 150 sections
- fewer than 3 sections is often too coarse
- several hundred sections may still be valid, but check whether a coarser sample-level split is better

## Primary Color

Pick a human-readable annotation with moderate cardinality:

- good defaults: cell type, subclass, cluster family, pathology class
- avoid defaulting to extremely fine clusters if a cleaner biological label exists
- avoid numeric QC columns as the initial color

Rule of thumb:

- 5 to 30 categories is usually a good first-load range

## Additional Colors

Include a small set of alternates that help users pivot quickly:

- one biological annotation at a different granularity
- one disease/condition column if present
- one region/module/context column if useful

Try to keep this set to 3 or 4 columns.

## Metadata Columns

Use metadata columns that help filter sections without clutter:

- sample
- slide or FOV
- disease / diagnosis
- anatomical region
- subject or age when useful

Do not dump every `obs` column into metadata chips.

## UMAP Compatibility

Current KaroSpace loader logic expects:

- `adata.obsm["X_umap"]`

If the dataset only has:

- `adata.obsm["umap"]`

call that out and recommend:

```python
adata.obsm["X_umap"] = np.asarray(adata.obsm["umap"][:, :2], dtype=np.float32)
```

## Suggested Analysis Groupings

Keep analysis defaults narrower than display defaults when a dataset is large:

- marker genes: primary color plus 1 or 2 useful alternates
- neighbor stats: primary color plus condition or region columns
- cluster DE: primary color plus one related annotation

## Output Naming

Use lowercase slugs and keep names consistent:

- sidecar HTML: `<slug>-binary-sidecar.html`
- package: `<slug>-binary.karospace`
- gene manifest: `<slug>-binary.genes.json`

Slug rules:

- lowercase
- hyphen-separated
- short but recognizable
