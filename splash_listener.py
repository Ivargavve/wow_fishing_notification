"""Listens to the PC's sound output for the fishing-bobber splash and sends a notification.

  python splash_listener.py --calibrate          show live loudness, send nothing
  python splash_listener.py --test-notification  send one notification right now
  python splash_listener.py                      the real thing
"""

import argparse
import os
import time

# soundcard needs ole32.dll from System32 on PATH, and some shells/launchers leave it out,
# which breaks the import with a cryptic "find_library() did not manage to locate" error.
_system32 = os.path.join(os.environ.get("SystemRoot", r"C:\Windows"), "System32")
if _system32.lower() not in [p.lower() for p in os.environ.get("PATH", "").split(os.pathsep)]:
    os.environ["PATH"] = os.environ.get("PATH", "") + os.pathsep + _system32

import numpy as np
import requests
import soundcard as sc

from settings import load_config, reel_url

SAMPLE_RATE = 48000
CHUNK_FRAMES = 1024  # ~21 ms: short enough to catch the splash onset quickly


def get_loopback_mic():
    speaker = sc.default_speaker()
    return sc.get_microphone(id=str(speaker.name), include_loopback=True)


def loudness(chunk):
    mono = chunk.mean(axis=1) if chunk.ndim == 2 else chunk
    return float(np.sqrt(np.mean(np.square(mono))))


def send_notification(config):
    url = reel_url(config)
    token = config["reel_server_token"]
    headers = {
        "Title": config["notification_title"],
        "Click": f"{url}?token={token}",
        # ntfy only documents action buttons on Android/web; on iPhone/Watch the Click above is what works.
        "Actions": f"http, Reel!, {url}, method=POST, headers.Authorization=Bearer {token}, clear=true",
        "Priority": "high",
        "Tags": "fish",
    }
    try:
        resp = requests.post(
            f"{config['ntfy_server']}/{config['ntfy_topic']}",
            data=config["notification_body"].encode("utf-8"),
            headers=headers,
            timeout=5,
        )
        print(f"[splash_listener] Notification sent (status {resp.status_code})")
    except requests.RequestException as e:
        print(f"[splash_listener] Failed to send notification: {e}")


def calibrate(mic):
    print("[splash_listener] Calibration: go fish and note the level when the bobber splashes.")
    print("[splash_listener] Ctrl+C to stop.\n")
    with mic.recorder(samplerate=SAMPLE_RATE) as rec:
        while True:
            level = loudness(rec.record(numframes=CHUNK_FRAMES))
            bar = "#" * min(int(level * 100), 80)
            print(f"\rlevel: {level:.4f}  {bar:<80}", end="", flush=True)


def listen(mic, config):
    threshold = config["audio_threshold"]
    cooldown = config["cooldown_seconds"]
    last_trigger = 0.0
    print(f"[splash_listener] Listening. threshold={threshold}, cooldown={cooldown}s")
    print("[splash_listener] Ctrl+C to stop.\n")
    with mic.recorder(samplerate=SAMPLE_RATE) as rec:
        while True:
            level = loudness(rec.record(numframes=CHUNK_FRAMES))
            now = time.monotonic()
            if level >= threshold and now - last_trigger >= cooldown:
                last_trigger = now
                print(f"\n[splash_listener] Splash! level={level:.4f}")
                send_notification(config)
            else:
                print(f"\rlevel: {level:.4f}", end="", flush=True)


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--calibrate", action="store_true", help="show live loudness, send nothing")
    parser.add_argument("--test-notification", action="store_true", help="send one notification and exit")
    args = parser.parse_args()

    config = load_config()

    if args.test_notification:
        send_notification(config)
        return

    mic = get_loopback_mic()
    print(f"[splash_listener] Listening to: {mic.name}")
    if args.calibrate:
        calibrate(mic)
    else:
        listen(mic, config)


if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        print("\n[splash_listener] Stopped.")
