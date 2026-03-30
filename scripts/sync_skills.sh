#!/usr/bin/env bash
set -euo pipefail

MODE="${1:-install}"
REPO_ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
CODEX_SKILLS_ROOT="${CODEX_SKILLS_ROOT:-$HOME/.codex/skills}"

usage() {
  cat <<'EOF'
Usage:
  scripts/sync_skills.sh install
  scripts/sync_skills.sh pull
  scripts/sync_skills.sh list

Modes:
  install  Copy repo skills into ~/.codex/skills
  pull     Copy installed skill versions back into this repo
  list     Print the skill names managed by this repo
EOF
}

skill_dirs() {
  find "$REPO_ROOT" \
    -mindepth 1 \
    -maxdepth 1 \
    -type d \
    ! -name '.git' \
    ! -name 'scripts' \
    -exec test -f '{}/SKILL.md' ';' \
    -print \
    | sort
}

require_rsync() {
  if ! command -v rsync >/dev/null 2>&1; then
    echo "rsync is required" >&2
    exit 1
  fi
}

sync_one() {
  local from="$1"
  local to="$2"
  mkdir -p "$to"
  rsync -a --delete \
    --exclude '__pycache__/' \
    --exclude '.DS_Store' \
    "$from/" "$to/"
}

case "$MODE" in
  install)
    require_rsync
    mkdir -p "$CODEX_SKILLS_ROOT"
    while IFS= read -r skill_dir; do
      skill_name="$(basename "$skill_dir")"
      sync_one "$skill_dir" "$CODEX_SKILLS_ROOT/$skill_name"
      echo "installed $skill_name -> $CODEX_SKILLS_ROOT/$skill_name"
    done < <(skill_dirs)
    ;;
  pull)
    require_rsync
    while IFS= read -r skill_dir; do
      skill_name="$(basename "$skill_dir")"
      installed_dir="$CODEX_SKILLS_ROOT/$skill_name"
      if [[ ! -f "$installed_dir/SKILL.md" ]]; then
        echo "missing installed skill: $skill_name" >&2
        exit 1
      fi
      sync_one "$installed_dir" "$skill_dir"
      echo "pulled $skill_name <- $installed_dir"
    done < <(skill_dirs)
    ;;
  list)
    while IFS= read -r skill_dir; do
      basename "$skill_dir"
    done < <(skill_dirs)
    ;;
  *)
    usage >&2
    exit 1
    ;;
esac
