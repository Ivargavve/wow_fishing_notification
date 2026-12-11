# Development status

Last updated: 2026-12-11. See the main `README.md` for how to set up and run.

## Done

- `splash_listener.py`: loopback audio capture and loudness detection, ntfy
  push. Has `--calibrate` and `--test-notification`.
- `reel_server.py`: `GET /reel?token=...` (opened by tapping the notification)
  and `POST /reel` with a Bearer token (the ntfy action button). Both press the
  fishing key, debounced to 1 s. `GET /health` is for reachability tests.
- Reel → Cast flow: pressing Reel loots, and the server then pushes a new
  "Caught!" notification with a Cast button (`/cast`). ntfy can't edit a
  delivered notification's button, so it's a second notification instead.
  Both use the same `fishing_key` (a fishing addon makes one key cast or loot).
  The action buttons work on iPhone, even though ntfy docs suggested otherwise.
- `fish.py` + `create_shortcut.py`: one-click desktop launcher. Runs the reel
  server (background thread) and the listener in one console with
  timestamped events. Closing the window stops everything. The reel server
  binds the port exclusively, so a second copy fails loudly instead of sharing
  the port (Windows SO_REUSEADDR gotcha).
- `setup_config.py`: creates `config.json` with a random topic and token plus
  the detected LAN IP, and warns if the IP isn't a private/home address.
- Earlier smoke tests (2026-12-10): loopback capture works, token check works,
  and a real ntfy push succeeded.
- Fixed bug: `soundcard` failed to import when `C:\Windows\System32` wasn't on
  PATH (couldn't find `ole32`). `splash_listener.py` now adds it to PATH at
  startup.

## Next up

1. ~~Verify the threshold live.~~ **Verified in-game 2026-12-11: splash →
   notification → tap → loot works end to end.** Calibrated from loopback
   recordings: a clean splash is ~1.1 s long, peaking at 0.041 with a 0.5 s
   average of ~0.025. Casting is short (0.5 s avg ~0.006). Looting/catching is
   *louder* than the splash (0.5 s avg ~0.05), which is why the 0.5 s average
   and `pause_after_tap_seconds` exist. Threshold is set to 0.016 (0.5 s avg).
   Looting by pressing `v` on the keyboard, not via the tap, isn't paused;
   `cooldown_seconds` covers it only when the loot comes within 4 s.
2. **Apple Watch:** check whether tapping the notification on the Watch opens
   the `/reel` link itself or hands off to the iPhone.
3. **First real in-game test.**

Network turned out fine (2026-12-11): the PC has a `100.64.0.0/10` address
from the wall jack, but taps from the iPhone on home Wi-Fi reach it. Taps
confirmed in the WoW Fishing window. No router change needed.

## Out of scope for now

A Pi relay so that tapping works away from home.
