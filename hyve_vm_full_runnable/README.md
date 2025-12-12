# Hyve VM / UCK Kernel — VS Code Starter

This repository contains a lightweight starter for running the UCK kernel and interacting with a visual-code file (`visual_code_export.txt`) from VS Code.

Contents
- `main.py` — original kernel bootstrap.
- `vscode_uck_starter.py` — improved starter with Flask API, file-watcher, and Git auto-commit.
- `uck_kernel.py`, `subagent.py` — kernel and subagent implementations.

Prerequisites
- Python 3.x installed and on `PATH` (or use `py -3`).
- `git` installed and a repository initialized with a remote configured for push.
- (Optional) `Flask` for API: `pip install flask`.

Quick start (PowerShell)
```powershell
# from workspace root
py -3 .\vscode_uck_starter.py
# or, if `python` is on PATH
python .\vscode_uck_starter.py
```

What the starter does
- Boots the `UCKKernel` and spawns `BaseSubagent`.
- Starts an optional Flask API at `http://127.0.0.1:5000` (if Flask is installed).
- Runs a background file-watcher that detects changes to `visual_code_export.txt` and auto-commits/pushes them.
- The Flask API can also append or replace the visual file and will immediately commit and push when used.

Flask API endpoints
- GET `/status` — returns kernel status and id.
- GET `/visual_code` — returns contents of `visual_code_export.txt`.
- POST `/visual_code` — raw body is appended by default. Use `?mode=replace` to replace the full file.
  - Optional `?tag=true` will create an annotated tag for the commit.

Examples — curl
- Read file
```bash
curl http://127.0.0.1:5000/visual_code
```

- Append lines (and auto-commit/push)
```bash
printf "// new visual line\n" | curl -X POST --data-binary @- http://127.0.0.1:5000/visual_code
```

- Append and create a tag
```bash
printf "// new visual line with tag\n" | curl -X POST --data-binary @- "http://127.0.0.1:5000/visual_code?tag=true"
```

- Replace entire file
```bash
printf "// full replacement\n" | curl -X POST --data-binary @- "http://127.0.0.1:5000/visual_code?mode=replace"
```

Examples — PowerShell (Invoke-RestMethod)
- Read file
```powershell
Invoke-RestMethod http://127.0.0.1:5000/visual_code
```

- Append and auto-commit
```powershell
# pipe a string as POST body
'// new visual line' | Invoke-RestMethod -Uri http://127.0.0.1:5000/visual_code -Method Post -Body -
```

- Append and tag
```powershell
'// new visual line with tag' | Invoke-RestMethod -Uri 'http://127.0.0.1:5000/visual_code?tag=true' -Method Post -Body -
```

Manual Git push (first-time setup)
1. Initialize repo (if not already):
```powershell
git init
git add .
git commit -m "Initial commit"
git remote add origin <your-remote-url>
git push -u origin main
```
2. Subsequent manual push (if preferred):
```powershell
git add vscode_uck_starter.py
git commit -m "Add starter with auto-commit watcher"
git push origin main
```

Screenshots and examples
- You can add a `screenshots/` folder at the repo root and drop images (e.g., `screenshots/api-example.png`).
- To embed example screenshots below, update this README with Markdown image links:

```markdown
![API Example](screenshots/api-example.png)
```

Notes & optional improvements
- The auto-commit uses the system `git` CLI. Ensure authentication is configured for pushing (SSH key or credential manager).
- The file-watcher uses polling by default. To switch to event-driven watching, consider installing `watchdog` and replacing the watcher with a `watchdog` observer.
- If you prefer not to push directly from the machine running the kernel, disable auto-push or switch to using the GitHub API with a PAT.

Troubleshooting
- If `python` is not found on Windows, try `py -3` or install Python and add it to PATH.
- If `git push` fails, check remote configuration and credential setup. Run the push commands manually to inspect errors.

If you'd like, I can add example screenshots to `screenshots/` and update the README with them. Would you like me to add placeholder images and the Markdown now?

## Visual Workflow Diagram

Below is a simple visual diagram of how the pieces interact. There are two representations: a Mermaid flowchart (rendered in tools that support Mermaid) and an ASCII fallback you can view anywhere.

Mermaid (recommended for rendered views):

