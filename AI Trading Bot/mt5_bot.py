import MetaTrader5 as mt5
import pandas as pd
import numpy as np
from ta.trend import EMAIndicator
from ta.momentum import RSIIndicator
from ta.volatility import AverageTrueRange
from sklearn.ensemble import RandomForestClassifier
import joblib
import time

# Initialize MT5
if not mt5.initialize():
    print("MT5 Initialization failed")
    quit()

symbol = "EURUSD"
timeframe = mt5.TIMEFRAME_M15

model = joblib.load("model.pkl")

def get_data():
    rates = mt5.copy_rates_from_pos(symbol, timeframe, 0, 500)
    df = pd.DataFrame(rates)
    df['time'] = pd.to_datetime(df['time'], unit='s')
    return df

def calculate_indicators(df):
    df['ema50'] = EMAIndicator(df['close'], window=50).ema_indicator()
    df['ema200'] = EMAIndicator(df['close'], window=200).ema_indicator()
    df['rsi'] = RSIIndicator(df['close'], window=14).rsi()
    df['atr'] = AverageTrueRange(df['high'], df['low'], df['close'], window=14).average_true_range()
    return df

def generate_signal(df):
    last = df.iloc[-1]

    features = [[
        last['ema50'],
        last['ema200'],
        last['rsi'],
        last['atr']
    ]]

    prediction = model.predict(features)

    if prediction[0] == 1:
        return "buy"
    elif prediction[0] == -1:
        return "sell"
    else:
        return None

def place_trade(signal, atr):
    lot = 0.01
    price = mt5.symbol_info_tick(symbol).ask if signal == "buy" else mt5.symbol_info_tick(symbol).bid
    sl = price - atr if signal == "buy" else price + atr
    tp = price + (2 * atr) if signal == "buy" else price - (2 * atr)

    request = {
        "action": mt5.TRADE_ACTION_DEAL,
        "symbol": symbol,
        "volume": lot,
        "type": mt5.ORDER_TYPE_BUY if signal == "buy" else mt5.ORDER_TYPE_SELL,
        "price": price,
        "sl": sl,
        "tp": tp,
        "deviation": 20,
        "magic": 123456,
        "comment": "AI Forex Bot",
        "type_time": mt5.ORDER_TIME_GTC,
        "type_filling": mt5.ORDER_FILLING_IOC,
    }

    mt5.order_send(request)

while True:
    df = get_data()
    df = calculate_indicators(df)
    signal = generate_signal(df)

    if signal:
        atr = df.iloc[-1]['atr']
        place_trade(signal, atr)

    time.sleep(60)
