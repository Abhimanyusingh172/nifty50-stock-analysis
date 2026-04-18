# ================================================
# STEP 1 — Nifty 50 All Stocks Data Download
# ================================================

import yfinance as yf
import pandas as pd
import os
from datetime import datetime

# Nifty 50 ke saare 50 stocks
NIFTY_50_STOCKS = {
    "Adani Enterprises":    "ADANIENT.NS",
    "Adani Ports":          "ADANIPORTS.NS",
    "Apollo Hospitals":     "APOLLOHOSP.NS",
    "Asian Paints":         "ASIANPAINT.NS",
    "Axis Bank":            "AXISBANK.NS",
    "Bajaj Auto":           "BAJAJ-AUTO.NS",
    "Bajaj Finance":        "BAJFINANCE.NS",
    "Bajaj Finserv":        "BAJAJFINSV.NS",
    "BPCL":                 "BPCL.NS",
    "Bharti Airtel":        "BHARTIARTL.NS",
    "Britannia":            "BRITANNIA.NS",
    "Cipla":                "CIPLA.NS",
    "Coal India":           "COALINDIA.NS",
    "Divi's Lab":           "DIVISLAB.NS",
    "Dr Reddy's":           "DRREDDY.NS",
    "Eicher Motors":        "EICHERMOT.NS",
    "Grasim":               "GRASIM.NS",
    "HCL Tech":             "HCLTECH.NS",
    "HDFC Bank":            "HDFCBANK.NS",
    "HDFC Life":            "HDFCLIFE.NS",
    "Hero MotoCorp":        "HEROMOTOCO.NS",
    "Hindalco":             "HINDALCO.NS",
    "HUL":                  "HINDUNILVR.NS",
    "ICICI Bank":           "ICICIBANK.NS",
    "IndusInd Bank":        "INDUSINDBK.NS",
    "Infosys":              "INFY.NS",
    "ITC":                  "ITC.NS",
    "JSW Steel":            "JSWSTEEL.NS",
    "Kotak Mahindra Bank":  "KOTAKBANK.NS",
    "LT":                   "LT.NS",
    "M&M":                  "M&M.NS",
    "Maruti Suzuki":        "MARUTI.NS",
    "NTPC":                 "NTPC.NS",
    "Nestle India":         "NESTLEIND.NS",
    "ONGC":                 "ONGC.NS",
    "Power Grid":           "POWERGRID.NS",
    "Reliance":             "RELIANCE.NS",
    "SBI":                  "SBIN.NS",
    "SBI Life":             "SBILIFE.NS",
    "Shriram Finance":      "SHRIRAMFIN.NS",
    "Sun Pharma":           "SUNPHARMA.NS",
    "TCS":                  "TCS.NS",
    "Tata Consumer":        "TATACONSUM.NS",
    "Tata Motors":          "TATAMOTORS.NS",
    "Tata Steel":           "TATASTEEL.NS",
    "Tech Mahindra":        "TECHM.NS",
    "Titan":                "TITAN.NS",
    "UltraTech Cement":     "ULTRACEMCO.NS",
    "UPL":                  "UPL.NS",
    "Wipro":                "WIPRO.NS",
}

START_DATE = "2023-01-01"
END_DATE   = "2025-12-31"

os.makedirs("data/individual", exist_ok=True)

all_data   = []
failed     = []

print(f"Nifty 50 — {len(NIFTY_50_STOCKS)} stocks ka data download ho raha hai...")
print(f"Date range: {START_DATE} to {END_DATE}\n")

for i, (name, ticker) in enumerate(NIFTY_50_STOCKS.items(), 1):
    print(f"[{i:02d}/50] {name} ({ticker})...", end=" ")
    try:
        df = yf.download(ticker, start=START_DATE, end=END_DATE, progress=False)
        if df.empty:
            print("FAILED — data nahi mila")
            failed.append((name, ticker))
            continue

        df.columns = [col[0] if isinstance(col, tuple) else col for col in df.columns]
        df["Stock"]  = name
        df["Ticker"] = ticker
        df.reset_index(inplace=True)

        fname = f"data/individual/{ticker.replace('.NS','')}_data.csv"
        df.to_csv(fname, index=False)
        print(f"OK — {len(df)} rows")
        all_data.append(df)

    except Exception as e:
        print(f"ERROR — {e}")
        failed.append((name, ticker))

print(f"\n{'='*50}")
print(f"Successfully downloaded: {len(all_data)}/50 stocks")

if failed:
    print(f"Failed stocks: {[n for n,t in failed]}")

if all_data:
    combined = pd.concat(all_data, ignore_index=True)
    combined.to_csv("data/nifty50_combined.csv", index=False)
    print(f"Combined file saved: data/nifty50_combined.csv")
    print(f"Total rows: {len(combined):,}")
    print(f"\nSample data:\n{combined[['Date','Stock','Open','High','Low','Close','Volume']].head(3)}")
