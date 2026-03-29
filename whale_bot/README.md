# Kalshi + Polymarket Whale Alert Bot

This program watches **Kalshi** and **Polymarket** for **very large trades** on **political** or **war / conflict** style markets, then sends you an **email** when it spots one.

**Important legal note (read this):** This tool is for **informational and research purposes only**. It is **not** financial, legal, or trading advice. Prediction markets involve risk. You are responsible for how you use this software and for complying with laws and site terms in your area.

---

## Who this README is for

These instructions are written for someone who is **not** a programmer. Follow the steps **in order**. If a step says “open Terminal,” that means the command-line app on your Mac (or the equivalent on your computer).

---

## STEP 1 — Install Python (if you don’t already have it)

1. Open your web browser.
2. Go to: [https://www.python.org/downloads/](https://www.python.org/downloads/)
3. Download **Python 3.9 or newer** for your computer (3.10+ recommended).
4. Run the installer. On Windows, check the box that says **“Add Python to PATH”** before you finish.

**Check that it worked:** Open Terminal (Mac) or Command Prompt (Windows) and type:

```bash
python3 --version
```

(On some Windows computers you may need to type `python --version` instead.)

You should see a version number like `Python 3.12.x`. If you see an error, Python is not installed correctly yet—repeat this step.

---

## STEP 2 — Get a copy of this project on your computer

### Option A — You use GitHub

1. Install **Git** if needed: [https://git-scm.com/downloads](https://git-scm.com/downloads)
2. Open Terminal.
3. Go to the folder where you keep projects (example for Mac):

```bash
cd ~/Downloads
```

4. Clone the repository (replace the URL with **your** repo URL):

```bash
git clone https://github.com/YOUR_USERNAME/YOUR_REPO_NAME.git
cd YOUR_REPO_NAME/whale_bot
```

### Option B — You downloaded a ZIP file

1. Unzip the file.
2. Open Terminal.
3. Go into the `whale_bot` folder inside the project. Example:

```bash
cd ~/Downloads/KalshiBot/whale_bot
```

(Your path might be different; the goal is to be **inside** the folder that contains `bot.py`.)

**Check that you are in the right folder:** Run:

```bash
ls
```

You should see files including **`bot.py`**, **`config.py`**, and **`requirements.txt`**.

---

## STEP 3 — Install the Python packages this bot needs

While you are still inside the `whale_bot` folder in Terminal, run **exactly**:

```bash
python3 -m pip install -r requirements.txt
```

If `python3` does not work on your computer, try:

```bash
python -m pip install -r requirements.txt
```

Wait until it finishes without errors.

---

## STEP 4 — Create a Gmail “App Password” (required for email)

The bot sends mail through **Gmail**. Google does **not** let normal passwords work for this kind of program. You must use an **App Password**.

### 4a — Turn on 2-Step Verification for your Google account

1. Open: [https://myaccount.google.com/security](https://myaccount.google.com/security)
2. Sign in.
3. Find **“2-Step Verification”** and **turn it ON** if it is not already on.

### 4b — Create the App Password

1. Still on Google Account security, search the page for **“App passwords”**  
   Or open: [https://myaccount.google.com/apppasswords](https://myaccount.google.com/apppasswords)
2. You may need to sign in again.
3. Under **“Select app”**, choose **Mail** (or “Other” and type `Whale Bot`).
4. Under **“Select device”**, choose your computer name or “Other.”
5. Click **Create**.
6. Google will show a **16-character password** (often shown as four groups of four letters).  
   **Copy it and keep it secret.** This is **not** your normal Gmail password.

You will paste this App Password into an environment variable in the next step.

---

## STEP 5 — Set your email addresses and App Password

You need to tell the bot:

- Which Gmail account sends the email (`EMAIL_SENDER`)
- The App Password for that account (`EMAIL_PASSWORD`)
- Which inbox receives the alerts (`EMAIL_RECIPIENT`)

### Easiest method (Mac or Linux, current Terminal window only)

Run these commands **one line at a time**, replacing the example values with yours:

```bash
export EMAIL_SENDER="youraddress@gmail.com"
export EMAIL_PASSWORD="paste-your-16-char-app-password-here"
export EMAIL_RECIPIENT="where-to-receive-alerts@gmail.com"
```

Notes:

- Use **straight double quotes** `"..."` around the values.
- The App Password may look like `abcd efgh ijkl mnop` — you can type it **with or without spaces**, both usually work.

### Windows (Command Prompt)

```cmd
set EMAIL_SENDER=youraddress@gmail.com
set EMAIL_PASSWORD=paste-your-16-char-app-password-here
set EMAIL_RECIPIENT=where-to-receive-alerts@gmail.com
```

### Optional — Change how often the bot checks (default: every 60 seconds)

```bash
export POLL_INTERVAL_SECONDS=120
```

### Optional — Change the minimum trade size in US dollars (default: 5000)

```bash
export KALSHI_MIN_TRADE_VALUE_USD=5000
export POLY_MIN_TRADE_VALUE_USD=5000
```

You can also edit the defaults in **`config.py`**, but environment variables override those values.

---

## STEP 6 — Run the bot (normal mode)

Make sure you are still inside the `whale_bot` folder.

```bash
python3 bot.py
```

Or, if your computer uses `python`:

```bash
python bot.py
```

**What you should see:** Lines in the terminal that say **“Poll done”** and counts for Kalshi and Polymarket. The bot runs until you stop it.

**How to stop it:** Press **`Ctrl + C`** on your keyboard. The bot saves its memory file (`seen.json`) so it does not spam duplicate alerts after a restart.

---

## STEP 7 — Run the bot in the background (optional, Mac / Linux)

If you close Terminal, the normal run mode stops. To keep it running after you log out, use **`nohup`**.

1. Go to the `whale_bot` folder.
2. Run (example):

```bash
nohup python3 bot.py >> whale_bot.log 2>&1 &
```

3. To see recent logs:

```bash
tail -f whale_bot.log
```

4. To find and stop the background process later:

```bash
ps aux | grep bot.py
kill PUT_THE_NUMBER_HERE
```

(Replace `PUT_THE_NUMBER_HERE` with the **PID** number from the list.)

---

## STEP 8 — Run the bot as a systemd service (optional, Linux servers)

These steps assume a Linux server with **systemd** and Python already installed.

### 8a — Pick a user and folder

Example: user `ubuntu`, project at `/home/ubuntu/KalshiBot/whale_bot`.

### 8b — Create a service file

```bash
sudo nano /etc/systemd/system/whale-bot.service
```

Paste (edit paths and user to match your machine):

```ini
[Unit]
Description=Kalshi Polymarket Whale Alert Bot
After=network-online.target

[Service]
Type=simple
User=ubuntu
WorkingDirectory=/home/ubuntu/KalshiBot/whale_bot
Environment=EMAIL_SENDER=youraddress@gmail.com
Environment=EMAIL_PASSWORD=your-app-password
Environment=EMAIL_RECIPIENT=youraddress@gmail.com
ExecStart=/usr/bin/python3 /home/ubuntu/KalshiBot/whale_bot/bot.py
Restart=always
RestartSec=10

[Install]
WantedBy=multi-user.target
```

Save and exit.

### 8c — Enable and start

```bash
sudo systemctl daemon-reload
sudo systemctl enable whale-bot
sudo systemctl start whale-bot
sudo systemctl status whale-bot
```

View logs:

```bash
journalctl -u whale-bot -f
```

---

## How it works (short version)

| Piece | What it does |
|--------|----------------|
| **Kalshi** | Reads public trades from the Kalshi Trade API (default base URL in `config.py`). Old `trading-api.kalshi.com` URLs may redirect; the bot uses the current host by default. |
| **Polymarket** | Polymarket’s CLOB `GET /trades` requires API keys. This bot uses the **public** recent-trades feed at **`https://data-api.polymarket.com/trades`** instead, which is suitable for monitoring. Market tags (politics, elections, world, conflict) are loaded from the **Gamma API** when needed. |
| **Filters** | Keeps trades in **politics-tagged** (or keyword-matched) markets and above your **USD** threshold (`contracts × price`). |
| **seen.json** | Remembers trade IDs so you do not get the same alert twice. The file is trimmed to the **last 10,000** IDs. |
| **Email** | Sends **HTML** mail through **Gmail SMTP** (`smtp.gmail.com` port **465**, SSL). Subject uses **🐋** over **$10,000** and **🦈** from **$5,000** to **$10,000**. |

---

## Files in this folder

| File | Purpose |
|------|---------|
| `bot.py` | Main loop: poll, dedupe, log, email |
| `kalshi.py` | Kalshi API client |
| `polymarket.py` | Polymarket Data API + Gamma tags |
| `alerter.py` | Email sending |
| `config.py` | Settings (overridden by environment variables) |
| `seen.json` | Saved IDs (created/updated automatically) |
| `requirements.txt` | Python dependency list |

---

## Troubleshooting

| Problem | What to try |
|---------|-------------|
| **No emails** | Check `EMAIL_SENDER`, `EMAIL_PASSWORD` (App Password), and `EMAIL_RECIPIENT`. Check spam folder. |
| **“EMAIL_PASSWORD not set”** in logs | You did not export `EMAIL_PASSWORD` in this Terminal session, or it is still the placeholder in `config.py`. |
| **pip errors** | Run `python3 -m pip install --upgrade pip` then retry Step 3. |
| **Permission errors on `seen.json`** | Make sure the bot can write inside the `whale_bot` folder. |

---

## Support

If something fails, copy the **full error message** from the terminal (or log file) when asking for help. That message is the fastest way to find the problem.
