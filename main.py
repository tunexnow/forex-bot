import pandas as pd
import time
from datetime import datetime, timedelta
import pytz
from statistics import mean
import MetaTrader5 as mt5

# === Custom Modules ===
from config import MT5_ACCOUNT, MT5_PASSWORD, MT5_SERVER
from indicator import compute_ema
from hour import is_trading_hour, log_if_outside_trading, shutdown_if_past_hours
from telegram import send_telegram
from news_filter import check_red_news

# === CONFIG ===
SYMBOLS = ["EURUSDm", "GBPUSDm", "USDJPYm", "USDCHFm","AUDUSDm","NZDUSDm","USDCADm","EURJPYm","GBPJPYm"]
TIMEFRAME = mt5.TIMEFRAME_M1
LOT = 0.01
EMA_PERIOD = 20
SPREAD_LIMIT = 30
SR_LOOKBACK = 50
SR_DISTANCE_PIPS = 15
ATR_PERIOD = 14
MIN_ATR_PIPS = 5
MTF_TIMEFRAME = mt5.TIMEFRAME_M5

# === EXNESS TERMINAL PATH ===
MT5_PATH = r"C:\Program Files\MetaTrader 5 EXNESS\terminal64.exe"

def ensure_mt5_connection():
    if not mt5.initialize(path=MT5_PATH, login=MT5_ACCOUNT, password=MT5_PASSWORD, server=MT5_SERVER):
        print("⚠️ Lost MT5 connection. Reconnecting...")
        attempts = 0
        while not mt5.initialize(path=MT5_PATH, login=MT5_ACCOUNT, password=MT5_PASSWORD, server=MT5_SERVER):
            attempts += 1
            print(f"🔁 Retry attempt {attempts}...")
            time.sleep(5)
        print("✅ Reconnected to MT5.")


ensure_mt5_connection()
print("✅ MT5 initialized successfully.")

def fetch_candles(symbol, tf=TIMEFRAME):
    utc_from = datetime.now(pytz.utc) - timedelta(minutes=60)
    rates = mt5.copy_rates_from(symbol, tf, utc_from, 100)
    if rates is None or len(rates) == 0:
        print(f"❌ No candle data for {symbol} [{tf}]. Skipping.")
        return pd.DataFrame()
    df = pd.DataFrame(rates)
    if 'time' not in df.columns:
        print(f"⚠️ 'time' column missing for {symbol}.")
        return pd.DataFrame()
    df['time'] = pd.to_datetime(df['time'], unit='s')
    return df

def get_heikin_ashi(candles):
    ha = pd.DataFrame()
    ha['close'] = (candles['open'] + candles['high'] + candles['low'] + candles['close']) / 4
    ha['open'] = 0.0
    ha.loc[0, 'open'] = (candles['open'].iloc[0] + candles['close'].iloc[0]) / 2
    for i in range(1, len(candles)):
        ha.loc[i, 'open'] = (ha.loc[i - 1, 'open'] + ha.loc[i - 1, 'close']) / 2
    ha['high'] = candles[['high', 'open', 'close']].max(axis=1)
    ha['low'] = candles[['low', 'open', 'close']].min(axis=1)
    return ha

def compute_atr(candles, period=ATR_PERIOD):
    tr = candles['high'] - candles['low']
    return tr.rolling(window=period).mean().iloc[-1]

def get_mtf_bias(symbol):
    candles_m5 = fetch_candles(symbol, tf=MTF_TIMEFRAME)
    if candles_m5.empty:
        return None
    ema_m5 = compute_ema(candles_m5, EMA_PERIOD)
    return "bullish" if candles_m5['close'].iloc[-1] > ema_m5.iloc[-1] else "bearish"

def is_valid_buy(ha, price, ema):
    body_top = max(ha['open'].iloc[-2], ha['close'].iloc[-2])
    body_bottom = min(ha['open'].iloc[-2], ha['close'].iloc[-2])
    wick_back = ha['low'].iloc[-1] <= body_bottom
    breakout = ha['close'].iloc[-2] > ha['open'].iloc[-2] and ha['low'].iloc[-2] == ha['open'].iloc[-2]
    return breakout and ha['close'].iloc[-1] > ha['open'].iloc[-1] and price > ema and wick_back

def is_valid_sell(ha, price, ema):
    body_top = max(ha['open'].iloc[-2], ha['close'].iloc[-2])
    body_bottom = min(ha['open'].iloc[-2], ha['close'].iloc[-2])
    wick_back = ha['high'].iloc[-1] >= body_top
    breakdown = ha['close'].iloc[-2] < ha['open'].iloc[-2] and ha['high'].iloc[-2] == ha['open'].iloc[-2]
    return breakdown and ha['close'].iloc[-1] < ha['open'].iloc[-1] and price < ema and wick_back

