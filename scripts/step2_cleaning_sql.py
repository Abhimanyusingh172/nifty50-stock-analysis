# ================================================
# STEP 2 — Data Cleaning + SQL Storage
# ================================================

import pandas as pd
import sqlite3
import os

# ---- Load combined CSV ----
print("Loading combined data...")
df = pd.read_csv("data/nifty50_combined.csv")
print(f"Raw rows: {len(df):,}")

# ---- Basic cleaning ----
df["Date"] = pd.to_datetime(df["Date"])
df.dropna(subset=["Close", "Open", "High", "Low", "Volume"], inplace=True)
df.drop_duplicates(subset=["Date", "Ticker"], inplace=True)
df = df.sort_values(["Stock", "Date"]).reset_index(drop=True)

for col in ["Open", "High", "Low", "Close"]:
    df[col] = df[col].round(2)
df["Volume"] = df["Volume"].astype(int)

print(f"Clean rows: {len(df):,}")
print(f"Stocks: {df['Stock'].nunique()}")
print(f"Date range: {df['Date'].min().date()} to {df['Date'].max().date()}")

# ---- Save clean CSV ----
df.to_csv("data/nifty50_clean.csv", index=False)
print("Saved: data/nifty50_clean.csv")

# ---- SQLite database mein store karo ----
conn = sqlite3.connect("data/nifty50.db")
df.to_sql("stock_prices", conn, if_exists="replace", index=False)
print("Saved to SQLite: data/nifty50.db")

# ================================================
# SQL QUERIES — Key Insights
# ================================================

print("\n" + "="*50)
print("SQL ANALYSIS RESULTS")
print("="*50)

# 1. Best performing stock (2023-2025)
q1 = """
SELECT Stock,
       ROUND(MIN(Close), 2) AS start_price,
       ROUND(MAX(Close), 2) AS peak_price,
       ROUND(((MAX(Close) - MIN(Close)) / MIN(Close)) * 100, 2) AS pct_return
FROM stock_prices
GROUP BY Stock
ORDER BY pct_return DESC
LIMIT 10
"""
print("\nTop 10 Best Performing Stocks (by max return):")
print(pd.read_sql(q1, conn).to_string(index=False))

# 2. Highest average volume (most traded)
q2 = """
SELECT Stock,
       ROUND(AVG(Volume), 0) AS avg_daily_volume,
       ROUND(AVG(Close), 2)  AS avg_close_price
FROM stock_prices
GROUP BY Stock
ORDER BY avg_daily_volume DESC
LIMIT 10
"""
print("\nTop 10 Most Traded Stocks (avg daily volume):")
print(pd.read_sql(q2, conn).to_string(index=False))

# 3. Monthly average close — all stocks
q3 = """
SELECT Stock,
       strftime('%Y-%m', Date) AS month,
       ROUND(AVG(Close), 2)    AS avg_close
FROM stock_prices
GROUP BY Stock, month
ORDER BY Stock, month
"""
monthly = pd.read_sql(q3, conn)
monthly.to_csv("data/monthly_avg_close.csv", index=False)
print(f"\nMonthly avg close saved: data/monthly_avg_close.csv ({len(monthly)} rows)")

# 4. 52-week high/low per stock
q4 = """
SELECT Stock,
       ROUND(MAX(High), 2) AS high_52w,
       ROUND(MIN(Low),  2) AS low_52w,
       ROUND(MAX(High) - MIN(Low), 2) AS range_52w
FROM stock_prices
WHERE Date >= date('now', '-365 days')
GROUP BY Stock
ORDER BY range_52w DESC
"""
hw = pd.read_sql(q4, conn)
hw.to_csv("data/52week_high_low.csv", index=False)
print(f"\n52-Week High/Low saved: data/52week_high_low.csv")
print(hw.head(5).to_string(index=False))

conn.close()
print("\nStep 2 complete!")
