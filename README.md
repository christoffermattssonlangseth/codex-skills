# codex-skills

Source-of-truth repo for custom Codex skills.

## Layout

- Each top-level skill directory contains a `SKILL.md` plus any bundled `agents/`, `scripts/`, `references/`, or `assets/`.
- `scripts/sync_skills.sh` installs the repo skills into `~/.codex/skills` or pulls the installed copies back into the repo.

## Current Skills

- `karospace-companion-sh`
- `karospace-export-py`
- `karospace-r2-uploader`

## Workflow

1. Edit skills in this repo.
2. Run `scripts/sync_skills.sh install` to update `~/.codex/skills`.
3. Commit and push this repo to GitHub.

To refresh the repo from the installed copies, run:

```bash
scripts/sync_skills.sh pull
```
