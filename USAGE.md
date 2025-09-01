# Quick Start — Heikin Ashi + EMA Forex Bot
**Author:** Abdulrasaq Babatunde (aka TuNeX)

This guide shows a new user exactly how to configure and run the trading bot.

---

## 1) Install Python
- Download Python **3.9 or newer** from [https://www.python.org/downloads/](https://www.python.org/downloads/).  
- Verify installation:
```bash
python --version
pip --version
```

---

## 2) Clone or Download the Project
- Clone with Git:
```bash
git clone https://github.com/YourUser/forex-bot.git
cd forex-bot
```
- Or click **Code → Download ZIP**, then unzip it and open the folder.

---

## 3) Install Dependencies
Inside the project folder, run:
```bash
pip install -r requirements.txt
```
This will install all required packages: `MetaTrader5`, `pandas`, `pytz`, `requests`.

---

## 4) Configure Settings
- Open **config.py** and set your MT5 account number, password, and server.  
- Open **telegram.py** and set your Telegram bot token + chat ID.  

⚠️ Do not commit your real credentials if you fork this repo.

---

## 5) Run the Bot
```bash
python main.py
```

The bot will connect to MT5, fetch candles, check conditions, and place trades automatically.  
Alerts are also sent to Telegram.

---

## Troubleshooting
- **MT5 connection failed** → Check your account credentials and MT5 terminal path.  
- **No trades** → Ensure markets are open and it is within Nigeria trading hours (8 AM–4 PM WAT).  
- **Telegram errors** → Verify your bot token and chat ID.  

---

## License
MIT License — © 2025 Abdulrasaq Babatunde (aka TuNeX)
