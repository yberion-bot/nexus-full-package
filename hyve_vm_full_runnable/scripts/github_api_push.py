#!/usr/bin/env python3
"""
github_api_push.py

Helper to push/replace a file in a GitHub repo using the REST API (no local git required).
Usage:
  export GITHUB_TOKEN=<token>
  python github_api_push.py --repo yberion-bot/-githealth-current-version --branch main --path visual_code_export.txt --message "Update via API"

Notes:
- Requires a Personal Access Token with `repo` (or `public_repo`) scope.
- This script will create or update the specified file on the given branch.
- It can be called from `vscode_uck_starter.py` as a fallback when `git` CLI isn't available.
"""
import os
import sys
import base64
import argparse
import requests
from datetime import datetime

GITHUB_API = os.environ.get("GITHUB_API", "https://api.github.com")
TOKEN = os.environ.get("GITHUB_TOKEN")


def request_headers():
    if not TOKEN:
        raise RuntimeError("GITHUB_TOKEN not set in environment")
    return {"Authorization": f"token {TOKEN}", "Accept": "application/vnd.github.v3+json"}


def get_file_sha(owner, repo, path, branch):
    url = f"{GITHUB_API}/repos/{owner}/{repo}/contents/{path}?ref={branch}"
    r = requests.get(url, headers=request_headers())
    if r.status_code == 200:
        return r.json().get("sha")
    return None


def put_file(owner, repo, path, branch, message, content_bytes, sha=None):
    url = f"{GITHUB_API}/repos/{owner}/{repo}/contents/{path}"
    payload = {
        "message": message,
        "content": base64.b64encode(content_bytes).decode("utf-8"),
        "branch": branch,
    }
    if sha:
        payload["sha"] = sha
    r = requests.put(url, headers=request_headers(), json=payload)
    return r


def parse_repo(repo_str):
    if "/" not in repo_str:
        raise ValueError("repo must be in owner/repo format")
    owner, repo = repo_str.split("/", 1)
    return owner, repo


def create_tag(owner, repo, tag_name, message, sha):
    """Create an annotated tag object and update the tag ref."""
    url = f"{GITHUB_API}/repos/{owner}/{repo}/git/tags"
    payload = {
        "tag": tag_name,
        "message": message,
        "object": sha,
        "type": "commit",
        "tagger": {"name": "vscode-uck-starter", "email": "noreply@yberion.local", "date": datetime.utcnow().isoformat() + "Z"},
    }
    r = requests.post(url, headers=request_headers(), json=payload)
    if r.status_code != 201:
        print(f"Failed to create tag: {r.status_code} {r.text}")
        return None
    tag_sha = r.json().get("sha")
    # update the tag ref
    url = f"{GITHUB_API}/repos/{owner}/{repo}/git/refs/tags/{tag_name}"
    ref_payload = {"sha": tag_sha}
    rr = requests.post(url, headers=request_headers(), json=ref_payload)
    if rr.status_code not in (200, 201):
        print(f"Failed to create tag ref: {rr.status_code} {rr.text}")
        return None
    return tag_sha


def main():
    p = argparse.ArgumentParser()
    p.add_argument("--repo", required=True, help="owner/repo")
    p.add_argument("--branch", default="main")
    p.add_argument("--path", required=True)
    p.add_argument("--message", default="Auto-update via github_api_push")
    p.add_argument("--file", help="Local file to read content from; if omitted, read stdin")
    p.add_argument("--tag", help="Create an annotated tag with this name")
    args = p.parse_args()

    owner, repo = parse_repo(args.repo)
    branch = args.branch
    path = args.path

    if args.file:
        with open(args.file, "rb") as f:
            content_bytes = f.read()
    else:
        content_bytes = sys.stdin.buffer.read()

    sha = get_file_sha(owner, repo, path, branch)
    r = put_file(owner, repo, path, branch, args.message, content_bytes, sha=sha)
    if r.status_code in (200, 201):
        commit_sha = r.json().get("commit", {}).get("sha")
        print("OK", r.json().get("content", {}).get("path"))
        if args.tag and commit_sha:
            tag_sha = create_tag(owner, repo, args.tag, args.message, commit_sha)
            if tag_sha:
                print("TAG", args.tag, tag_sha)
                sys.exit(0)
            else:
                print("Warning: file pushed but tag creation failed")
                sys.exit(0)
        sys.exit(0)
    else:
        print("Error:", r.status_code, r.text)
        sys.exit(2)


if __name__ == "__main__":
    main()
