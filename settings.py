import json
import sys
from pathlib import Path

CONFIG_PATH = Path(__file__).parent / "config.json"
EXAMPLE_CONFIG_PATH = Path(__file__).parent / "config.example.json"


def load_config():
    if not CONFIG_PATH.exists():
        sys.exit("config.json not found. Run `python setup_config.py` first (see README).")
    with open(CONFIG_PATH, encoding="utf-8") as f:
        return json.load(f)


def reel_url(config):
    return f"http://{config['pc_lan_ip']}:{config['reel_server_port']}/reel"
