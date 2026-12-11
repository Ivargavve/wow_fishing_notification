# Development status

Last updated: 2026-12-11. See the main `README.md` for how to set up and run.

## Done

- `splash_listener.py`: loopback audio capture and loudness detection, ntfy
  push. Has `--calibrate` and `--test-notification`.
- `reel_server.py`: `GET /reel?token=...` (opened by tapping the notification)
  and `POST /reel` with a Bearer token (the ntfy action button). Both press the
  fishing key, debounced to 1 s. `GET /health` is for reachability tests.
- `setup_config.py`: creates `config.json` with a random topic and token plus
  the detected LAN IP, and warns if the IP isn't a private/home address.
- Earlier smoke tests (2026-12-10): loopback capture works, token check works,
  and a real ntfy push succeeded.
- Fixed bug: `soundcard` failed to import when `C:\Windows\System32` wasn't on
  PATH (couldn't find `ole32`). `splash_listener.py` now adds it to PATH at
  startup.

## Next up

1. **Network:** the dev PC is plugged straight into the ISP/building jack
   (`100.64.0.0/10` address), not the home router, so the phone probably can't
   reach it. Move the PC behind the router (LAN port, waiting on a cable), then
   run `python setup_config.py --force` or update `pc_lan_ip` by hand.
2. **Calibrate `audio_threshold`.** `0.35` is a placeholder.
3. **Apple Watch:** check whether tapping the notification on the Watch opens
   the `/reel` link itself or hands off to the iPhone.
4. **First real in-game test.**

## Out of scope for now

A Pi relay so that tapping works away from home.
