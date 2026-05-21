import asyncio
import requests
import os
import time
from datetime import datetime
from telegram import Bot

# =====================
# CONFIG
# =====================

BOT_TOKEN = "8459659309:AAHeNaXsMg9QS8OOcsUK7J3AUaiKdGoE1Js"
CHANNEL_ID = -1003992359583
CHECK_INTERVAL = 1800  # 30 min

URLS = {
    "HTTP": "https://raw.githubusercontent.com/iplocate/free-proxy-list/main/protocols/http.txt",
    "SOCKS4": "https://raw.githubusercontent.com/iplocate/free-proxy-list/main/protocols/socks4.txt",
    "SOCKS5": "https://raw.githubusercontent.com/iplocate/free-proxy-list/main/protocols/socks5.txt",
}

bot = Bot(token=BOT_TOKEN)
last_data = {}

# =====================
# SAFE FETCH (no crash)
# =====================

def fetch(url):
    try:
        r = requests.get(
            url,
            timeout=60,
            headers={"User-Agent": "Mozilla/5.0"}
        )

        if r.status_code != 200:
            print(f"[ERROR] HTTP {r.status_code}")
            return []

        return list(set(
            p.strip()
            for p in r.text.splitlines()
            if p.strip()
        ))

    except Exception as e:
        print(f"[FETCH ERROR] {e}")
        return []

# =====================
# CHECK UPDATE
# =====================

def is_updated(t, data):
    global last_data

    old = last_data.get(t)

    if old is None:
        last_data[t] = set(data)
        return True

    if set(data) != old:
        last_data[t] = set(data)
        return True

    return False

# =====================
# SAVE FILE
# =====================

def save_file(t, data):
    now = datetime.now().strftime("%Y-%m-%d_%H-%M")
    file = f"{t}_{now}.txt"

    with open(file, "w", encoding="utf-8") as f:
        f.write("\n".join(data))

    return file

# =====================
# SEND SAFE (no crash)
# =====================

async def send(file, t, count):
    try:
        now = datetime.now().strftime("%Y-%m-%d %H:%M")

        caption = f"""
🔥 Proxy Update
📦 Type: {t}
📊 Count: {count}
🕒 Time: {now}
"""

        with open(file, "rb") as f:
            await bot.send_document(
                chat_id=CHANNEL_ID,
                document=f,
                caption=caption
            )

        print(f"[SENT] {file}")

    except Exception as e:
        print(f"[TELEGRAM ERROR] {e}")

# =====================
# MAIN JOB (protected)
# =====================

async def job():
    try:
        print(f"\n[{datetime.now()}] Checking...")

        for t, url in URLS.items():

            data = fetch(url)

            if not data:
                print(f"[EMPTY] {t}")
                continue

            if not is_updated(t, data):
                print(f"[NO UPDATE] {t}")
                continue

            file = save_file(t, data)
            await send(file, t, len(data))

            try:
                os.remove(file)
            except:
                pass

    except Exception as e:
        print(f"[JOB CRASH PROTECTED] {e}")

# =====================
# MAIN LOOP (never stop)
# =====================

async def runner():
    print("BOT STARTED (STABLE MODE)")

    while True:
        try:
            await job()

        except Exception as e:
            print(f"[LOOP ERROR] {e}")

        # مهم: لا ينهار حتى لو كل شيء فشل
        await asyncio.sleep(CHECK_INTERVAL)

# =====================
# AUTO RECOVERY START
# =====================

while True:
    try:
        asyncio.run(runner())

    except Exception as e:
        print(f"[FATAL RESTART] {e}")
        time.sleep(5)