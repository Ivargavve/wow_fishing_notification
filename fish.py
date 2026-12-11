"""Starts everything in one window: the reel server and the splash listener.

Close the window (X) or press Ctrl+C to stop. No more notifications are sent after that.
"""

import ctypes
import threading
import traceback


def main():
    ctypes.windll.kernel32.SetConsoleTitleW("WoW Fishing Notification")
    print("=== WoW Fishing Notification ===")
    print("Close this window or press Ctrl+C to stop.\n")

    # Imported here so a missing config.json shows up as a readable message in this window.
    import reel_server
    import splash_listener
    from settings import load_config

    config = load_config()
    server = reel_server.create_server()
    threading.Thread(target=server.serve_forever, daemon=True).start()

    # Looting is louder than the splash itself, so stop listening briefly after a loot.
    # Not after a cast: casting is quiet, and a fast bite right after it must still be heard.
    pause = config.get("pause_after_tap_seconds", 3.0)
    splash_listener.listen(
        splash_listener.get_loopback_mic(),
        config,
        is_paused=lambda: reel_server.seconds_since_last_loot() < pause,
        on_splash=reel_server.on_splash,
    )


if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        print("\nStopped. No more notifications will be sent.")
    except SystemExit as e:
        # Launched from a shortcut, the window would otherwise vanish before the error can be read.
        if e.code not in (None, 0):
            print(f"\n{e.code}")
            input("\nPress Enter to close.")
    except Exception:
        traceback.print_exc()
        input("\nSomething went wrong (see above). Press Enter to close.")
