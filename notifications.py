"""Sends the phone notifications via ntfy.sh: "Reel" after a splash, "Cast" after reeling in."""

import requests

from settings import log, server_url


def _notify(config, title, body, button, path):
    url = f"{server_url(config)}{path}"
    token = config["reel_server_token"]
    headers = {
        "Title": title,
        "Click": f"{url}?token={token}",
        "Actions": f"http, {button}, {url}, method=POST, headers.Authorization=Bearer {token}, clear=true",
        "Priority": "high",
        "Tags": "fish",
    }
    try:
        resp = requests.post(
            f"{config['ntfy_server']}/{config['ntfy_topic']}",
            data=body.encode("utf-8"),
            headers=headers,
            timeout=5,
        )
    except requests.RequestException as e:
        log(f"Could not send notification: {e}")
        return False
    if not resp.ok:
        log(f"ntfy refused the notification (status {resp.status_code})")
    return resp.ok


def send_reel_notification(config):
    if _notify(config, config["notification_title"], config["notification_body"], "Reel", "/reel"):
        log("Notification sent to your phone (Reel)")


def send_cast_notification(config):
    if _notify(config, "Caught!", "Tap Cast to throw your line again", "Cast", "/cast"):
        log("Notification sent to your phone (Cast)")
