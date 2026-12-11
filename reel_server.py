"""Receives the taps from your phone/Watch and presses the fishing key in WoW.

  /reel  loots the bobber, then sends a new notification with a "Cast" button
  /cast  throws the line again

Run this on the gaming PC and leave it running while you fish.
"""

import json
import secrets
import socket
import threading
import time
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from urllib.parse import parse_qs, urlparse

import keyboard

from notifications import send_cast_notification
from settings import load_config, log

config = load_config()
PORT = config["reel_server_port"]
TOKEN = config["reel_server_token"]
FISHING_KEY = config["fishing_key"]

# A notification tap and its button can both fire for the same step.
DEBOUNCE_SECONDS = 1.0
_last_press = 0.0

RESULT_PAGE = """<!doctype html>
<html>
<head><meta name="viewport" content="width=device-width, initial-scale=1"></head>
<body style="font-family:-apple-system,sans-serif;text-align:center;padding-top:20vh;background:#111;color:#eee;">
  <h1 style="font-size:2.2em;">{message}</h1>
  {button}
</body>
</html>"""

CAST_BUTTON = (
    '<a href="/cast?token={token}" style="display:inline-block;margin-top:1em;padding:0.6em 2em;'
    'font-size:1.6em;border-radius:12px;background:#2a7;color:#fff;text-decoration:none;">Cast</a>'
)


def seconds_since_last_press():
    return time.monotonic() - _last_press


def press_fishing_key(action):
    global _last_press
    now = time.monotonic()
    if now - _last_press < DEBOUNCE_SECONDS:
        log(f"{action} ignored (already pressed a moment ago)")
        return False
    _last_press = now
    keyboard.send(FISHING_KEY)
    log(f"{action} tapped -> pressed '{FISHING_KEY}'")
    return True


def page(message, button=""):
    return RESULT_PAGE.format(message=message, button=button)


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

    def _press(self, action, token, as_page):
        if not secrets.compare_digest(token, TOKEN):
            log("Rejected a tap with a wrong token")
            if as_page:
                self._send(401, page("Wrong token"), "text/html")
            else:
                self._send(401, json.dumps({"ok": False}), "application/json")
            return

        pressed = press_fishing_key(action)
        if pressed and action == "Reel":
            # Sent in the background so the phone gets its answer right away.
            threading.Thread(target=send_cast_notification, args=(config,), daemon=True).start()

        if not as_page:
            self._send(200, json.dumps({"ok": True, "pressed": pressed}), "application/json")
        elif action == "Reel":
            message = "Caught!" if pressed else "Already reeled"
            self._send(200, page(message, CAST_BUTTON.format(token=TOKEN)), "text/html")
        else:
            self._send(200, page("Line cast!" if pressed else "Already cast"), "text/html")

    def do_GET(self):
        url = urlparse(self.path)
        token = parse_qs(url.query).get("token", [""])[0]
        if url.path == "/reel":
            self._press("Reel", token, as_page=True)
        elif url.path == "/cast":
            self._press("Cast", token, as_page=True)
        elif url.path == "/health":
            self._send(200, page("Reel server is reachable"), "text/html")
        else:
            self._send(404, "not found", "text/plain")

    def do_POST(self):
        path = urlparse(self.path).path
        token = self.headers.get("Authorization", "").removeprefix("Bearer ")
        if path == "/reel":
            self._press("Reel", token, as_page=False)
        elif path == "/cast":
            self._press("Cast", token, as_page=False)
        else:
            self._send(404, "not found", "text/plain")


class ExclusiveHTTPServer(ThreadingHTTPServer):
    # Python's default SO_REUSEADDR lets a second copy bind the same port on Windows
    # and silently steal taps; exclusive binding makes it fail loudly instead.
    allow_reuse_address = False

    def server_bind(self):
        if hasattr(socket, "SO_EXCLUSIVEADDRUSE"):
            self.socket.setsockopt(socket.SOL_SOCKET, socket.SO_EXCLUSIVEADDRUSE, 1)
        super().server_bind()


def create_server():
    try:
        server = ExclusiveHTTPServer(("0.0.0.0", PORT), Handler)
    except OSError:
        raise SystemExit(f"Port {PORT} is already in use. Is the fishing notifier already open in another window?")
    log(f"Reel server ready on port {PORT}, fishing key '{FISHING_KEY}'")
    log(f"Phone test link: http://{config['pc_lan_ip']}:{PORT}/health")
    return server


if __name__ == "__main__":
    server = create_server()
    log("Ctrl+C to stop.")
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        log("Stopped.")
