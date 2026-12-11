# WoW Fishing Notification

Get a notification on your phone or Apple Watch when your fishing bobber
splashes in World of Warcraft, then tap it to reel in. You can step away from
the keyboard while you fish.

The script never fishes by itself. **You** press the key every time, just from
your phone or wrist instead of the keyboard.

```
 WoW splash sound ──► splash_listener.py ──► ntfy.sh ──► 🔔 "Fish on!"   [Reel]
                                                              │  press Reel
 WoW loots        ◄── reel_server.py ◄────────────────────────┘
                            │
                            └──────────► ntfy.sh ──► 🔔 "Caught!"    [Cast]
                                                              │  press Cast
 WoW casts again  ◄── reel_server.py ◄────────────────────────┘
```

The button tells you which step you're on: **Reel** means a fish is waiting,
and **Cast** means you've looted and can throw your line again.

## What you need

| Where             | What                                                                      |
|-------------------|---------------------------------------------------------------------------|
| Gaming PC         | Windows, [Python 3.9+](https://www.python.org/downloads/), WoW            |
| iPhone            | The free **ntfy** app ([App Store](https://apps.apple.com/app/ntfy/id1625396347)) |
| Apple Watch       | Nothing to install. It shows the iPhone's ntfy notifications.             |
| Network           | Your PC and phone on the **same home network** (see step 7)               |

No accounts, no sign-ups, nothing to pay for.

## Setup (one time)

### 1. Download this project

```
git clone https://github.com/Ivargavve/wow_fishing_notification.git
cd wow_fishing_notification
```

(Or click **Code → Download ZIP** on GitHub and unzip it.)

### 2. Install the Python packages

```
pip install -r requirements.txt
```

### 3. Create your config

```
python setup_config.py
```

This creates `config.json` with your own private notification topic and
password, and fills in your PC's network address. It prints your **topic
name**. You'll need it in the next step.

> `config.json` is private and is never uploaded to GitHub. Anyone who knows
> your topic name can read your notifications.

### 4. Set up your phone

1. Install the **ntfy** app.
2. Open it, tap **+** (Subscribe to topic) and enter the topic name from step 3.
   Leave the server as the default (`ntfy.sh`).
3. Allow notifications when it asks.

### 5. Set up your Apple Watch (optional)

The Watch shows the iPhone's notifications whenever the iPhone is locked and
the Watch is on your wrist. Make sure ntfy is allowed:

**iPhone → Watch app → Notifications → scroll to ntfy → turn it on**
(Mirror iPhone alerts).

### 6. Create the desktop shortcut

```
python create_shortcut.py
```

This puts a **WoW Fishing** shortcut on your desktop. Double-clicking it opens
a window that runs everything.

### 7. Check that your phone can reach your PC

1. Double-click **WoW Fishing** on your desktop. If Windows Firewall asks,
   click **Allow** for **Private networks**.
2. The window prints a test link like `http://192.168.1.23:5055/health`.
   Open that link in your phone's browser **while the phone is on Wi-Fi**.
3. If you see **"Reel server is reachable"**, this step is done. If not, see
   [Troubleshooting](#troubleshooting).

### 8. Send yourself a test notification

With the **WoW Fishing** window still open, open a terminal in this folder and run:

```
python splash_listener.py --test-notification
```

You should get a "Fish on!" notification. Tap it: the page should say
**Caught!**, and the PC presses `v`. Click into an empty Notepad window first to
see the `v` appear.

### 9. Find the right splash volume (calibration)

In WoW, go to **Options → Sound**: turn **Music**, **Ambience** and **Dialog**
down and **Sound Effects** up.

Close the **WoW Fishing** window if it's open, then run:

```
python splash_listener.py --calibrate
```

1. Cast your line, then **don't loot**. Just wait for the splash.
   (Looting is louder than the splash, so it would spoil the measurement.)
2. When the bobber splashes, read **highest so far**, for example `0.025`.
3. Stop with **Ctrl+C**.
4. Open `config.json` and set `audio_threshold` to about **two thirds** of
   that number, for example `0.016`.

The level is averaged over half a second, so short sounds like casting barely
register. The ~1-second splash is what stands out.

## Every time you fish

1. In WoW, bind fishing to the key in `config.json` → `fishing_key` (default `v`).
2. Double-click **WoW Fishing** on your desktop.
3. Click back into WoW, cast, and walk away.
4. "Fish on!" arrives: press **Reel**. You loot, and a "Caught!" notification
   arrives.
5. Press **Cast** to throw your line again. Repeat from step 4.

Tapping the notification itself instead of the button works too. It opens a
page that does the same thing, and after reeling it shows a **Cast** button.

The window shows what's happening:

```
[21:04:12] Reel server ready on port 5055, fishing key 'v'
[21:04:12] Waiting for a splash...
[21:05:40] Splash detected (level 0.025) -> sending notification
[21:05:40] Notification sent to your phone (Reel)
[21:05:43] Reel tapped -> pressed 'v'
[21:05:43] Notification sent to your phone (Cast)
[21:05:47] Cast tapped -> pressed 'v'
```

**To stop:** close the window (X) or press **Ctrl+C** in it. After that, no
more notifications are sent.

Keep WoW as the active window. The key goes to whichever window is active.

## Settings (`config.json`)

| Setting              | What it does                                                    |
|----------------------|-----------------------------------------------------------------|
| `fishing_key`        | Key pressed for both Reel and Cast (one fishing key, for example from a fishing addon) |
| `audio_threshold`    | How loud a sound must be, averaged over half a second, to count as a splash (see step 9) |
| `cooldown_seconds`   | Ignore further sounds for this long after a splash (stops duplicate notifications) |
| `pause_after_tap_seconds` | Stop listening for this long after a tap, so the loot sound doesn't count as a splash |
| `pc_lan_ip`          | Your PC's address on the home network                           |
| `reel_server_port`   | Port the reel server listens on                                 |
| `ntfy_topic`         | Your private notification channel. Keep it secret.              |
| `reel_server_token`  | Password the phone sends with the tap. Keep it secret.          |
| `notification_title` / `notification_body` | Text in the notification                 |

To start over with a new topic and token: `python setup_config.py --force`
(then subscribe to the new topic in the app).

## Troubleshooting

**The phone can't open the `/health` link (step 7)**
- The phone must be on your home **Wi-Fi**, not mobile data.
- The PC must be connected **through your router**. If the PC is plugged
  straight into the modem or a wall jack, it ends up on a different network
  from your phone. `setup_config.py` warns you about this. Fix it by plugging
  the PC into one of the router's LAN ports (or using Wi-Fi), then run
  `python setup_config.py --force` again.
- Your PC's IP may have changed. Run `ipconfig`, compare it with `pc_lan_ip` in
  `config.json`, and update it.
- Windows Firewall: allow Python on **Private networks**, and make sure your
  Wi-Fi/Ethernet network is set to **Private**, not Public, in Windows settings.

**The notification arrives but the key doesn't register in WoW**
- If WoW runs as Administrator, start the notifier as Administrator too:
  right-click **WoW Fishing** → **Run as administrator**. Windows blocks normal programs from sending keys to
  administrator ones.
- Make sure WoW is the active window.

**There's no notification when the bobber splashes**
- Run `--calibrate` again and lower `audio_threshold`.
- WoW must play through your **default** Windows audio output device.

**Too many notifications (music or other sounds trigger it)**
- Raise `audio_threshold`, or turn down the other WoW sound sliders.

**The Reel/Cast button doesn't show up**
- Tap the notification itself instead. It opens a page that does the same
  thing.

## Limitations

- Works only while your phone is on the same home network as the PC. Away from
  home the notification still arrives, but tapping it does nothing.
- It detects loud sounds, not the splash itself, so other loud in-game sounds
  can trigger it. Good calibration matters.

## Project files

| File                  | Purpose                                                  |
|-----------------------|----------------------------------------------------------|
| `fish.py`             | Runs everything in one window (what the shortcut starts) |
| `notifications.py`    | Sends the "Fish on!" (Reel) and "Caught!" (Cast) notifications |
| `setup_config.py`     | Creates your private `config.json`                       |
| `create_shortcut.py`  | Puts the **WoW Fishing** shortcut on your desktop        |
| `reel_server.py`      | Receives your tap and presses the fishing key            |
| `splash_listener.py`  | Listens for the splash and sends the notification        |
| `settings.py`         | Shared config loading                                    |
| `config.example.json` | Template that `setup_config.py` builds from              |
| `docs/status.md`      | Development notes and what's left to do                  |
