# Development status

Last updated: 2026-12-11. See the main `README.md` for how to set up and run.

## Done

- `splash_listener.py`: loopback audio capture and loudness detection, ntfy
  push. Has `--calibrate` and `--test-notification`.
- `reel_server.py`: one endpoint, `/fish`. `GET /fish?token=...` is opened by
  tapping the notification or by the iPhone shortcut, and `POST /fish` with a
  Bearer token comes from the ntfy "Fish" action button. Each request presses
  `fishing_key` once, and WoW plus a fishing addon decides loot or cast.
  Debounce is 0.5 s so a deliberate press → press gets through. `GET /health`
  is for reachability tests.
- Fishing state machine in `reel_server.py` (ready → waiting → fish on) so the
  rule is always "notification → press twice". Presses while waiting (line
  out, no bite) are skipped, since interacting with the bobber then cancels
  fishing. "Line ran out" fires `line_timeout_seconds` (32) after a phone cast
  with no splash (WoW: Forever's Fishing channel is 30 s per Wowhead).
  "Fish got away" fires `bite_window_seconds` (10, a guess, not verified
  in-game) after an unanswered splash. Known gap: casts made on the keyboard
  start no timer.
- One notification per splash. Earlier versions had separate `/reel` and
  `/cast` plus a second "Caught!" notification. Removed as too noisy once the
  iPhone Action button became the main control.
- Apple Watch: ntfy's action buttons don't show on the Watch. Watch Shortcuts
  complications work but felt too slow (animation and sound), so the iPhone 17
  Action button running a "Fish" shortcut (`/fish?token=`) is the preferred
  control. The ntfy action buttons do work on iPhone.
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
2. Nothing pressing. Possible later idea: one-tap action on the Watch
   notification itself, which would need a different push app than ntfy
   (e.g. Pushcut).

Network turned out fine (2026-12-11): the PC has a `100.64.0.0/10` address
from the wall jack, but taps from the iPhone on home Wi-Fi reach it. Taps
confirmed in the WoW Fishing window. No router change needed.

## Out of scope for now

A Pi relay so that tapping works away from home.
