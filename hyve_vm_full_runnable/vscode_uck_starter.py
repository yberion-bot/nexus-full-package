#!/usr/bin/env python3
"""
vscode_uck_starter.py

- Loads `visual_code_export.txt`
- Boots `UCKKernel` and subagents in threads
- Exposes a Flask API to GET/POST visual code
- On POST (append or replace), writes file and commits+pushes via local git

Requirements:
- Python 3.x on PATH (or run with full path)
- Flask installed (`pip install flask`) to enable the API
- Git installed and repo initialized in the workspace root
- Remote configured / credentials available for `git push` (SSH key or credential helper)

Usage:
    python vscode_uck_starter.py

API:
- GET  /visual_code       -> returns file contents
- POST /visual_code       -> raw body text to append (or full replacement when `?mode=replace`)

Environment variables (optional):
- GIT_AUTHOR_NAME
- GIT_AUTHOR_EMAIL

"""
import os
import threading
import subprocess
import time
from datetime import datetime
import shutil
import sys

try:
    from flask import Flask, request, jsonify
except Exception:
    Flask = None

from uck_kernel import UCKKernel
from subagent import BaseSubagent

REPO_ROOT = os.path.dirname(os.path.abspath(__file__))
VISUAL_CODE_PATH = os.path.join(REPO_ROOT, "visual_code_export.txt")


def read_visual_code():
    if not os.path.exists(VISUAL_CODE_PATH):
        return ""
    with open(VISUAL_CODE_PATH, "r", encoding="utf-8") as f:
        return f.read()


def write_visual_code(content):
    with open(VISUAL_CODE_PATH, "w", encoding="utf-8") as f:
        f.write(content)


def append_visual_code(content):
    with open(VISUAL_CODE_PATH, "a", encoding="utf-8") as f:
        f.write(content)


def git_commit_and_push(filename, message, create_tag: bool = False, tag_name: str | None = None):
    """Stage, commit and push a single filename in the workspace repo.
    Optionally create an annotated git tag and push tags.
    """
    try:
        # If git CLI isn't available, attempt GitHub API fallback if configured
        if shutil.which("git") is None:
            print("git CLI not found. Attempting GitHub API fallback if configured.")
            github_repo = os.environ.get("GITHUB_REPO")
            token = os.environ.get("GITHUB_TOKEN")
            if github_repo and token:
                # call helper script to update the file via API
                file_path = os.path.join(REPO_ROOT, filename)
                msg = message
                tag_nm = None
                if create_tag:
                    if not tag_name:
                        ts = datetime.utcnow().strftime("%Y%m%dT%H%M%SZ")
                        tag_nm = f"visual-update-{ts}"
                    else:
                        tag_nm = tag_name
                ok = _github_api_push_file(github_repo, "main", filename, file_path, msg, tag_name=tag_nm)
                return ok
            else:
                print("GITHUB_REPO or GITHUB_TOKEN not set; cannot fallback to GitHub API.")
                return False

        env = os.environ.copy()
        author_name = env.get("GIT_AUTHOR_NAME")
        author_email = env.get("GIT_AUTHOR_EMAIL")
        if author_name:
            env["GIT_AUTHOR_NAME"] = author_name
        if author_email:
            env["GIT_AUTHOR_EMAIL"] = author_email

        def run(cmd):
            return subprocess.run(cmd, cwd=REPO_ROOT, env=env, capture_output=True, text=True)

        r = run(["git", "add", filename])
        if r.returncode != 0:
            print("git add failed:", r.stderr)
            return False

        r = run(["git", "commit", "-m", message])
        if r.returncode != 0:
            print("git commit returned:", r.stderr.strip())
            if "nothing to commit" in (r.stderr or "").lower() or "nothing to commit" in (r.stdout or "").lower():
                # nothing changed
                commit_ok = True
            else:
                return False
        else:
            commit_ok = True

        r = run(["git", "push"])
        if r.returncode != 0:
            print("git push failed:", r.stderr)
            # continue to tag locally but report failure
            push_ok = False
        else:
            push_ok = True

        if create_tag:
            # prepare tag name
            if not tag_name:
                ts = datetime.utcnow().strftime("%Y%m%dT%H%M%SZ")
                tag_name = f"visual-update-{ts}"
            tr = run(["git", "tag", "-a", tag_name, "-m", message])
            if tr.returncode != 0:
                print("git tag failed:", tr.stderr)
            else:
                # push the tag
                pr = run(["git", "push", "origin", tag_name])
                if pr.returncode != 0:
                    print("git push tag failed:", pr.stderr)

        return commit_ok and push_ok
    except FileNotFoundError:
        print("git executable not found in PATH. Skipping commit/push.")
        return False
    except Exception as e:
        print("git commit error:", e)
        return False


def start_kernel_with_agents():
    kernel = UCKKernel()
    kernel.start()
    kernel.spawn_subagent(BaseSubagent, name="CoreAgent")
    return kernel


