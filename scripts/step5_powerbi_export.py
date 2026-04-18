# ================================================
# STEP 5 — Power BI ke liye Data Export
# ================================================

import pandas as pd
import sqlite3
import os

os.makedirs("outputs/powerbi", exist_ok=True)

print("Loading data...")
df       = pd.read_csv("data/nifty50_with_indicators.csv", parse_dates=["Date"])
conn     = sqlite3.connect("data/nifty50.db")
monthly  = pd.read_csv("data/monthly_avg_close.csv")
hw       = pd.read_csv("data/52week_high_low.csv")
snapshot = pd.read_csv("data/latest_snapshot.csv")

# ---- Table 1: Main fact table ----
fact = df[[
    "Date","Stock","Ticker",
    "Open","High","Low","Close","Volume",
    "SMA_20","SMA_50","SMA_200",
    "EMA_20","EMA_50",
    "RSI_14","RSI_Signal",
    "MACD","MACD_Signal","MACD_Hist",
    "BB_Upper","BB_Mid","BB_Lower",
    "Daily_Return_Pct","Cumulative_Return_Pct","Volatility_20d"
]].copy()
fact["Year"]  = fact["Date"].dt.year
fact["Month"] = fact["Date"].dt.month
fact["Month_Name"] = fact["Date"].dt.strftime("%b")
fact["Quarter"] = "Q" + fact["Date"].dt.quarter.astype(str)

fact.to_csv("outputs/powerbi/fact_stock_prices.csv", index=False)
print(f"Saved: fact_stock_prices.csv ({len(fact):,} rows)")

# ---- Table 2: Stock dimension ----
SECTORS = {
    "Reliance":"Energy","BPCL":"Energy","ONGC":"Energy","Coal India":"Energy",
    "HDFC Bank":"Banking","ICICI Bank":"Banking","Axis Bank":"Banking",
    "SBI":"Banking","Kotak Mahindra Bank":"Banking","IndusInd Bank":"Banking",
    "HDFC Life":"Insurance","SBI Life":"Insurance",
    "Bajaj Finance":"NBFC","Bajaj Finserv":"NBFC","Shriram Finance":"NBFC",
    "TCS":"IT","Infosys":"IT","HCL Tech":"IT","Wipro":"IT","Tech Mahindra":"IT",
    "Sun Pharma":"Pharma","Cipla":"Pharma","Divi's Lab":"Pharma","Dr Reddy's":"Pharma",
    "Maruti Suzuki":"Auto","Tata Motors":"Auto","Hero MotoCorp":"Auto",
    "Bajaj Auto":"Auto","M&M":"Auto","Eicher Motors":"Auto",
    "ITC":"FMCG","HUL":"FMCG","Britannia":"FMCG",
    "Nestle India":"FMCG","Tata Consumer":"FMCG",
    "Asian Paints":"Paints","Grasim":"Cement",
    "UltraTech Cement":"Cement","JSW Steel":"Metals",
    "Tata Steel":"Metals","Hindalco":"Metals",
    "LT":"Infrastructure","Power Grid":"Utilities","NTPC":"Utilities",
    "Adani Ports":"Infrastructure","Adani Enterprises":"Conglomerate",
    "Apollo Hospitals":"Healthcare","Titan":"Consumer",
    "Bharti Airtel":"Telecom","UPL":"Chemicals",
}

dim_stock = pd.DataFrame([
    {"Stock": name, "Ticker": ticker, "Sector": SECTORS.get(name,"Other")}
    for name, ticker in {
        "Adani Enterprises":"ADANIENT.NS","Adani Ports":"ADANIPORTS.NS",
        "Apollo Hospitals":"APOLLOHOSP.NS","Asian Paints":"ASIANPAINT.NS",
        "Axis Bank":"AXISBANK.NS","Bajaj Auto":"BAJAJ-AUTO.NS",
        "Bajaj Finance":"BAJFINANCE.NS","Bajaj Finserv":"BAJAJFINSV.NS",
        "BPCL":"BPCL.NS","Bharti Airtel":"BHARTIARTL.NS",
        "Britannia":"BRITANNIA.NS","Cipla":"CIPLA.NS",
        "Coal India":"COALINDIA.NS","Divi's Lab":"DIVISLAB.NS",
        "Dr Reddy's":"DRREDDY.NS","Eicher Motors":"EICHERMOT.NS",
        "Grasim":"GRASIM.NS","HCL Tech":"HCLTECH.NS",
        "HDFC Bank":"HDFCBANK.NS","HDFC Life":"HDFCLIFE.NS",
        "Hero MotoCorp":"HEROMOTOCO.NS","Hindalco":"HINDALCO.NS",
        "HUL":"HINDUNILVR.NS","ICICI Bank":"ICICIBANK.NS",
        "IndusInd Bank":"INDUSINDBK.NS","Infosys":"INFY.NS",
        "ITC":"ITC.NS","JSW Steel":"JSWSTEEL.NS",
        "Kotak Mahindra Bank":"KOTAKBANK.NS","LT":"LT.NS",
        "M&M":"M&M.NS","Maruti Suzuki":"MARUTI.NS",
        "NTPC":"NTPC.NS","Nestle India":"NESTLEIND.NS",
        "ONGC":"ONGC.NS","Power Grid":"POWERGRID.NS",
        "Reliance":"RELIANCE.NS","SBI":"SBIN.NS",
        "SBI Life":"SBILIFE.NS","Shriram Finance":"SHRIRAMFIN.NS",
        "Sun Pharma":"SUNPHARMA.NS","TCS":"TCS.NS",
        "Tata Consumer":"TATACONSUM.NS","Tata Motors":"TATAMOTORS.NS",
        "Tata Steel":"TATASTEEL.NS","Tech Mahindra":"TECHM.NS",
        "Titan":"TITAN.NS","UltraTech Cement":"ULTRACEMCO.NS",
        "UPL":"UPL.NS","Wipro":"WIPRO.NS",
    }.items()
])
dim_stock.to_csv("outputs/powerbi/dim_stocks.csv", index=False)
print(f"Saved: dim_stocks.csv ({len(dim_stock)} rows)")

# ---- Table 3: Monthly summary ----
monthly.to_csv("outputs/powerbi/monthly_avg_close.csv", index=False)
print(f"Saved: monthly_avg_close.csv")

# ---- Table 4: 52-week high/low ----
hw.to_csv("outputs/powerbi/52week_high_low.csv", index=False)
print(f"Saved: 52week_high_low.csv")

# ---- Table 5: Latest snapshot ----
snapshot.to_csv("outputs/powerbi/latest_snapshot.csv", index=False)
print(f"Saved: latest_snapshot.csv")

conn.close()

print("\n" + "="*50)
print("Power BI mein yeh files import karo:")
print("  1. fact_stock_prices.csv  — main data")
print("  2. dim_stocks.csv         — sector info")
print("  3. monthly_avg_close.csv  — monthly trends")
print("  4. 52week_high_low.csv    — 52W high/low")
print("  5. latest_snapshot.csv    — current RSI/MACD")
print("\nRelationship: fact[Stock] → dim_stocks[Stock]")
print("\nStep 5 complete!")
