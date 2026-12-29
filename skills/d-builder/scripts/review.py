#!/usr/bin/env python3
"""Serve plan.html on this machine and wait for the user to confirm.

Exits after one confirmation, printing the approval block and saving it to
approval.txt beside the plan.
"""
import argparse
import json
import secrets
import sys
import threading
import webbrowser
import zlib
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import parse_qs, urlsplit

MAX_BODY = 100_000


def make_server(plan_path, token, port=None):
    plan_path = Path(plan_path).resolve()
    page = plan_path.with_suffix(".html")
    target = plan_path.with_name("approval.txt")

    class Handler(BaseHTTPRequestHandler):
        def log_message(self, *args):
            pass

        def reply(self, status, body=b"", content_type="text/plain; charset=utf-8"):
            self.send_response(status)
            self.send_header("Content-Type", content_type)
            self.send_header("Content-Length", str(len(body)))
            self.send_header("Cache-Control", "no-store")
            self.send_header("Referrer-Policy", "no-referrer")
            self.end_headers()
            self.wfile.write(body)

        def allowed(self):
            # the Host check blocks DNS rebinding, the token blocks other pages and users
            host = self.headers.get("Host", "")
            given = parse_qs(urlsplit(self.path).query).get("t", [""])[0]
            return (host == f"127.0.0.1:{self.server.server_port}"
                    and secrets.compare_digest(given.encode(), token.encode()))

        def do_GET(self):
            if urlsplit(self.path).path != "/" or not self.allowed():
                return self.reply(404)
            self.reply(200, page.read_bytes(), "text/html; charset=utf-8")

        def do_POST(self):
            if urlsplit(self.path).path != "/approve" or not self.allowed():
                return self.reply(404)
            length = int(self.headers.get("Content-Length") or 0)
            if not 0 < length <= MAX_BODY:
                return self.reply(413)
            text = self.rfile.read(length).decode("utf-8", "replace")
            lines = text.splitlines()
            version = json.loads(plan_path.read_text(encoding="utf-8"))["version"]
            if lines[:1] != ["D-BUILDER APPROVE"] or f"version: {version}" not in lines[:3]:
                return self.reply(409, b"stale or malformed")
            target.write_text(text + "\n", encoding="utf-8")
            self.server.approval = text
            self.reply(200, b"ok")
            threading.Thread(target=self.server.shutdown, daemon=True).start()

    # a stable port per plan keeps the page's saved choices between runs
    preferred = 8700 + zlib.crc32(str(plan_path).encode()) % 200 if port is None else port
    try:
        server = ThreadingHTTPServer(("127.0.0.1", preferred), Handler)
    except OSError:
        server = ThreadingHTTPServer(("127.0.0.1", 0), Handler)
    server.approval = None
    return server


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("plan", help="path to plan.json (build the page first)")
    parser.add_argument("--hours", type=float, default=12, help="give up after this long")
    parser.add_argument("--no-open", action="store_true", help="do not open a browser")
    args = parser.parse_args()
    if not Path(args.plan).with_suffix(".html").exists():
        sys.exit("plan.html not found: run build.py first")
    Path(args.plan).with_name("approval.txt").unlink(missing_ok=True)
    token = secrets.token_urlsafe(24)
    server = make_server(args.plan, token)
    url = f"http://127.0.0.1:{server.server_port}/?t={token}"
    print(f"Waiting for confirmation at {url}", flush=True)
    timer = threading.Timer(args.hours * 3600, server.shutdown)
    timer.daemon = True
    timer.start()
    if not args.no_open:
        webbrowser.open(url)
    try:
        server.serve_forever()
    finally:
        server.server_close()
    if server.approval is None:
        sys.exit("no confirmation received")
    print(server.approval)


if __name__ == "__main__":
    main()
