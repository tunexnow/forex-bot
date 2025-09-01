# Heikin Ashi + EMA Forex Bot (MetaTrader 5 + Python)

An automated trading bot that connects to MetaTrader 5, applies Heikin Ashi + EMA strategy, filters high-impact news, and manages risk with daily limits.  

Built by **Abdulrasaq Babatunde (aka TuNeX)**.

---

## ✨ Features
- Connects to MT5 and fetches live market data
- Heikin Ashi + EMA trading logic
- News filter to skip trades during red events
- Daily profit (+30%) and loss (-25%) limits with auto shutdown
- Trades only during Nigeria market hours (8 AM–4 PM)
- Sends trade alerts to Telegram

---

## ⚙️ Requirements
- Python 3.9+
- MetaTrader 5 terminal installed
- Packages: `MetaTrader5`, `pandas`, `pytz`, `requests`

---

## 🚀 Setup
1. Clone the repo:
   ```bash
   git clone https://github.com/tunexnow/forex-bot.git
   cd forex-bot
   ```

2. Install dependencies:
   ```bash
   pip install -r requirements.txt
   ```

3. Configure your credentials in `config.py`:
   ```python
   MT5_ACCOUNT = 12345678
   MT5_PASSWORD = "your-password"
   MT5_SERVER = "Exness-MT5Trial9"
   ```

4. Add your Telegram bot token & chat ID in `telegram.py`.

5. Run the bot:
   ```bash
   python main.py
   ```

---

## 📜 License
MIT License — © 2025 Abdulrasaq Babatunde (aka TuNeX)
