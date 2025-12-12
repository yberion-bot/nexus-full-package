#!/usr/bin/env python3
"""
scripts/fetch_repo_data.py

Fetch repo metadata from GitHub (commits, branches, tags, contributors, PRs, etc.)
and save to a local JSON file for reference or integration into this project.

Usage:
  export GITHUB_TOKEN=<token>
  python scripts/fetch_repo_data.py --repo yberion-bot/-githealth-current-version [--output repo_data.json]

This is useful for:
- Loading repo state into your local project
- Building a dashboard of recent activity
- Checking commit history without cloning the full repo
- Detecting if remote has new changes before pulling
"""
import os
import sys
import json
import argparse
import requests

GITHUB_API = os.environ.get("GITHUB_API", "https://api.github.com")
TOKEN = os.environ.get("GITHUB_TOKEN")


def request_headers():
    if not TOKEN:
        raise RuntimeError("GITHUB_TOKEN not set in environment")
    return {"Authorization": f"token {TOKEN}", "Accept": "application/vnd.github.v3+json"}


def fetch_repo_info(owner, repo):
    """Fetch basic repo metadata."""
    url = f"{GITHUB_API}/repos/{owner}/{repo}"
    r = requests.get(url, headers=request_headers())
    if r.status_code != 200:
        print(f"Failed to fetch repo: {r.status_code}")
        return None
    return r.json()


def fetch_commits(owner, repo, branch="main", per_page=10):
    """Fetch recent commits from a branch."""
    url = f"{GITHUB_API}/repos/{owner}/{repo}/commits?sha={branch}&per_page={per_page}"
    r = requests.get(url, headers=request_headers())
    if r.status_code != 200:
        print(f"Failed to fetch commits: {r.status_code}")
        return []
    return r.json()


def fetch_tags(owner, repo, per_page=10):
    """Fetch recent tags."""
    url = f"{GITHUB_API}/repos/{owner}/{repo}/tags?per_page={per_page}"
    r = requests.get(url, headers=request_headers())
    if r.status_code != 200:
        print(f"Failed to fetch tags: {r.status_code}")
        return []
    return r.json()


def fetch_branches(owner, repo):
    """Fetch all branches."""
    url = f"{GITHUB_API}/repos/{owner}/{repo}/branches"
    r = requests.get(url, headers=request_headers())
    if r.status_code != 200:
        print(f"Failed to fetch branches: {r.status_code}")
        return []
    return r.json()


def parse_repo(repo_str):
    if "/" not in repo_str:
        raise ValueError("repo must be in owner/repo format")
    owner, repo = repo_str.split("/", 1)
    return owner, repo


def main():
    p = argparse.ArgumentParser()
    p.add_argument("--repo", required=True, help="owner/repo")
    p.add_argument("--branch", default="main", help="branch to inspect")
    p.add_argument("--output", default="repo_data.json", help="output JSON file")
    p.add_argument("--commits", type=int, default=10, help="number of recent commits to fetch")
    p.add_argument("--tags", type=int, default=10, help="number of recent tags to fetch")
    args = p.parse_args()

    owner, repo = parse_repo(args.repo)
    
    print(f"Fetching repo data for {owner}/{repo}...")
    
    repo_info = fetch_repo_info(owner, repo)
    commits = fetch_commits(owner, repo, branch=args.branch, per_page=args.commits)
    tags = fetch_tags(owner, repo, per_page=args.tags)
    branches = fetch_branches(owner, repo)
    
    data = {
        "repo": f"{owner}/{repo}",
        "branch": args.branch,
        "repo_info": {
            "name": repo_info.get("name") if repo_info else None,
            "description": repo_info.get("description") if repo_info else None,
            "url": repo_info.get("html_url") if repo_info else None,
            "default_branch": repo_info.get("default_branch") if repo_info else None,
            "pushed_at": repo_info.get("pushed_at") if repo_info else None,
            "updated_at": repo_info.get("updated_at") if repo_info else None,
        },
        "commits": [
            {
                "sha": c.get("sha"),
                "message": c.get("commit", {}).get("message"),
                "author": c.get("commit", {}).get("author", {}).get("name"),
                "date": c.get("commit", {}).get("author", {}).get("date"),
            }
            for c in commits
        ],
        "tags": [
            {
                "name": t.get("name"),
                "sha": t.get("commit", {}).get("sha"),
                "tarball_url": t.get("tarball_url"),
            }
            for t in tags
        ],
        "branches": [
            {
                "name": b.get("name"),
                "sha": b.get("commit", {}).get("sha"),
            }
            for b in branches
        ],
    }
    
    with open(args.output, "w") as f:
        json.dump(data, f, indent=2)
    print(f"Saved repo data to {args.output}")


if __name__ == "__main__":
    main()
