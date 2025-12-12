#!/usr/bin/env python3
import os
import threading
from uck_kernel import UCKKernel
from subagent import BaseSubagent


def load_visual_code(path="visual_code_export.txt"):
    if os.path.exists(path):
        with open(path, "r", encoding="utf-8") as f:
            return f.read()
    return ""


def save_visual_code(content, path="visual_code_export.txt"):
    with open(path, "w", encoding="utf-8") as f:
        f.write(content)


def try_start_flask(kernel, visual_code_holder):
    try:
        from flask import Flask, request, jsonify
    except Exception:
        return None

    app = Flask("uck_kernel_api")

    @app.route("/status", methods=["GET"])
    def status():
        return jsonify({
            "running": bool(getattr(kernel, "running", False)),
            "kernel_id": getattr(kernel, "kernel_id", None),
        })

    @app.route("/visual_code", methods=["GET", "POST"])
    def visual_code():
        if request.method == "GET":
            return visual_code_holder["code"] or "", 200
        data = request.get_data(as_text=True)
        visual_code_holder["code"] = data
        save_visual_code(data)
        return "ok", 200

    def run():
        app.run(host="127.0.0.1", port=5000, use_reloader=False)

    t = threading.Thread(target=run, daemon=True)
    t.start()
    return app


def main():
    kernel = UCKKernel()

    # load visual code if present
    visual_code_holder = {"code": load_visual_code()}
    kernel.visual_code = visual_code_holder

    kernel.start()
    kernel.spawn_subagent(BaseSubagent, name="CoreAgent")

    # try to start optional Flask API for live interaction
    api = try_start_flask(kernel, visual_code_holder)
    if api is not None:
        print("Optional Flask API started at http://127.0.0.1:5000")
    else:
        print("Flask not available; skipping API startup")

    try:
        while True:
            pass
    except KeyboardInterrupt:
        kernel.stop()


if __name__ == "__main__":
    main()
