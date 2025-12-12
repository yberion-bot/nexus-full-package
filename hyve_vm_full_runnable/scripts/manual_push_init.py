#!/usr/bin/env python3
"""
scripts/manual_push_init.py

Clean manual push script using GitHub API to initialize/sync the repository.
Pushes key project files and creates an initial commit tag.

Usage:
  export GITHUB_TOKEN=<your_token>
  export GITHUB_REPO=yberion-bot/-githealth-current-version
  python scripts/manual_push_init.py

Environment:
  GITHUB_TOKEN    - Personal Access Token with 'repo' scope
  GITHUB_REPO     - Repository in owner/repo format
  GITHUB_BRANCH   - Target branch (default: main)
"""

import os
import sys
import subprocess
import json
from datetime import datetime

GITHUB_TOKEN = os.environ.get("GITHUB_TOKEN")
GITHUB_REPO = os.environ.get("GITHUB_REPO")
GITHUB_BRANCH = os.environ.get("GITHUB_BRANCH", "main")

# Files to push in order (relative to repo root)
FILES_TO_PUSH = [
    "README.md",
    ".gitignore",
    "PREPUSH_CHECKLIST.md",
    "vscode_uck_starter.py",
    "uck_kernel.py",
    "subagent.py",
    "main.py",
    "setup.py",
    "run.sh",
    "installer.sh",
    "scripts/github_api_push.py",
    "scripts/fetch_repo_data.py",
    "scripts/scan_secrets.py",
    "scripts/githealth_v3.sh",
    "scripts/scrub_history.sh",
    "scripts/precommit_hook.sh",
    "scripts/install_precommit_hook.sh",
]


def validate_env():
    if not GITHUB_TOKEN:
        print("Error: GITHUB_TOKEN not set")
        sys.exit(1)
    if not GITHUB_REPO:
        print("Error: GITHUB_REPO not set (e.g., yberion-bot/-githealth-current-version)")
        sys.exit(1)
    print(f"Pushing to: {GITHUB_REPO} (branch: {GITHUB_BRANCH})")


def push_file(repo_root, file_path, repo, branch):
    """Use github_api_push.py to push a single file."""
    full_path = os.path.join(repo_root, file_path)
    if not os.path.exists(full_path):
        print(f"  ⊘ {file_path} (not found, skipping)")
        return False
    
    script = os.path.join(repo_root, "scripts", "github_api_push.py")
    msg = f"Yberion v2.1 initial sync: {file_path}"
    
    cmd = [
        sys.executable,
        script,
        "--repo", repo,
        "--branch", branch,
        "--path", file_path,
        "--file", full_path,
        "--message", msg,
    ]
    
    result = subprocess.run(cmd, cwd=repo_root, capture_output=True, text=True)
    if result.returncode == 0:
        print(f"  ✓ {file_path}")
        return True
    else:
        print(f"  ✗ {file_path}: {result.stderr.strip() or result.stdout.strip()}")
        return False


def create_tag(repo_root, repo, branch):
    """Create an initial sync tag."""
    script = os.path.join(repo_root, "scripts", "github_api_push.py")
    tag_name = f"init-v2.1-{datetime.utcnow().strftime('%Y%m%dT%H%M%SZ')}"
    msg = f"Yberion v2.1 repository initialization with UCK kernel, auto-commit watcher, and GitHub API integration"
    
    # Push a marker file with tag
    marker_file = os.path.join(repo_root, ".version")
    with open(marker_file, "w") as f:
        f.write(f"version=2.1\ninitialized={datetime.utcnow().isoformat()}\n")
    
    cmd = [
        sys.executable,
        script,
        "--repo", repo,
        "--branch", branch,
        "--path", ".version",
        "--file", marker_file,
        "--message", msg,
        "--tag", tag_name,
    ]
    
    result = subprocess.run(cmd, cwd=repo_root, capture_output=True, text=True)
    if result.returncode == 0:
        print(f"  ✓ Created tag: {tag_name}")
        return True
    else:
        print(f"  ✗ Tag creation failed: {result.stderr.strip() or result.stdout.strip()}")
        return False
    finally:
        if os.path.exists(marker_file):
            os.remove(marker_file)


def main():
    validate_env()
    
    repo_root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    
    print(f"\n[Yberion] Manual Push Init - Starting clean sync...")
    print(f"Repository: {GITHUB_REPO}")
    print(f"Branch: {GITHUB_BRANCH}")
    print(f"Files to push: {len(FILES_TO_PUSH)}\n")
    
    success_count = 0
    for file_path in FILES_TO_PUSH:
        if push_file(repo_root, file_path, GITHUB_REPO, GITHUB_BRANCH):
            success_count += 1
    
    print(f"\n[Yberion] Push complete: {success_count}/{len(FILES_TO_PUSH)} files")
    
    if success_count == len(FILES_TO_PUSH):
        print("[Yberion] Creating initialization tag...")
        if create_tag(repo_root, GITHUB_REPO, GITHUB_BRANCH):
            print("\n[Yberion] ✓ Repository initialized successfully!")
            print(f"[Yberion] View at: https://github.com/{GITHUB_REPO}")
            return 0
    else:
        print(f"\n[Yberion] ⚠ {len(FILES_TO_PUSH) - success_count} files failed to push")
        return 1


if __name__ == "__main__":
    sys.exit(main())
