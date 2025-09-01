# telegram.py

import requests

TELEGRAM_TOKEN = ""
TELEGRAM_CHAT_ID = ""

def send_telegram(message):
    url = f"https://api.telegram.org/bot{TELEGRAM_TOKEN}/sendMessage"
    payload = {
        "chat_id": TELEGRAM_CHAT_ID,
        "text": message,
        "parse_mode": "Markdown"
    }
    try:
        response = requests.post(url, data=payload)
        if response.status_code != 200:
            print(f"❌ Telegram error {response.status_code}: {response.text}")
    except Exception as e:
        print(f"❌ Telegram exception: {e}")
