"""Listens to the PC's sound output for the fishing-bobber splash and sends a notification.

  python splash_listener.py --calibrate          show live loudness, send nothing
  python splash_listener.py --test-notification  send one notification right now
  python splash_listener.py                      the real thing
"""

import argparse
import os
import time
import warnings
from collections import deque

# soundcard needs ole32.dll from System32 on PATH, and some shells/launchers leave it out,
# which breaks the import with a cryptic "find_library() did not manage to locate" error.
_system32 = os.path.join(os.environ.get("SystemRoot", r"C:\Windows"), "System32")
if _system32.lower() not in [p.lower() for p in os.environ.get("PATH", "").split(os.pathsep)]:
    os.environ["PATH"] = os.environ.get("PATH", "") + os.pathsep + _system32

import numpy as np
import soundcard as sc

from notifications import send_fish_notification
from settings import load_config, log

# A few dropped milliseconds don't matter for a splash that lasts about a second, and the warning floods the window.
warnings.filterwarnings("ignore", category=sc.SoundcardRuntimeWarning)

SAMPLE_RATE = 48000
CHUNK_FRAMES = 1024  # ~21 ms per chunk
# Averaging over ~0.5 s: the splash is a ~1 s "shhh", while cast and click sounds
# are too short to fill the window, even when their peaks are louder.
WINDOW_CHUNKS = 24


def get_loopback_mic():
    speaker = sc.default_speaker()
    return sc.get_microphone(id=str(speaker.name), include_loopback=True)


def loudness(chunk):
    mono = chunk.mean(axis=1) if chunk.ndim == 2 else chunk
    return float(np.sqrt(np.mean(np.square(mono))))


def averaged_levels(mic):
    recent = deque(maxlen=WINDOW_CHUNKS)
    with mic.recorder(samplerate=SAMPLE_RATE) as rec:
        while True:
            recent.append(loudness(rec.record(numframes=CHUNK_FRAMES)))
            yield sum(recent) / len(recent)


def calibrate(mic):
    log("Calibration: cast, don't loot, and note the level when the bobber splashes. Ctrl+C to stop.\n")
    peak = 0.0
    for level in averaged_levels(mic):
        peak = max(peak, level)
        bar = "#" * min(int(level * 1000), 60)
        print(f"\rlevel: {level:.4f}  highest so far: {peak:.4f}  {bar:<60}", end="", flush=True)


def listen(mic, config, is_paused=lambda: False, on_splash=lambda: None):
    threshold = config["audio_threshold"]
    cooldown = config["cooldown_seconds"]
    last_trigger = 0.0
    log(f"Listening to: {mic.name} (threshold {threshold})")
    log("Waiting for a splash...")
    for level in averaged_levels(mic):
        now = time.monotonic()
        if level >= threshold and now - last_trigger >= cooldown and not is_paused():
            last_trigger = now
            log(f"Splash detected (level {level:.3f}) -> sending notification")
            on_splash()
            send_fish_notification(config)


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--calibrate", action="store_true", help="show live loudness, send nothing")
    parser.add_argument("--test-notification", action="store_true", help="send one notification and exit")
    args = parser.parse_args()

    config = load_config()

    if args.test_notification:
        send_fish_notification(config)
        return

    mic = get_loopback_mic()
    if args.calibrate:
        calibrate(mic)
    else:
        listen(mic, config)


if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        print()
        log("Stopped.")
