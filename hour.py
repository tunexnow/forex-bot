# hour.py

from datetime import datetime
import pytz
import sys

# Define timezones
NIGERIA_TZ = pytz.timezone("Africa/Lagos")

# Trading session hours in Nigeria time
START_HOUR_WAT = 8   # 8:00 AM
END_HOUR_WAT = 16    # 4:00 PM

def is_trading_hour():
    """Returns True if current Nigeria time is within trading hours."""
    now_nigeria = datetime.now(NIGERIA_TZ)
    return START_HOUR_WAT <= now_nigeria.hour < END_HOUR_WAT

def log_if_outside_trading():
    """Logs a message if outside trading session (used inside bot loop)."""
    now_nigeria = datetime.now(NIGERIA_TZ).strftime("[%H:%M:%S]")
    if not is_trading_hour():
        print(f"{now_nigeria} ❌ Outside trading session. Bot will wait...")
        return False
    return True

def shutdown_if_past_hours():
    """Shuts down bot automatically if it's past END_HOUR_WAT in Nigeria."""
    now = datetime.now(NIGERIA_TZ)
    if now.hour >= END_HOUR_WAT:
        print(f"[{now.strftime('%H:%M:%S')}] ⛔ Trading hours over. Bot shutting down.")
        sys.exit()