def _github_api_push_file(repo, branch, path, file_path, message, tag_name=None):
    """Call the bundled `scripts/github_api_push.py` to push a single file via GitHub REST API.
    Expects `GITHUB_TOKEN` in the environment.
    `repo` should be `owner/repo` format.
    """
    script = os.path.join(REPO_ROOT, "scripts", "github_api_push.py")
    if not os.path.exists(script):
        print("github_api_push.py helper not found; cannot push via API.")
        return False
    cmd = [sys.executable, script, "--repo", repo, "--branch", branch, "--path", path, "--file", file_path, "--message", message]
    if tag_name:
        cmd.extend(["--tag", tag_name])
    try:
        r = subprocess.run(cmd, cwd=REPO_ROOT, capture_output=True, text=True)
        if r.returncode == 0:
            print("GitHub API push succeeded:", r.stdout.strip())
            return True
        print("GitHub API push failed:", r.stderr.strip() or r.stdout.strip())
        return False
    except Exception as e:
        print("Error invoking GitHub API push helper:", e)
        return False


def try_start_api(kernel):
    if Flask is None:
        print("Flask not installed; API disabled. Install Flask to enable it: pip install flask")
        return None

    app = Flask("vscode_uck_starter")

    @app.route("/status", methods=["GET"])
    def status():
        return jsonify({
            "running": bool(getattr(kernel, "running", False)),
            "kernel_id": getattr(kernel, "kernel_id", None),
            "time": datetime.utcnow().isoformat() + "Z",
        })

    @app.route("/visual_code", methods=["GET", "POST"])
    def visual_code():
        if request.method == "GET":
            return read_visual_code() or "", 200

        # POST: raw text body
        body = request.get_data(as_text=True)
        mode = request.args.get("mode", "append")
        if not body:
            return "no content", 400

        if mode == "replace":
            write_visual_code(body)
            action = "replace"
        else:
            # append mode
            append_visual_code(body)
            action = "append"

        # attempt to commit and push immediately when the API does an append/replace
        short = (body[:120] + "...") if len(body) > 120 else body
        kernel_id = getattr(kernel, "kernel_id", "unknown")
        msg = f"Update visual_code_export.txt: {action} by kernel {kernel_id} @ {datetime.utcnow().isoformat()} - {short}"

        # tagging option
        tag_flag = request.args.get("tag", "false").lower() in ("1", "true", "yes")
        ok = git_commit_and_push("visual_code_export.txt", msg, create_tag=tag_flag)

        return jsonify({"status": "ok", "action": action, "git": ok, "tag": tag_flag}), 200

    def run():
        app.run(host="127.0.0.1", port=5000, use_reloader=False)

    t = threading.Thread(target=run, daemon=True)
    t.start()
    return app


def start_auto_commit_watcher(poll_interval: float = 2.0):
    """Start a daemon thread that watches `visual_code_export.txt` for changes.
    If new content is appended, it will automatically commit and push the change.
    """
    def watcher():
        last_content = read_visual_code()
        try:
            last_mtime = os.path.getmtime(VISUAL_CODE_PATH) if os.path.exists(VISUAL_CODE_PATH) else 0
        except Exception:
            last_mtime = 0

        while True:
            try:
                time.sleep(poll_interval)
                if not os.path.exists(VISUAL_CODE_PATH):
                    continue
                mtime = os.path.getmtime(VISUAL_CODE_PATH)
                if mtime == last_mtime:
                    continue

                new_content = read_visual_code()
                if new_content == last_content:
                    last_mtime = mtime
                    continue

                # Detect append vs replace
                if new_content.startswith(last_content):
                    appended = new_content[len(last_content):]
                    action = "append"
                else:
                    appended = new_content
                    action = "replace"

                short = (appended[:120] + "...") if len(appended) > 120 else appended
                msg = f"Auto-update visual_code_export.txt ({action}) @ {datetime.utcnow().isoformat()} - {short}"
                ok = git_commit_and_push("visual_code_export.txt", msg)
                if ok:
                    print(f"Auto-commit succeeded ({action})")
                else:
                    print(f"Auto-commit failed ({action})")

                last_content = new_content
                last_mtime = mtime
            except Exception as e:
                print("Auto-commit watcher error:", e)

    t = threading.Thread(target=watcher, daemon=True)
    t.start()
    return t


def main():
    kernel = start_kernel_with_agents()

    # attach visual code for convenience
    kernel.visual_code = {"code": read_visual_code()}

    api = try_start_api(kernel)
    if api:
        print("API available at http://127.0.0.1:5000")

    # start automatic file-watcher that commits appended visual code
    start_auto_commit_watcher()

    try:
        while True:
            time.sleep(1)
    except KeyboardInterrupt:
        print("Received KeyboardInterrupt, shutting down kernel...")
        kernel.stop()


if __name__ == "__main__":
    main()
