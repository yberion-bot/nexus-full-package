#!/usr/bin/env bash
# scripts/git_init_push.sh
# Automated Git initialization and push script for Hyve VM/UCK starter (Bash version)
# Usage: ./scripts/git_init_push.sh <git-remote-url> [branch] [commit-message]

set -euo pipefail

GIT_REMOTE_URL="${1:-}"
GIT_BRANCH="${2:-main}"
COMMIT_MSG="${3:-Initial commit: Hyve VM v2.1 with UCK kernel, auto-commit watcher, and GitHub API integration}"

if [ -z "$GIT_REMOTE_URL" ]; then
    echo "[Yberion] Error: Git remote URL required"
    echo "Usage: $0 <git-remote-url> [branch] [commit-message]"
    exit 2
fi

REPO_ROOT=$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)

echo "[Yberion] Git Initialization and Push Script"
echo "[Yberion] Repository Root: $REPO_ROOT"
echo "[Yberion] Remote URL: $GIT_REMOTE_URL"
echo "[Yberion] Branch: $GIT_BRANCH"
echo ""

# Step 1: Initialize git repo
echo "[Yberion] Step 1: Initializing git repository..."
cd "$REPO_ROOT"
if [ -d ".git" ]; then
    echo "  ✓ Git repository already initialized"
else
    git init
    git config user.email "noreply@yberion.local"
    git config user.name "Yberion Starter"
    echo "  ✓ Git repository initialized"
fi

# Step 2: Check git status
echo "[Yberion] Step 2: Checking git status..."
STATUS=$(git status --porcelain)
if [ -z "$STATUS" ]; then
    echo "  ⚠ No changes to commit"
    exit 0
fi
FILE_COUNT=$(echo "$STATUS" | wc -l)
echo "  ✓ Found $FILE_COUNT file(s) to stage"

# Step 3: Stage all files
echo "[Yberion] Step 3: Staging all files..."
git add .
STAGED_COUNT=$(git diff --cached --name-only | wc -l)
echo "  ✓ Staged $STAGED_COUNT file(s)"

# Step 4: Commit
echo "[Yberion] Step 4: Creating commit..."
git commit -m "$COMMIT_MSG"
COMMIT_HASH=$(git rev-parse --short HEAD)
echo "  ✓ Commit created: $COMMIT_HASH"

# Step 5: Configure remote
echo "[Yberion] Step 5: Configuring remote..."
if git remote get-url origin >/dev/null 2>&1; then
    echo "  ℹ Removing existing remote"
    git remote remove origin
fi
git remote add origin "$GIT_REMOTE_URL"
echo "  ✓ Remote configured: $GIT_REMOTE_URL"

# Step 6: Rename branch
echo "[Yberion] Step 6: Setting branch name..."
git branch -M "$GIT_BRANCH"
echo "  ✓ Branch set to: $GIT_BRANCH"

# Step 7: Push to remote
echo "[Yberion] Step 7: Pushing to remote..."
if git push -u origin "$GIT_BRANCH"; then
    echo "  ✓ Push successful"
else
    echo "  ✗ Push failed"
    exit 1
fi

# Step 8: Create and push tag
echo "[Yberion] Step 8: Creating initialization tag..."
TAG_NAME="init-v2.1-$(date -u +%Y%m%dT%H%M%SZ)"
git tag -a "$TAG_NAME" -m "Yberion v2.1 initial repository sync"
if git push origin "$TAG_NAME" 2>/dev/null; then
    echo "  ✓ Tag created and pushed: $TAG_NAME"
else
    echo "  ⚠ Tag creation skipped (may require additional permissions)"
fi

echo ""
echo "[Yberion] ✓ Repository initialization complete!"
REPO_URL=$(echo "$GIT_REMOTE_URL" | sed 's/\.git$//')
echo "[Yberion] Verify at: $REPO_URL"
echo ""
