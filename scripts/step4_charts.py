# ================================================
# STEP 4 — Charts & Visualizations (Plotly)
# ================================================

import pandas as pd
import plotly.graph_objects as go
import plotly.express as px
from plotly.subplots import make_subplots
import os

os.makedirs("outputs/charts", exist_ok=True)

print("Loading data with indicators...")
df = pd.read_csv("data/nifty50_with_indicators.csv", parse_dates=["Date"])

# ================================================
# CHART 1 — Candlestick + Moving Averages
# (Example: Reliance)
# ================================================

def plot_candlestick(stock_name, df):
    s = df[df["Stock"] == stock_name].copy()

    fig = make_subplots(
        rows=3, cols=1,
        shared_xaxes=True,
        row_heights=[0.6, 0.2, 0.2],
        subplot_titles=(
            f"{stock_name} — Candlestick + Moving Averages",
            "Volume",
            "RSI (14)"
        )
    )

    # Candlestick
    fig.add_trace(go.Candlestick(
        x=s["Date"], open=s["Open"], high=s["High"],
        low=s["Low"],  close=s["Close"],
        name="Price", increasing_line_color="#26a69a",
        decreasing_line_color="#ef5350"
    ), row=1, col=1)

    # Moving Averages
    for ma, color in [("SMA_20","#f39c12"),("SMA_50","#3498db"),("SMA_200","#9b59b6")]:
        fig.add_trace(go.Scatter(
            x=s["Date"], y=s[ma], name=ma,
            line=dict(color=color, width=1.2)
        ), row=1, col=1)

    # Bollinger Bands
    fig.add_trace(go.Scatter(
        x=s["Date"], y=s["BB_Upper"], name="BB Upper",
        line=dict(color="gray", width=0.8, dash="dot"), opacity=0.6
    ), row=1, col=1)
    fig.add_trace(go.Scatter(
        x=s["Date"], y=s["BB_Lower"], name="BB Lower",
        line=dict(color="gray", width=0.8, dash="dot"),
        fill="tonexty", fillcolor="rgba(128,128,128,0.05)", opacity=0.6
    ), row=1, col=1)

    # Volume
    colors = ["#26a69a" if r >= 0 else "#ef5350" for r in s["Daily_Return_Pct"].fillna(0)]
    fig.add_trace(go.Bar(
        x=s["Date"], y=s["Volume"], name="Volume",
        marker_color=colors, opacity=0.7
    ), row=2, col=1)

    # RSI
    fig.add_trace(go.Scatter(
        x=s["Date"], y=s["RSI_14"], name="RSI",
        line=dict(color="#e67e22", width=1.5)
    ), row=3, col=1)
    fig.add_hline(y=70, line_dash="dash", line_color="red",   row=3, col=1)
    fig.add_hline(y=30, line_dash="dash", line_color="green", row=3, col=1)

    fig.update_layout(
        height=750, template="plotly_dark",
        xaxis_rangeslider_visible=False,
        legend=dict(orientation="h", y=1.02)
    )

    path = f"outputs/charts/{stock_name.replace(' ','_')}_candlestick.html"
    fig.write_html(path)
    print(f"  Saved: {path}")
    return fig

# Generate charts for top 5 stocks
TOP_5 = ["Reliance", "TCS", "HDFC Bank", "Infosys", "ICICI Bank"]
print("\nGenerating candlestick charts...")
for stock in TOP_5:
    if stock in df["Stock"].unique():
        plot_candlestick(stock, df)

# ================================================
# CHART 2 — Nifty 50 Heatmap (Cumulative Returns)
# ================================================
print("\nGenerating returns heatmap...")
latest = df.sort_values("Date").groupby("Stock").last().reset_index()

fig2 = px.treemap(
    latest,
    path=["Stock"],
    values="Close",
    color="Cumulative_Return_Pct",
    color_continuous_scale=["#ef5350", "#ffffff", "#26a69a"],
    color_continuous_midpoint=0,
    title="Nifty 50 — Cumulative Return % (2023–2025)",
    hover_data={"Cumulative_Return_Pct": ":.2f", "Close": ":.2f"}
)
fig2.update_layout(height=600, template="plotly_dark")
fig2.write_html("outputs/charts/nifty50_returns_heatmap.html")
print("  Saved: outputs/charts/nifty50_returns_heatmap.html")

# ================================================
# CHART 3 — Top 10 vs Bottom 10 Performers
# ================================================
print("\nGenerating performance bar chart...")
perf = latest[["Stock","Cumulative_Return_Pct"]].sort_values("Cumulative_Return_Pct")
top_bottom = pd.concat([perf.head(10), perf.tail(10)])

fig3 = px.bar(
    top_bottom, x="Cumulative_Return_Pct", y="Stock",
    orientation="h",
    color="Cumulative_Return_Pct",
    color_continuous_scale=["#ef5350","#ffffff","#26a69a"],
    color_continuous_midpoint=0,
    title="Nifty 50 — Top 10 & Bottom 10 Performers (2023–2025)",
    labels={"Cumulative_Return_Pct": "Return %"}
)
fig3.update_layout(height=600, template="plotly_dark", showlegend=False)
fig3.write_html("outputs/charts/top_bottom_performers.html")
print("  Saved: outputs/charts/top_bottom_performers.html")

# ================================================
# CHART 4 — Volatility vs Return scatter
# ================================================
print("\nGenerating volatility vs return scatter...")
latest["Avg_Volatility"] = df.groupby("Stock")["Volatility_20d"].mean().values

fig4 = px.scatter(
    latest, x="Avg_Volatility", y="Cumulative_Return_Pct",
    text="Stock", color="Cumulative_Return_Pct",
    color_continuous_scale=["#ef5350","#26a69a"],
    title="Nifty 50 — Risk vs Return (Volatility vs Cumulative Return)",
    labels={
        "Avg_Volatility":         "Avg 20-day Volatility (Risk)",
        "Cumulative_Return_Pct":  "Cumulative Return %"
    }
)
fig4.update_traces(textposition="top center", textfont_size=9)
fig4.update_layout(height=550, template="plotly_dark")
fig4.write_html("outputs/charts/risk_vs_return.html")
print("  Saved: outputs/charts/risk_vs_return.html")

# ================================================
# CHART 5 — Sector-wise comparison (line chart)
# ================================================
print("\nGenerating multi-stock price trend...")
selected = ["Reliance","TCS","HDFC Bank","Infosys","ICICI Bank",
            "ITC","Sun Pharma","Maruti Suzuki","Wipro","SBI"]
sub = df[df["Stock"].isin(selected)]

fig5 = px.line(
    sub, x="Date", y="Cumulative_Return_Pct",
    color="Stock",
    title="Nifty 50 — Cumulative Return % Over Time (Top 10 Stocks)",
    labels={"Cumulative_Return_Pct": "Cumulative Return %", "Date": "Date"}
)
fig5.update_layout(height=500, template="plotly_dark")
fig5.write_html("outputs/charts/cumulative_return_trend.html")
print("  Saved: outputs/charts/cumulative_return_trend.html")

print("\nStep 4 complete! Saare charts outputs/charts/ mein save hain.")
print("Browser mein open karo: outputs/charts/ folder")
