# WoW Fishing Notification

Get a notification on your phone or Apple Watch when your fishing bobber
splashes in World of Warcraft, then tap it to reel in. You can step away from
the keyboard while you fish.

The script never fishes by itself. **You** press the key every time, just from
your phone or wrist instead of the keyboard.

```
 WoW splash sound ──► splash_listener.py ──► ntfy.sh ──► 🔔 your phone / Watch
                                                              │  tap
 WoW gets the key ◄── reel_server.py ◄────────────────────────┘
```

## What you need

| Where             | What                                                                      |
|-------------------|---------------------------------------------------------------------------|
| Gaming PC         | Windows, [Python 3.9+](https://www.python.org/downloads/), WoW            |
| iPhone            | The free **ntfy** app ([App Store](https://apps.apple.com/app/ntfy/id1625396347)) |
| Android           | The free **ntfy** app (Google Play or F-Droid)                            |
| Apple Watch       | Nothing to install. It shows the iPhone's ntfy notifications.             |
| Network           | Your PC and phone on the **same home network** (see step 6)               |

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

### 6. Check that your phone can reach your PC

1. On the PC, start the reel server:
   ```
   python reel_server.py
   ```
   If Windows Firewall asks, click **Allow** for **Private networks**.
2. The server prints a test link like `http://192.168.1.23:5055/health`.
   Open that link in your phone's browser **while the phone is on Wi-Fi**.
3. If you see **"Reel server is reachable"**, this step is done. If not, see
   [Troubleshooting](#troubleshooting).

### 7. Send yourself a test notification

With `reel_server.py` still running, open a **second** terminal in the same folder:

```
python splash_listener.py --test-notification
```

You should get a "Fish on!" notification. Tap it: the page should say
**Caught!**, and the PC presses `v`. Click into an empty Notepad window first to
see the `v` appear.

### 8. Find the right splash volume (calibration)

In WoW, go to **Options → Sound** and turn **Music**, **Ambience** and
**Dialog** down, leaving **Sound Effects** up. The splash should be the loudest
thing you hear.

Then run:

```
python splash_listener.py --calibrate
```

and fish a few times. Watch the `level:` number:

- between casts (quiet) it might be around `0.02`
- at the splash it jumps up, for example to `0.30`

Open `config.json` and set `audio_threshold` to a value in between, for example
`0.15`. Stop calibration with **Ctrl+C**.

## Every time you fish

1. In WoW, bind fishing to the key in `config.json` → `fishing_key` (default `v`).
2. Terminal 1:
   ```
   python reel_server.py
   ```
3. Terminal 2:
   ```
   python splash_listener.py
   ```
4. Cast, walk away, and tap the notification when it arrives.

Keep the WoW window in focus. The key goes to whichever window is active.

## Settings (`config.json`)

| Setting              | What it does                                                    |
|----------------------|-----------------------------------------------------------------|
| `fishing_key`        | Key pressed when you tap the notification                       |
| `audio_threshold`    | How loud a sound must be to count as a splash (see step 8)      |
| `cooldown_seconds`   | Ignore further sounds for this long after a splash (stops duplicate notifications) |
| `pc_lan_ip`          | Your PC's address on the home network                           |
| `reel_server_port`   | Port the reel server listens on                                 |
| `ntfy_topic`         | Your private notification channel. Keep it secret.              |
| `reel_server_token`  | Password the phone sends with the tap. Keep it secret.          |
| `notification_title` / `notification_body` | Text in the notification                 |

To start over with a new topic and token: `python setup_config.py --force`
(then subscribe to the new topic in the app).

## Troubleshooting

**The phone can't open the `/health` link (step 6)**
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
- If WoW runs as Administrator, run `reel_server.py` from an Administrator
  terminal too. Windows blocks normal programs from sending keys to
  administrator ones.
- Make sure WoW is the active window.

**There's no notification when the bobber splashes**
- Run `--calibrate` again and lower `audio_threshold`.
- WoW must play through your **default** Windows audio output device.

**Too many notifications (music or other sounds trigger it)**
- Raise `audio_threshold`, or turn down the other WoW sound sliders.

**There's a "Reel!" button on the notification**
- The button works on Android. On iPhone and Apple Watch, tap the notification
  itself instead.

## Limitations

- Works only while your phone is on the same home network as the PC. Away from
  home the notification still arrives, but tapping it does nothing.
- It detects loud sounds, not the splash itself, so other loud in-game sounds
  can trigger it. Good calibration matters.

## Project files

| File                  | Purpose                                                  |
|-----------------------|----------------------------------------------------------|
| `setup_config.py`     | Creates your private `config.json`                       |
| `reel_server.py`      | Receives your tap and presses the fishing key            |
| `splash_listener.py`  | Listens for the splash and sends the notification        |
| `settings.py`         | Shared config loading                                    |
| `config.example.json` | Template that `setup_config.py` builds from              |
| `docs/status.md`      | Development notes and what's left to do                  |
