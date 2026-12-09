"""Switchboard backend: a Flask API that only listens on this PC."""
from __future__ import annotations

import argparse
import atexit
import hmac
import os
import secrets
import subprocess
import sys
import threading
import webbrowser
from pathlib import Path

from flask import Flask, Response, jsonify, request, send_from_directory
from werkzeug.exceptions import HTTPException
from werkzeug.serving import make_server

import tweaks

HOST, PORT = "127.0.0.1", 5000
TOKEN = secrets.token_urlsafe(32)  # new random token on every start
ALLOWED_HOSTS = {"127.0.0.1", "localhost"}

# Source run: <project>/frontend/dist. PyInstaller run: <bundle>/frontend/dist.
BASE = Path(getattr(sys, "_MEIPASS", Path(__file__).resolve().parent.parent))
DIST = BASE / "frontend" / "dist"

app = Flask(__name__, static_folder=None)


@app.before_request
def guard():
    # Block DNS-rebinding: only accept requests addressed to localhost.
    if request.host.rsplit(":", 1)[0] not in ALLOWED_HOSTS:
        return jsonify(error="Forbidden host."), 403
    # Other websites can't send this custom header without CORS, which is off.
    if request.path.startswith("/api/"):
        sent = request.headers.get("X-Switchboard-Token", "")
        if not hmac.compare_digest(sent, TOKEN):
            return jsonify(error="Missing or wrong token."), 401


@app.errorhandler(HTTPException)
def http_error(e: HTTPException):
    return jsonify(error=e.description), e.code


@app.get("/api/tweaks")
def list_tweaks():
    return jsonify(
        tweaks=[t.public() for t in tweaks.TWEAKS],
        is_admin=tweaks.is_admin(),
        demo=not tweaks.IS_WINDOWS,
    )


@app.post("/api/tweaks/<tweak_id>")
def set_tweak(tweak_id: str):
    tweak = tweaks.BY_ID.get(tweak_id)
    if tweak is None:
        return jsonify(error="Unknown tweak."), 404
    body = request.get_json(silent=True) or {}
    enabled = body.get("enabled")
    if not isinstance(enabled, bool):
        return jsonify(error="'enabled' must be true or false."), 400
    try:
        tweak.set(enabled)
    except PermissionError:
        return jsonify(error="This change needs administrator rights. Restart Switchboard as administrator."), 403
    except OSError as exc:
        return jsonify(error=f"Windows refused the change: {exc}"), 500
    return jsonify(tweak=tweak.public())


@app.post("/api/restore-point")
def restore_point():
    try:
        return jsonify(message=tweaks.create_restore_point())
    except Exception as exc:  # surface the Windows message to the user
        return jsonify(error=str(exc)), 500


@app.get("/")
def index():
    page = DIST / "index.html"
    if not page.exists():
        return Response(
            "Frontend not built yet. Run 'npm run build' in the frontend folder, "
            "or use the dev server at http://localhost:5173.",
            status=503,
        )
    html = page.read_text(encoding="utf-8").replace("__SB_TOKEN__", TOKEN)
    return Response(html, mimetype="text/html")


@app.get("/assets/<path:name>")
def assets(name: str):
    return send_from_directory(DIST / "assets", name)


def start_frontend_dev_server():
    """Run Vite next to the API so one command starts the whole dev setup."""
    frontend = Path(__file__).resolve().parent.parent / "frontend"
    server = subprocess.Popen("npm run dev", cwd=frontend, shell=True)
    # taskkill /T also stops node, which npm.cmd starts as a child.
    atexit.register(lambda: subprocess.run(["taskkill", "/F", "/T", "/PID", str(server.pid)], capture_output=True))
    threading.Timer(3.0, lambda: webbrowser.open("http://localhost:5173")).start()


def run_desktop():
    """Serve the app on a free local port and show it in a native window."""
    import webview  # imported here so tests and dev mode don't need a GUI backend

    server = make_server(HOST, 0, app, threaded=True)
    threading.Thread(target=server.serve_forever, daemon=True).start()
    webview.create_window("Switchboard", f"http://{HOST}:{server.server_port}", width=1000, height=760, min_size=(720, 520))
    webview.start()
    server.shutdown()


def main():
    global TOKEN
    parser = argparse.ArgumentParser()
    parser.add_argument("--dev", action="store_true", help="dev mode: starts the frontend dev server too, fixed dev token, auto-reload")
    args = parser.parse_args()

    if args.dev:
        TOKEN = "dev-token"
        # The reloader restarts this script; only the first (parent) process starts Vite.
        if "WERKZEUG_RUN_MAIN" not in os.environ:
            start_frontend_dev_server()
        app.run(HOST, PORT, debug=True)
    else:
        run_desktop()


if __name__ == "__main__":
    main()
