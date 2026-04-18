# ================================================
# STEP 3 — Technical Indicators
# SMA, EMA, RSI, MACD, Bollinger Bands
# ================================================

import pandas as pd
import numpy as np

print("Loading clean data...")
df = pd.read_csv("data/nifty50_clean.csv", parse_dates=["Date"])
df = df.sort_values(["Stock", "Date"]).reset_index(drop=True)

# ---- Helper functions ----

def calc_sma(series, window):
    return series.rolling(window=window).mean().round(2)

def calc_ema(series, window):
    return series.ewm(span=window, adjust=False).mean().round(2)

def calc_rsi(series, period=14):
    delta = series.diff()
    gain  = delta.clip(lower=0)
    loss  = -delta.clip(upper=0)
    avg_gain = gain.rolling(window=period).mean()
    avg_loss = loss.rolling(window=period).mean()
    rs  = avg_gain / avg_loss
    rsi = 100 - (100 / (1 + rs))
    return rsi.round(2)

def calc_macd(series, fast=12, slow=26, signal=9):
    ema_fast   = series.ewm(span=fast,   adjust=False).mean()
    ema_slow   = series.ewm(span=slow,   adjust=False).mean()
    macd_line  = (ema_fast - ema_slow).round(2)
    signal_line= macd_line.ewm(span=signal, adjust=False).mean().round(2)
    histogram  = (macd_line - signal_line).round(2)
    return macd_line, signal_line, histogram

def calc_bollinger(series, window=20, num_std=2):
    sma    = series.rolling(window=window).mean()
    std    = series.rolling(window=window).std()
    upper  = (sma + num_std * std).round(2)
    lower  = (sma - num_std * std).round(2)
    return upper, sma.round(2), lower

# ---- Calculate indicators per stock ----

results = []
stocks  = df["Stock"].unique()
print(f"Calculating indicators for {len(stocks)} stocks...\n")

for stock in stocks:
    s = df[df["Stock"] == stock].copy()
    close = s["Close"]

    # Moving Averages
    s["SMA_20"]  = calc_sma(close, 20)
    s["SMA_50"]  = calc_sma(close, 50)
    s["SMA_200"] = calc_sma(close, 200)
    s["EMA_20"]  = calc_ema(close, 20)
    s["EMA_50"]  = calc_ema(close, 50)

    # RSI
    s["RSI_14"]  = calc_rsi(close, 14)

    # RSI Signal
    s["RSI_Signal"] = s["RSI_14"].apply(
        lambda x: "Overbought" if x > 70 else ("Oversold" if x < 30 else "Neutral")
        if pd.notna(x) else None
    )

    # MACD
    s["MACD"], s["MACD_Signal"], s["MACD_Hist"] = calc_macd(close)

    # Bollinger Bands
    s["BB_Upper"], s["BB_Mid"], s["BB_Lower"] = calc_bollinger(close)

    # Daily Return %
    s["Daily_Return_Pct"] = close.pct_change().mul(100).round(2)

    # Cumulative Return %
    s["Cumulative_Return_Pct"] = (
        (close / close.iloc[0] - 1).mul(100).round(2)
    )

    # Volatility (20-day rolling std)
    s["Volatility_20d"] = close.rolling(20).std().round(2)

    results.append(s)
    print(f"  Done: {stock}")

# ---- Combine and save ----
final = pd.concat(results, ignore_index=True)
final.to_csv("data/nifty50_with_indicators.csv", index=False)

print(f"\nSaved: data/nifty50_with_indicators.csv")
print(f"Total rows: {len(final):,}")
print(f"Columns added: SMA_20, SMA_50, SMA_200, EMA_20, EMA_50,")
print(f"               RSI_14, RSI_Signal, MACD, MACD_Signal,")
print(f"               MACD_Hist, BB_Upper, BB_Mid, BB_Lower,")
print(f"               Daily_Return_Pct, Cumulative_Return_Pct, Volatility_20d")

# ---- Latest RSI snapshot (sabhi stocks ka aaj ka RSI) ----
latest = final.sort_values("Date").groupby("Stock").last().reset_index()
rsi_snap = latest[["Stock", "Close", "RSI_14", "RSI_Signal",
                    "MACD", "Cumulative_Return_Pct"]].round(2)
rsi_snap.to_csv("data/latest_snapshot.csv", index=False)
print(f"\nLatest snapshot saved: data/latest_snapshot.csv")
print(rsi_snap.sort_values("Cumulative_Return_Pct", ascending=False).head(10).to_string(index=False))
print("\nStep 3 complete!")
