#!/usr/bin/env python3
"""
scripts/scan_secrets.py

Quick scanner to find common private key or token patterns in the workspace.
Exits with code 0 when no matches found, 1 when matches exist.

Usage:
    python scripts/scan_secrets.py

"""
import os
import re
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

PATTERNS = {
    "RSA PRIVATE KEY": re.compile(r"-----BEGIN RSA PRIVATE KEY-----"),
    "OPENSSH PRIVATE KEY": re.compile(r"-----BEGIN OPENSSH PRIVATE KEY-----"),
    "PRIVATE KEY": re.compile(r"-----BEGIN PRIVATE KEY-----"),
    "id_rsa filename": re.compile(r"\bid_rsa\b"),
    "possible token": re.compile(r"GITHUB_TOKEN|AWS_ACCESS_KEY_ID|AWS_SECRET_ACCESS_KEY|PRIVATE_KEY", re.I),
}

def scan():
    matches = []
    for dirpath, dirnames, filenames in os.walk(ROOT):
        # skip .git and typical binary folders
        if ".git" in dirpath.split(os.sep):
            continue
        if dirpath.endswith("node_modules"):
            continue
        for fname in filenames:
            path = os.path.join(dirpath, fname)
            # skip large binaries
            try:
                with open(path, "r", encoding="utf-8", errors="ignore") as f:
                    data = f.read()
            except Exception:
                continue
            for name, pat in PATTERNS.items():
                if pat.search(data):
                    matches.append((path, name))
    return matches

def main():
    matches = scan()
    if not matches:
        print("No obvious private keys or tokens found.")
        sys.exit(0)
    print("Potential secrets found:")
    for path, kind in matches:
        print(f" - {kind}: {path}")
    print("\nPlease remove these files from the repo, add entries to .gitignore, and rotate any exposed credentials immediately.")
    sys.exit(1)

if __name__ == "__main__":
    main()