```mermaid
flowchart LR
  A[VS Code Editor] -->|edit| B(visual_code_export.txt)
  B -->|file-watcher/poll| C[vscode_uck_starter]
  C -->|commit & push| D[Git Remote (GitHub)]
  C -->|spawn| E[UCKKernel]
  E -->|spawn| F[BaseSubagent]
  C -->|API| G[Flask API]
  G -->|POST/GET| B
  style C fill:#f9f,stroke:#333,stroke-width:1px
  style E fill:#bbf,stroke:#333,stroke-width:1px
  style D fill:#bfb,stroke:#333,stroke-width:1px
```

ASCII fallback:

```
       +----------------+
       |  VS Code/Edit  |
       +--------+-------+
          |
          v
     +----------+-----------+
     | visual_code_export.txt|
     +----------+-----------+
          |
  +---------------+----------------+
  | file-watcher (poll) / API POST |
  v                                v
 +--------+                   +---------------+
 | Starter|<------------------|  Flask API    |
 | (C)    |                   +---------------+
 +---+----+                           |
   | spawn                          |
   v                                v
 +--------+                    +---------------+
 | UCK    |                    | Git Remote    |
 | Kernel |---> spawn subagent  | (push tags)   |
 +--------+                    +---------------+

```

How to use the diagram
- If your Markdown renderer supports Mermaid, the Mermaid block will render visually (VS Code has extensions that enable Mermaid preview).
- Otherwise, use the ASCII fallback above as a quick reference.

## Security & Secrets

- Do NOT commit private keys, secrets, or tokens into the repository. Use environment variables or secret stores instead.
- This repo includes `scripts/scan_secrets.py` — run it to scan the workspace for common private key headers and token names:

```powershell
py -3 .\scripts\scan_secrets.py
```

- A `.gitignore` has been added to exclude common key and credential file names. If you find any private keys accidentally committed, remove them from the repository and rotate the credentials immediately. For history removal, use `git filter-repo` or the BFG repo cleaner.

### Removing secrets from remote repos (safe scrub)

I added `scripts/scrub_history.sh` to help remove sensitive files from a remote repository's history. Typical workflow:

1. Install `git-filter-repo` (recommended) or `bfg` (fallback):

   - git-filter-repo: https://github.com/newren/git-filter-repo
   - BFG: https://rtyley.github.io/bfg-repo-cleaner/

2. Run the scrub script against a remote (this mirror-clones, rewrites history, and force-pushes the cleaned history):

```bash
./scripts/scrub_history.sh https://github.com/yberion-bot/-githealth-current-version.git --paths id_rsa,private.key
./scripts/scrub_history.sh git@github.com:yberion-bot/yberion.git --replace-text scripts/replace-secrets.txt
```

3. After a successful run:
   - Inform all collaborators that history was rewritten and they must reclone the repo.
   - Rotate any secrets that might have been exposed.

### Prevent future leaks (pre-commit hook)

Install the included pre-commit hook which runs `scripts/scan_secrets.py` and blocks commits when potential secrets are found:

```bash
./scripts/install_precommit_hook.sh
```

This places a `pre-commit` hook into `.git/hooks/` that runs the scanner. For more robust checks, integrate `detect-secrets` or `pre-commit` framework hooks.

## Preparing for Safe Push to GitHub

Before pushing to https://github.com/yberion-bot/-githealth-current-version or https://github.com/yberion-bot/yberion, please follow the **Pre-Push Safety Checklist** in `PREPUSH_CHECKLIST.md`. It includes:

- Secret scanning
- Testing the starter locally
- Verifying authentication
- Safe push commands for both git CLI and GitHub API fallback

## GitHub API Helpers

- `scripts/github_api_push.py` — Push/update files to GitHub without git CLI (requires `GITHUB_TOKEN`). Supports tagging.
- `scripts/fetch_repo_data.py` — Fetch commits, tags, branches, and metadata from a remote repo and save as JSON.

Example usage:
```powershell
# Fetch repo data from GitHub
export GITHUB_TOKEN="<token>"
python .\scripts\fetch_repo_data.py --repo yberion-bot/-githealth-current-version --output repo_data.json

# Push a file and create a tag via API
python .\scripts\github_api_push.py --repo yberion-bot/-githealth-current-version --branch main --path README.md --file README.md --message "Update" --tag "v1.0"
```

