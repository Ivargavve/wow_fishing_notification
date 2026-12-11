"""Receives the taps from your phone and presses the fishing key in WoW.

The rule for the player is always "notification -> press twice". To keep that
true, the server tracks where you are in the fishing cycle:

  ready     no line out        press -> casts            -> waiting
  waiting   line out, no bite  press -> SKIPPED (it would pull the line in for nothing)
  fish on   splash heard       press -> loots            -> ready

and sends a notification when the line runs out or a hooked fish gets away,
so you're never left waiting without knowing it.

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

from notifications import send_notification
from settings import load_config, log

config = load_config()
PORT = config["reel_server_port"]
TOKEN = config["reel_server_token"]
FISHING_KEY = config["fishing_key"]
# WoW: Forever's Fishing channel lasts 30 s; the extra seconds cover network delay.
LINE_TIMEOUT_SECONDS = config.get("line_timeout_seconds", 32.0)
BITE_WINDOW_SECONDS = config.get("bite_window_seconds", 10.0)

# Short enough that a deliberate "loot, then cast" press-press gets through,
# long enough to swallow one tap arriving twice.
DEBOUNCE_SECONDS = 0.5
_last_press = 0.0
_last_loot = 0.0

READY, WAITING, FISH_ON = "ready", "waiting", "fish on"
_state = READY
_state_since = time.monotonic()
_lock = threading.Lock()

RESULT_PAGE = """<!doctype html>
<html>
<head><meta name="viewport" content="width=device-width, initial-scale=1"></head>
<body style="font-family:-apple-system,sans-serif;text-align:center;padding-top:20vh;background:#111;color:#eee;">
  <h1 style="font-size:2.2em;">{message}</h1>
  {button}
</body>
</html>"""

FISH_AGAIN_BUTTON = (
    '<a href="/fish?token={token}" style="display:inline-block;margin-top:1em;padding:0.6em 2em;'
    'font-size:1.6em;border-radius:12px;background:#2a7;color:#fff;text-decoration:none;">Fish again</a>'
)


def seconds_since_last_loot():
    return time.monotonic() - _last_loot


def _set_state(new_state):
    global _state, _state_since
    _state, _state_since = new_state, time.monotonic()


def on_splash():
    with _lock:
        _set_state(FISH_ON)


def press_fishing_key():
    global _last_press, _last_loot
    with _lock:
        now = time.monotonic()
        if now - _last_press < DEBOUNCE_SECONDS:
            log("Fish ignored (already pressed a moment ago)")
            return False
        if _state == WAITING:
            log("Fish skipped (line is out, waiting for a bite)")
            return False
        _last_press = now
        keyboard.send(FISHING_KEY)
        if _state == FISH_ON:
            _last_loot = now
            _set_state(READY)
            log(f"Fish tapped -> pressed '{FISHING_KEY}' (loot)")
        else:
            _set_state(WAITING)
            log(f"Fish tapped -> pressed '{FISHING_KEY}' (cast)")
        return True


def check_timeouts():
    with _lock:
        age = time.monotonic() - _state_since
        if _state == WAITING and age > LINE_TIMEOUT_SECONDS:
            title = "Line ran out"
        elif _state == FISH_ON and age > BITE_WINDOW_SECONDS:
            title = "Fish got away"
        else:
            return
        _set_state(READY)
    log(f"{title} -> sending notification")
    send_notification(config, title, "Press twice to cast again")


def _watch_timeouts():
    stop = threading.Event()
    while not stop.wait(0.5):
        check_timeouts()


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

    def _fish(self, token, as_page):
        if not secrets.compare_digest(token, TOKEN):
            log("Rejected a tap with a wrong token")
            if as_page:
                self._send(401, page("Wrong token"), "text/html")
            else:
                self._send(401, json.dumps({"ok": False}), "application/json")
            return

        pressed = press_fishing_key()
        if as_page:
            message = f"Pressed '{FISHING_KEY}'" if pressed else "Skipped (see the PC window)"
            self._send(200, page(message, FISH_AGAIN_BUTTON.format(token=TOKEN)), "text/html")
        else:
            self._send(200, json.dumps({"ok": True, "pressed": pressed}), "application/json")

    def do_GET(self):
        url = urlparse(self.path)
        if url.path == "/fish":
            self._fish(parse_qs(url.query).get("token", [""])[0], as_page=True)
        elif url.path == "/health":
            self._send(200, page("Reel server is reachable"), "text/html")
        else:
            self._send(404, "not found", "text/plain")

    def do_POST(self):
        if urlparse(self.path).path == "/fish":
            self._fish(self.headers.get("Authorization", "").removeprefix("Bearer "), as_page=False)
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
    threading.Thread(target=_watch_timeouts, daemon=True).start()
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
