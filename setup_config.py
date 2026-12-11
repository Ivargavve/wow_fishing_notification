"""Creates config.json with a private ntfy topic, a random token and this PC's LAN IP."""

import ipaddress
import json
import secrets
import socket
import sys

from settings import CONFIG_PATH, EXAMPLE_CONFIG_PATH


def detect_lan_ip():
    with socket.socket(socket.AF_INET, socket.SOCK_DGRAM) as s:
        try:
            # A UDP connect sends no packets; it only makes the OS pick the outgoing interface.
            s.connect(("8.8.8.8", 80))
            return s.getsockname()[0]
        except OSError:
            return "127.0.0.1"


def main():
    if CONFIG_PATH.exists() and "--force" not in sys.argv:
        sys.exit("config.json already exists. Run with --force to overwrite it.")

    config = json.loads(EXAMPLE_CONFIG_PATH.read_text(encoding="utf-8"))
    config["ntfy_topic"] = f"wow-fish-{secrets.token_hex(8)}"
    config["reel_server_token"] = secrets.token_hex(16)
    config["pc_lan_ip"] = detect_lan_ip()
    CONFIG_PATH.write_text(json.dumps(config, indent=2) + "\n", encoding="utf-8")

    print("Created config.json\n")
    print(f"  Your ntfy topic:  {config['ntfy_topic']}")
    print("  -> subscribe to exactly this topic in the ntfy app on your phone.")
    print("  -> keep it private: anyone who knows it can read your notifications.\n")
    print(f"  This PC's IP:     {config['pc_lan_ip']}")

    if not ipaddress.ip_address(config["pc_lan_ip"]).is_private:
        print(
            "\n  WARNING: that doesn't look like a home-network address. Your PC may be\n"
            "  plugged straight into the modem/wall instead of your router, so your phone\n"
            "  won't be able to reach it. See 'Troubleshooting' in the README."
        )


if __name__ == "__main__":
    main()
