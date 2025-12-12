# Pre-Push Safety Checklist

Before you push to the GitHub remotes:

- [ ] **Scan for secrets:** Run `python scripts/scan_secrets.py` and ensure no private keys or tokens are found.
- [ ] **Verify `.gitignore`:** Confirm that `.gitignore` includes all files you don't want committed (keys, `.env`, logs, etc.).
- [ ] **Check credentials:** Ensure `GITHUB_TOKEN` is set in your environment and is NOT hardcoded anywhere in the repo.
- [ ] **Test the starter locally:** Run `python vscode_uck_starter.py` and verify Flask API starts and file-watcher runs (or use the GitHub API fallback if `git` is unavailable).
- [ ] **Review recent commits:** Run `git log --oneline -n 10` (if using git CLI) to confirm no sensitive data was committed.
- [ ] **Pre-commit hook installed:** Optionally run `bash scripts/install_precommit_hook.sh` to install the pre-commit secret scanner.
- [ ] **Test push to a branch:** Before pushing to `main`, consider testing push to a separate branch (e.g., `test-push`) to verify authentication and network.

## Safe Push Commands

Once the checklist is complete, you can safely push:

### Option 1: Using local git (preferred if available)
```bash
git add .
git commit -m "Add vscode_uck_starter with auto-commit and GitHub API fallback"
git push origin main
```

### Option 2: Using GitHub API (when git CLI is unavailable)
```bash
export GITHUB_TOKEN="<your_personal_access_token>"
export GITHUB_REPO="yberion-bot/-githealth-current-version"

# Append and push the README via API
python scripts/github_api_push.py \
  --repo "$GITHUB_REPO" \
  --branch main \
  --path README.md \
  --file README.md \
  --message "Update README via API" \
  --tag "v$(date +%Y%m%dT%H%M%SZ)"
```

## After Successful Push

1. Verify the push on GitHub: https://github.com/yberion-bot/-githealth-current-version
2. Inform any collaborators that history was clean (no scrubbing needed this time).
3. If using tags, verify they appear on the GitHub releases page.

## Troubleshooting

**Push fails with authentication error:**
- If using git CLI: Ensure SSH key is configured or credential manager is set up.
- If using API fallback: Verify `GITHUB_TOKEN` is set and has `repo` scope.

**"git not found" error:**
- Install Git for Windows: https://git-scm.com/download/win
- Or, use the GitHub API fallback instead (requires `GITHUB_TOKEN` and `GITHUB_REPO` env vars).

**File not updated on GitHub:**
- Check that the file path is correct (relative to repo root).
- Verify the branch name (default: `main`).
- Run `git ls-remote origin` (if git available) or check the GitHub web UI to confirm the branch exists.

