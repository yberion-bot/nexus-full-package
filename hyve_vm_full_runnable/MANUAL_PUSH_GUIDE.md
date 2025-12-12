# Manual Push Initialization Guide

This document provides step-by-step instructions for performing a clean manual push of the Hyve VM/UCK starter workspace to GitHub using the GitHub API helper (no local `git` binary required).

## Prerequisites

1. **GitHub Personal Access Token (PAT)** with `repo` scope:
   - Generate at: https://github.com/settings/tokens/new
   - Select scopes: `repo` (full control of private repositories)
   - Copy and save the token securely

2. **Python 3.x** installed and available as `python` or `py -3`

3. **Target repository** ready:
   - https://github.com/yberion-bot/-githealth-current-version (working version)
   - https://github.com/yberion-bot/yberion (snapshot/concept repo)

## Step-by-Step Push Initialization

### Step 1: Verify Secret Scanner (Safety Check)

Run the secret scanner to ensure no private keys or tokens are about to be pushed:

```powershell
cd C:\Users\schat\Downloads\hyve_vm_full_runnable
py -3 .\scripts\scan_secrets.py
```

**Expected output:** "No obvious private keys or tokens found."

If secrets are found, do NOT proceed. Remove them, update `.gitignore`, and re-run the scanner.

### Step 2: Set Environment Variables

In PowerShell, set the required environment variables:

```powershell
# Set your GitHub Personal Access Token
$env:GITHUB_TOKEN = "<your_pat_here>"

# Set the target repository (choose one)
# For the working version:
$env:GITHUB_REPO = "yberion-bot/-githealth-current-version"

# Or for the snapshot/concept repo:
# $env:GITHUB_REPO = "yberion-bot/yberion"

# Optional: specify a branch (default is 'main')
$env:GITHUB_BRANCH = "main"

# Verify the variables are set
echo $env:GITHUB_TOKEN
echo $env:GITHUB_REPO
echo $env:GITHUB_BRANCH
```

### Step 3: Execute the Manual Push Script

Run the orchestrator script which will:
- Push all key project files
- Create an initialization tag
- Report success/failure for each file

```powershell
py -3 .\scripts\manual_push_init.py
```

**Expected output:**

```
[Yberion] Manual Push Init - Starting clean sync...
Repository: yberion-bot/-githealth-current-version
Branch: main
Files to push: 17

  ✓ README.md
  ✓ .gitignore
  ✓ PREPUSH_CHECKLIST.md
  ✓ vscode_uck_starter.py
  ...
  ✓ scripts/install_precommit_hook.sh

[Yberion] Push complete: 17/17 files
[Yberion] Creating initialization tag...
  ✓ Created tag: init-v2.1-20251206T120000Z

[Yberion] ✓ Repository initialized successfully!
[Yberion] View at: https://github.com/yberion-bot/-githealth-current-version
```

### Step 4: Verify on GitHub

Visit the repository on GitHub and confirm:

1. All files are present (README.md, vscode_uck_starter.py, scripts/, etc.)
2. The branch is `main`
3. The initialization tag appears on the Releases page
4. Commit history shows the pushed files

Example:
- https://github.com/yberion-bot/-githealth-current-version
- https://github.com/yberion-bot/-githealth-current-version/releases (should show the init tag)

### Step 5: Repeat for Second Repository (if needed)

To push to the snapshot repo as well, repeat Steps 2-4 with:

```powershell
$env:GITHUB_REPO = "yberion-bot/yberion"
py -3 .\scripts\manual_push_init.py
```

## Troubleshooting

### "GITHUB_TOKEN not set"
Ensure you've set the environment variable in PowerShell:
```powershell
$env:GITHUB_TOKEN = "<your_token>"
```

### "Failed to authenticate"
- Verify the PAT is valid and has `repo` scope
- Confirm it hasn't expired (PATs can expire after 30/90 days depending on settings)
- Test with: `curl -H "Authorization: token $env:GITHUB_TOKEN" https://api.github.com/user`

### "Repository not found" or 404 error
- Confirm the repo exists on GitHub
- Check the owner/repo format is correct (e.g., `yberion-bot/yberion`)
- If the repo is private, ensure the PAT includes `repo` (full) scope

### "File not found" warnings
Files that don't exist locally are skipped. This is normal if some optional files aren't present.

### "requests" module not found
Install the `requests` library:
```powershell
pip install requests
```

## Next Steps After Successful Push

1. **Verify the auto-commit watcher:** Clone the repo locally and run `python vscode_uck_starter.py` to test the file-watcher and Flask API.

2. **Test API endpoints:** Once the starter is running, test appending to visual_code_export.txt:
   ```powershell
   '// test line' | Invoke-RestMethod -Uri http://127.0.0.1:5000/visual_code -Method Post -Body -
   ```

3. **Install pre-commit hooks (optional):** Prevent future accidental commits of secrets:
   ```bash
   bash ./scripts/install_precommit_hook.sh
   ```

4. **Fetch remote state:** Load the pushed repo's metadata:
   ```powershell
   python .\scripts\fetch_repo_data.py --repo yberion-bot/-githealth-current-version --output repo_data.json
   ```

## Security Reminders

- **Never hardcode tokens:** Keep `GITHUB_TOKEN` in environment variables or credential stores only.
- **Rotate if exposed:** If the token is accidentally exposed, rotate it immediately on GitHub.
- **Use the scanner:** Run `scripts/scan_secrets.py` before every push to catch leaks.
- **Enable branch protection:** On GitHub, consider enabling branch protection rules to require reviews before merging to `main`.

