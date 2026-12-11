"""Receives the tap from your phone/Watch and presses the fishing key in WoW.

Run this on the gaming PC and leave it running while you fish.
"""

import json
import secrets
import time
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from urllib.parse import parse_qs, urlparse

import keyboard

from settings import load_config

config = load_config()
PORT = config["reel_server_port"]
TOKEN = config["reel_server_token"]
FISHING_KEY = config["fishing_key"]

# One splash can trigger both a notification tap and the action button.
DEBOUNCE_SECONDS = 1.0
_last_press = 0.0

RESULT_PAGE = """<!doctype html>
<html>
<head><meta name="viewport" content="width=device-width, initial-scale=1"></head>
<body style="font-family:-apple-system,sans-serif;text-align:center;padding-top:20vh;background:#111;color:#eee;">
  <h1 style="font-size:2.2em;">{message}</h1>
</body>
</html>"""


def press_fishing_key():
    global _last_press
    now = time.monotonic()
    if now - _last_press < DEBOUNCE_SECONDS:
        return False
    _last_press = now
    keyboard.send(FISHING_KEY)
    print(f"[reel_server] Pressed '{FISHING_KEY}'")
    return True


class Handler(BaseHTTPRequestHandler):
    def log_message(self, fmt, *args):
        pass

    def _send(self, code, body, content_type):
        encoded = body.encode("utf-8")
        self.send_response(code)
        self.send_header("Content-Type", content_type)
        self.send_header("Content-Length", str(len(encoded)))
        self.end_headers()
        self.wfile.write(encoded)

    def _reel(self, token, as_page):
        if not secrets.compare_digest(token, TOKEN):
            if as_page:
                self._send(401, RESULT_PAGE.format(message="Wrong token"), "text/html")
            else:
                self._send(401, json.dumps({"ok": False}), "application/json")
            return
        pressed = press_fishing_key()
        if as_page:
            message = "Caught!" if pressed else "Already reeled"
            self._send(200, RESULT_PAGE.format(message=message), "text/html")
        else:
            self._send(200, json.dumps({"ok": True, "pressed": pressed}), "application/json")

    def do_GET(self):
        url = urlparse(self.path)
        if url.path == "/reel":
            self._reel(parse_qs(url.query).get("token", [""])[0], as_page=True)
        elif url.path == "/health":
            self._send(200, RESULT_PAGE.format(message="Reel server is reachable"), "text/html")
        else:
            self._send(404, "not found", "text/plain")

    def do_POST(self):
        if urlparse(self.path).path == "/reel":
            token = self.headers.get("Authorization", "").removeprefix("Bearer ")
            self._reel(token, as_page=False)
        else:
            self._send(404, "not found", "text/plain")


if __name__ == "__main__":
    server = ThreadingHTTPServer(("0.0.0.0", PORT), Handler)
    print(f"[reel_server] Listening on port {PORT}, fishing key '{FISHING_KEY}'")
    print(f"[reel_server] Test from your phone's browser: http://{config['pc_lan_ip']}:{PORT}/health")
    print("[reel_server] Ctrl+C to stop.")
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        print("\n[reel_server] Stopped.")
