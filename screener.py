from binance.client import Client
import pandas as pd
import requests
import time

# ===== TELEGRAM =====
TOKEN = "8750231391:AAEUj_GxQoGGtl4AATaxJ2IWXRQmJVrD5XI"
CHAT_ID = "1151026077"

# ===== BINANCE =====
client = Client()

# ===== STARTUP MODE =====
first_run = True

# ===== MEMORY =====
last_signals = {}

# ===== COINS =====
symbols = [
    "ICNTUSDT",
    "APTUSDT",
    "STGUSDT",
    "RSRUSDT",
    "SUIUSDT",
    "LITUSDT",
    "RENDERUSDT",
    "SCRTUSDT",
    "PYTHUSDT",
    "HOLOUSDT",
    "STXUSDT",
    "ARKMUSDT",
    "POPCATUSDT",
    "WALUSDT",
    "ZENUSDT",
    "ATHUSDT",
    "FLUXUSDT",
    "AKTUSDT",
    "NEARUSDT",
    "DASHUSDT",
    "ICPUSDT",
    "FILUSDT",
    "WIFUSDT",
    "EIGENUSDT",
    "MAVIAUSDT",
    "IOUSDT",
    "ZECUSDT",
    "STORJUSDT",
    "ARUSDT",
    "TONUSDT",
    "XRPUSDT",
    "1000PEPEUSDT",
    "HYPEUSDT",
    "BNBUSDT",
    "TAOUSDT",
    "DOGEUSDT",
    "DOGSUSDT",
    "GALAUSDT",
    "STRKUSDT"
]

# ===== TIMEFRAMES =====
timeframes = {
    "1H": Client.KLINE_INTERVAL_1HOUR,
    "4H": Client.KLINE_INTERVAL_4HOUR,
    "1D": Client.KLINE_INTERVAL_1DAY
}

# ===== LOOP =====
while True:

    for symbol in symbols:

        for tf_name, tf in timeframes.items():

            try:

                # ===== GET DATA =====
                klines = client.futures_klines(
                    symbol=symbol,
                    interval=tf,
                    limit=200
                )

                # ===== DATAFRAME =====
                df = pd.DataFrame(klines, columns=[
                    'time', 'open', 'high', 'low', 'close', 'volume',
                    'close_time', 'qav', 'trades',
                    'taker_base_vol', 'taker_quote_vol', 'ignore'
                ])

                # ===== FLOAT =====
                for col in ['open', 'high', 'low', 'close', 'volume']:
                    df[col] = df[col].astype(float)

                # ===== CLOSED CANDLE =====
                current = -2
                previous = -3

                # ===== SETTINGS =====
                rvolLength = 20
                rvolMultiplier = 1.3

                atrLength = 14
                atrThreshold = 1.0

                priceChangeLength = 10
                priceChangeThreshold = 0.8

                emaLength = 50

                # ===== RVOL =====
                avgVol = df['volume'].rolling(rvolLength).mean()

                rvol = df['volume'] / avgVol

                # ===== ATR =====
                prev_close = df['close'].shift(1)

                tr1 = df['high'] - df['low']
                tr2 = abs(df['high'] - prev_close)
                tr3 = abs(df['low'] - prev_close)

                tr = pd.concat([tr1, tr2, tr3], axis=1).max(axis=1)

                atr = tr.rolling(atrLength).mean()

                atrPercent = (atr / df['close']) * 100

                # ===== PRICE CHANGE =====
                priceChange = (
                    (
                        df['close']
                        - df['close'].shift(priceChangeLength)
                    )
                    /
                    df['close'].shift(priceChangeLength)
                ) * 100

                # ===== EMA =====
                ema = df['close'].ewm(
                    span=emaLength,
                    adjust=False
                ).mean()

                # ===== CURRENT CONDITIONS =====
                highVolume_now = (
                    rvol.iloc[current]
                    > rvolMultiplier
                )

                highVolatility_now = (
                    atrPercent.iloc[current]
                    > atrThreshold
                )

                strongMove_now = (
                    abs(priceChange.iloc[current])
                    > priceChangeThreshold
                )

                trendUp_now = (
                    df['close'].iloc[current]
                    > ema.iloc[current]
                )

                trendDown_now = (
                    df['close'].iloc[current]
                    < ema.iloc[current]
                )

                # ===== PREVIOUS CONDITIONS =====
                highVolume_prev = (
                    rvol.iloc[previous]
                    > rvolMultiplier
                )

                highVolatility_prev = (
                    atrPercent.iloc[previous]
                    > atrThreshold
                )

                strongMove_prev = (
                    abs(priceChange.iloc[previous])
                    > priceChangeThreshold
                )

                trendUp_prev = (
                    df['close'].iloc[previous]
                    > ema.iloc[previous]
                )

                trendDown_prev = (
                    df['close'].iloc[previous]
                    < ema.iloc[previous]
                )

                # ===== STRICT =====
                strictLong_now = (
                    highVolume_now
                    and highVolatility_now
                    and strongMove_now
                    and trendUp_now
                )

                strictShort_now = (
                    highVolume_now
                    and highVolatility_now
                    and strongMove_now
                    and trendDown_now
                )

                strictLong_prev = (
                    highVolume_prev
                    and highVolatility_prev
                    and strongMove_prev
                    and trendUp_prev
                )

                strictShort_prev = (
                    highVolume_prev
                    and highVolatility_prev
                    and strongMove_prev
                    and trendDown_prev
                )

                # ===== ACTIVE =====
                activeLong_now = (
                    trendUp_now
                    and strongMove_now
                )

                activeShort_now = (
                    trendDown_now
                    and strongMove_now
                )

                activeLong_prev = (
                    trendUp_prev
                    and strongMove_prev
                )

                activeShort_prev = (
                    trendDown_prev
                    and strongMove_prev
                )

                # ===== EXACT PINE SIGNAL LOGIC =====
                strictLongSignal = (
                    strictLong_now
                    and not strictLong_prev
                )

                strictShortSignal = (
                    strictShort_now
                    and not strictShort_prev
                )

                activeLongSignal = (
                    activeLong_now
                    and not activeLong_prev
                )

                activeShortSignal = (
                    activeShort_now
                    and not activeShort_prev
                )

                # ===== SIGNAL =====
                signal = None

                if strictLongSignal:
                    signal = "🚀 STRICT LONG"

                elif strictShortSignal:
                    signal = "🔻 STRICT SHORT"

                elif activeLongSignal:
                    signal = "⚡ ACTIVE LONG"

                elif activeShortSignal:
                    signal = "⚠ ACTIVE SHORT"

                # ===== UNIQUE KEY =====
                key = f"{symbol}_{tf_name}"

                # ===== FIRST RUN =====
                if first_run:

                    last_signals[key] = signal
                    continue

                # ===== ONLY NEW FUTURE SIGNAL =====
                previous_signal = last_signals.get(key)

                if signal and signal != previous_signal:

                    price = round(
                        df['close'].iloc[current],
                        6
                    )

                    message = f"""
{signal}

{symbol}
{tf_name}

Price: {price}
"""

                    url = (
                        f"https://api.telegram.org/"
                        f"bot{TOKEN}/sendMessage"
                    )

                    data = {
                        "chat_id": CHAT_ID,
                        "text": message
                    }

                    requests.post(url, data=data)

                    print(message)

                # ===== UPDATE MEMORY =====
                last_signals[key] = signal

            except Exception as e:

                print(
                    f"Error on {symbol} "
                    f"{tf_name}: {e}"
                )

    # ===== FIRST LOOP DONE =====
    first_run = False

    # ===== WAIT =====
    time.sleep(20)