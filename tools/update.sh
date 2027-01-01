#!/usr/bin/env bash
set -euo pipefail

ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
cd "$ROOT"

require_clean_tree() {
  local status
  if ! status="$(git status --porcelain --untracked-files=all)"; then
    echo "Unable to verify local changes; refusing update." >&2
    exit 2
  fi
  [[ -z "$status" ]] || {
    echo "Local changes detected; refusing to overwrite them." >&2
    exit 2
  }
}

current_branch="$(git branch --show-current)"
if [[ "$current_branch" != "main" ]]; then
  echo "Refusing to update from '$current_branch'. Switch to main first; automatic updates only track origin/main." >&2
  exit 2
fi

require_clean_tree
origin="$(git remote get-url origin)"
case "$origin" in
  https://github.com/binesheb/binesh-os.git|https://github.com/binesheb/binesh-os|git@github.com:binesheb/binesh-os.git|ssh://git@github.com/binesheb/binesh-os.git) ;;
  *) echo "Unexpected origin; refusing update." >&2; exit 2 ;;
esac
previous_head="$(git rev-parse HEAD)"

# Pin the commit just fetched, even if the checkout has a custom tracking refspec.
git fetch --prune origin refs/heads/main
target_head="$(git rev-parse --verify 'FETCH_HEAD^{commit}')"
if ! git merge-base --is-ancestor "$previous_head" "$target_head"; then
  echo "Local main is ahead of or diverged from the fetched main; refusing update." >&2
  exit 2
fi

require_clean_tree
if [[ "$(git branch --show-current)" != "main" || "$(git rev-parse HEAD)" != "$previous_head" ]]; then
  echo "Local branch changed during fetch; refusing update." >&2
  exit 2
fi
git merge --ff-only "$target_head"

if [[ "$(git rev-parse HEAD)" == "$previous_head" ]]; then
  echo "B.I.N.E.S.H. OS is already up to date at $(git rev-parse --short HEAD)."
  exit 0
fi

if ! bash tools/bootstrap.sh; then
  echo "Validation failed after update; rolling back to $(git rev-parse --short "$previous_head")." >&2
  git reset --keep "$previous_head" || { echo "Rollback blocked by working-tree changes; preserve them and review manually." >&2; exit 1; }
  echo "Source rolled back; dependency environment may need repair. Run tools/bootstrap.sh after review." >&2
  exit 1
fi

echo "B.I.N.E.S.H. OS updated and validated at $(git rev-parse --short HEAD)."
