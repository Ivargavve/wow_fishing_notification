"""Sends notifications to your phone via ntfy.sh, each with a "Fish" button."""

import requests

from settings import log, server_url


def send_notification(config, title, body):
    url = f"{server_url(config)}/fish"
    token = config["reel_server_token"]
    headers = {
        "Title": title,
        "Click": f"{url}?token={token}",
        "Actions": f"http, Fish, {url}, method=POST, headers.Authorization=Bearer {token}, clear=true",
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
        return
    if resp.ok:
        log(f"Notification sent to your phone: {title}")
    else:
        log(f"ntfy refused the notification (status {resp.status_code})")


def send_fish_notification(config):
    send_notification(config, config["notification_title"], config["notification_body"])
