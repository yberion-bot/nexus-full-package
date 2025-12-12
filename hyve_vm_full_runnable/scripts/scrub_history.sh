#!/usr/bin/env bash
# scripts/scrub_history.sh
#
# Mirror-clone a remote repo, remove sensitive files or patterns from history,
# and force-push the cleaned history back to the remote. Uses `git filter-repo`
# if available, otherwise falls back to the BFG repo cleaner (if installed).
#
# Usage:
#   ./scripts/scrub_history.sh <remote-url> [--paths file1,file2] [--replace-text replace.txt]
# Examples:
#   ./scripts/scrub_history.sh https://github.com/yberion-bot/-githealth-current-version.git --paths visual_code_export.txt,id_rsa
#   ./scripts/scrub_history.sh git@github.com:yberion-bot/yberion.git --replace-text scripts/replace-secrets.txt
#
set -euo pipefail

REMOTE_URL=${1:-}
if [ -z "$REMOTE_URL" ]; then
  echo "Usage: $0 <remote-url> [--paths a,b,c] [--replace-text file]"
  exit 2
fi

shift

# parse optional args
PATHS_TO_REMOVE=""
REPLACE_TEXT_FILE=""
while (( "$#" )); do
  case "$1" in
    --paths)
      PATHS_TO_REMOVE="$2"
      shift 2
      ;;
    --replace-text)
      REPLACE_TEXT_FILE="$2"
      shift 2
      ;;
    *)
      echo "Unknown arg: $1"
      exit 2
      ;;
  esac
done

TMPDIR=$(mktemp -d)
echo "Cloning mirror to $TMPDIR"
git clone --mirror "$REMOTE_URL" "$TMPDIR/repo.git"
cd "$TMPDIR/repo.git"

if command -v git-filter-repo >/dev/null 2>&1 || python -m git_filter_repo --help >/dev/null 2>&1; then
  echo "Using git filter-repo"
  # build args
  if [ -n "$PATHS_TO_REMOVE" ]; then
    IFS=',' read -r -a arr <<< "$PATHS_TO_REMOVE"
    for p in "${arr[@]}"; do
      echo "Removing path: $p"
      git filter-repo --invert-paths --path "$p"
    done
  fi
  if [ -n "$REPLACE_TEXT_FILE" ]; then
    echo "Applying replace-text rules from $REPLACE_TEXT_FILE"
    git filter-repo --replace-text "$REPLACE_TEXT_FILE"
  fi
else
  echo "git filter-repo not found. Trying BFG (if available)."
  if ! command -v bfg >/dev/null 2>&1; then
    echo "Neither git-filter-repo nor bfg found. Please install one and re-run."
    exit 3
  fi
  # BFG expects a mirror bare repo
  if [ -n "$PATHS_TO_REMOVE" ]; then
    IFS=',' read -r -a arr <<< "$PATHS_TO_REMOVE"
    for p in "${arr[@]}"; do
      echo "BFG deleting files matching: $p"
      bfg --delete-files "$p" . || true
    done
  fi
  if [ -n "$REPLACE_TEXT_FILE" ]; then
    echo "BFG replacing text via $REPLACE_TEXT_FILE"
    bfg --replace-text "$REPLACE_TEXT_FILE" . || true
  fi
  # run cleanup
  git reflog expire --expire=now --all || true
  git gc --prune=now --aggressive || true
fi

echo "Pushing cleaned mirror back to remote (force)"
git push --mirror "$REMOTE_URL"

echo "Clean push complete. IMPORTANT: Communicate to collaborators to reclone the repo because history was rewritten."
echo "Also rotate any credentials that may have been exposed."

cd - >/dev/null 2>&1 || true
rm -rf "$TMPDIR"

exit 0