def place_order(symbol, direction):
    tick = mt5.symbol_info_tick(symbol)
    if not tick:
        print(f"❌ Tick fetch failed: {symbol}")
        return
    spread = abs(tick.ask - tick.bid) / mt5.symbol_info(symbol).point
    if spread > SPREAD_LIMIT:
        print(f"❌ Spread too high on {symbol}: {spread} points")
        return
    price = tick.ask if direction == "buy" else tick.bid
    point = mt5.symbol_info(symbol).point
    candles = fetch_candles(symbol)
    if candles.empty:
        return
    ha = get_heikin_ashi(candles)
    sl_candle = None
    if direction == "buy":
        for i in range(len(ha) - 3, -1, -1):
            if ha['close'].iloc[i] < ha['open'].iloc[i]:
                sl_candle = ha.iloc[i]
                break
        if not sl_candle:
            return
        sl = sl_candle['low'] - 2 * point
        tp = price + (price - sl)
    else:
        for i in range(len(ha) - 3, -1, -1):
            if ha['close'].iloc[i] > ha['open'].iloc[i]:
                sl_candle = ha.iloc[i]
                break
        if not sl_candle:
            return
        sl = sl_candle['high'] + 2 * point
        tp = price - (sl - price)
    request = {
        "action": mt5.TRADE_ACTION_DEAL,
        "symbol": symbol,
        "volume": LOT,
        "type": mt5.ORDER_TYPE_BUY if direction == "buy" else mt5.ORDER_TYPE_SELL,
        "price": price,
        "sl": sl,
        "tp": tp,
        "deviation": 10,
        "magic": 123456,
        "comment": "HA_EMA_Bot",
        "type_time": mt5.ORDER_TIME_GTC,
        "type_filling": mt5.ORDER_FILLING_IOC,
    }
    result = mt5.order_send(request)
    if result.retcode == mt5.TRADE_RETCODE_DONE:
        print(f"✅ {symbol} {direction.upper()} placed at {price}")
        send_telegram(f"📢 *{symbol} {direction.upper()} SIGNAL*\\nEntry: {round(price, 5)}\\nSL: {round(sl, 5)}\\nTP: {round(tp, 5)}")
    else:
        print(f"❌ {symbol} order failed: {result.comment}")

# === RISK TRACKING ===
initial_balance = mt5.account_info().balance
last_reset_date = datetime.now().date()
DAILY_PROFIT_TARGET = 0.30
DAILY_LOSS_LIMIT = -0.25

print("🚀 Heikin Ashi + EMA bot started...")

while True:
    ensure_mt5_connection()
    if not is_trading_hour():
        log_if_outside_trading()
        print("🛑 Bot shutting down — outside trading session.")
        quit()
    shutdown_if_past_hours()

    current_date = datetime.now().date()
    if current_date != last_reset_date:
        initial_balance = mt5.account_info().balance
        last_reset_date = current_date
        print(f"🔄 Midnight reset — new base balance: {initial_balance:.2f}")
        send_telegram(f"🔄 New trading day started. Resetting base balance to {initial_balance:.2f}")

    current_balance = mt5.account_info().balance
    pnl_change = (current_balance - initial_balance) / initial_balance
    if pnl_change >= DAILY_PROFIT_TARGET:
        send_telegram(f"✅ Profit target +30% hit. Balance: {current_balance:.2f}")
        quit()
    if pnl_change <= DAILY_LOSS_LIMIT:
        send_telegram(f"⚠️ Loss limit -25% hit. Balance: {current_balance:.2f}")
        quit()

    positions = mt5.positions_get()
    open_symbols = [p.symbol for p in positions] if positions else []

    for symbol in SYMBOLS:
        timestamp = datetime.now().strftime("[%H:%M:%S]")
        if open_symbols.count(symbol) > 0:
            print(f"{timestamp} ⏸️ Skipping {symbol} — trade already open.")
            continue
        if check_red_news(symbol):
            print(f"{timestamp} 🚨 RED NEWS for {symbol}! Skipping.")
            continue
        candles = fetch_candles(symbol)
        if candles.empty:
            continue
        ha = get_heikin_ashi(candles)
        ema = compute_ema(candles, EMA_PERIOD).iloc[-1]
        current_price = candles['close'].iloc[-1]
        atr = compute_atr(candles)
        if atr < MIN_ATR_PIPS * mt5.symbol_info(symbol).point:
            print(f"{timestamp} ⚠️ ATR too low for {symbol}.")
            continue

        recent_high = candles['high'].iloc[-5:].max()
        recent_low = candles['low'].iloc[-5:].min()
        point = mt5.symbol_info(symbol).point
        if not (abs(current_price - recent_high) < SR_DISTANCE_PIPS * point or abs(current_price - recent_low) < SR_DISTANCE_PIPS * point):
            print(f"{timestamp} ⛔ {symbol} not near recent high/low.")
            continue

        mtf_bias = get_mtf_bias(symbol)
        if mtf_bias is None:
            continue
        if is_valid_buy(ha, current_price, ema):
            if mtf_bias != "bullish":
                print(f"{timestamp} ❌ Bias conflict. No BUY on {symbol}.")
                continue
            print(f"{timestamp} 📈 BUY signal on {symbol}")
            place_order(symbol, "buy")
            time.sleep(60)
        elif is_valid_sell(ha, current_price, ema):
            if mtf_bias != "bearish":
                print(f"{timestamp} ❌ Bias conflict. No SELL on {symbol}.")
                continue
            print(f"{timestamp} 📉 SELL signal on {symbol}")
            place_order(symbol, "sell")
            time.sleep(60)
    time.sleep(10)
