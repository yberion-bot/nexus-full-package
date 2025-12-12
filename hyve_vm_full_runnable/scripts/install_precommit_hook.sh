#!/usr/bin/env bash
# scripts/install_precommit_hook.sh
# Installs the `scripts/precommit_hook.sh` as the repo's .git/hooks/pre-commit script.

HOOK_SRC="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)/precommit_hook.sh"
HOOK_DEST="$(git rev-parse --show-toplevel 2>/dev/null)/.git/hooks/pre-commit"

if [ ! -f "$HOOK_SRC" ]; then
  echo "precommit hook source not found: $HOOK_SRC" >&2
  exit 2
fi

if [ -z "$HOOK_DEST" ]; then
  echo "Not inside a git repository. Run this from a repo root." >&2
  exit 2
fi

cp "$HOOK_SRC" "$HOOK_DEST"
chmod +x "$HOOK_DEST"
echo "Installed pre-commit hook at $HOOK_DEST"

exit 0
