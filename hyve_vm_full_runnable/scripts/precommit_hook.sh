#!/usr/bin/env bash
# scripts/precommit_hook.sh
# Simple pre-commit hook to scan for obvious secrets using the included Python scanner.

PYTHON=${PYTHON:-py}
SCRIPT_DIR=$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)
SCAN_SCRIPT="$SCRIPT_DIR/scan_secrets.py"

echo "Running pre-commit secret scan..."
"$PYTHON" "$SCAN_SCRIPT"
RC=$?
if [ $RC -ne 0 ]; then
  echo "Secret scanner found potential secrets. Commit aborted." >&2
  exit 1
fi

exit 0
