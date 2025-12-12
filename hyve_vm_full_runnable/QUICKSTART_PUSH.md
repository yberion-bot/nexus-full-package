# Quick Start: Git Push

Three ways to push your workspace to GitHub:

## Option 1: Automated Script (Easiest)

### Windows (PowerShell)

```powershell
.\scripts\git_init_push.ps1 -GitRemoteUrl "https://github.com/yberion-bot/-githealth-current-version.git"
```

### Linux/macOS (Bash)

```bash
bash ./scripts/git_init_push.sh "https://github.com/yberion-bot/-githealth-current-version.git"
```

This handles everything: init, add, commit, remote config, push, and tagging.

---

## Option 2: Manual Git Commands

```powershell
# 1. Initialize git (one-time)
git init
git config user.email "noreply@yberion.local"
git config user.name "Yberion Starter"

# 2. Stage all files
git add .

# 3. Commit
git commit -m "Initial commit: Hyve VM v2.1 with UCK kernel, auto-commit watcher, and GitHub API integration"

# 4. Add remote
git remote add origin https://github.com/yberion-bot/-githealth-current-version.git

# 5. Rename branch (if needed)
git branch -M main

# 6. Push
git push -u origin main

# 7. Create tag (optional)
$tag = "init-v2.1-$(Get-Date -Format 'yyyyMMddTHHmmssZ')"
git tag -a $tag -m "Yberion v2.1 initial sync"
git push origin $tag
```

---

## Option 3: GitHub API Helper (No Git CLI Required)

First, install requests if needed:
```powershell
pip install requests
```

Then set credentials and run:
```powershell
$env:GITHUB_TOKEN = "<your_personal_access_token>"
$env:GITHUB_REPO = "yberion-bot/-githealth-current-version"
py -3 .\scripts\manual_push_init.py
```

---

## Verify Success

After pushing (any method), verify on GitHub:

```
https://github.com/yberion-bot/-githealth-current-version
```

Check for:
- ✓ All files present (README.md, vscode_uck_starter.py, scripts/, etc.)
- ✓ Commit history (at least one commit)
- ✓ Tag (init-v2.1-...) in Releases page
- ✓ Branch is `main`

---

## Get Your GitHub PAT (for API option)

1. Visit: https://github.com/settings/tokens/new
2. Name: `yberion-push-token`
3. Select scope: `repo` (full control of private repositories)
4. Generate and copy the token
5. Paste into PowerShell: `$env:GITHUB_TOKEN = "<token>"`

