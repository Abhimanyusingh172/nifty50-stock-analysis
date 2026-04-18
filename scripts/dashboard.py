import streamlit as st
import pandas as pd
import plotly.graph_objects as go
import plotly.express as px
from plotly.subplots import make_subplots

# ================================================
# PAGE CONFIG
# ================================================
st.set_page_config(
    page_title="Nifty 50 Stock Analysis",
    page_icon="📈",
    layout="wide"
)

st.title("📈 Nifty 50 Stock Analysis Dashboard")
st.markdown("**2023–2025 | Python · Pandas · Plotly · Streamlit**")
st.divider()

# ================================================
# LOAD DATA
# ================================================
@st.cache_data
def load_data():
    df       = pd.read_csv("data/nifty50_with_indicators.csv", parse_dates=["Date"])
    snapshot = pd.read_csv("data/latest_snapshot.csv")
    hw       = pd.read_csv("data/52week_high_low.csv")
    monthly  = pd.read_csv("data/monthly_avg_close.csv")
    return df, snapshot, hw, monthly

df, snapshot, hw, monthly = load_data()

# ================================================
# SIDEBAR FILTERS
# ================================================
st.sidebar.header("Filters")

all_stocks = sorted(df["Stock"].unique().tolist())
selected_stocks = st.sidebar.multiselect(
    "Stocks select karo",
    options=all_stocks,
    default=["Reliance", "TCS", "HDFC Bank", "Infosys", "ICICI Bank"]
)

date_min = df["Date"].min().date()
date_max = df["Date"].max().date()
start_date, end_date = st.sidebar.date_input(
    "Date range",
    value=[date_min, date_max],
    min_value=date_min,
    max_value=date_max
)

if not selected_stocks:
    st.warning("Kam se kam ek stock select karo!")
    st.stop()

# Filter data
mask = (
    df["Stock"].isin(selected_stocks) &
    (df["Date"].dt.date >= start_date) &
    (df["Date"].dt.date <= end_date)
)
filtered = df[mask].copy()

# ================================================
# TOP KPI CARDS
# ================================================
col1, col2, col3, col4 = st.columns(4)

latest = snapshot[snapshot["Stock"].isin(selected_stocks)]

with col1:
    best = snapshot.loc[snapshot["Cumulative_Return_Pct"].idxmax()]
    st.metric("Best Performer", best["Stock"], f"{best['Cumulative_Return_Pct']:.1f}%")

with col2:
    worst = snapshot.loc[snapshot["Cumulative_Return_Pct"].idxmin()]
    st.metric("Worst Performer", worst["Stock"], f"{worst['Cumulative_Return_Pct']:.1f}%")

with col3:
    overbought = snapshot[snapshot["RSI_Signal"] == "Overbought"].shape[0]
    st.metric("Overbought Stocks", overbought, "RSI > 70")

with col4:
    oversold = snapshot[snapshot["RSI_Signal"] == "Oversold"].shape[0]
    st.metric("Oversold Stocks", oversold, "RSI < 30")

st.divider()

# ================================================
# CHART 1 — CANDLESTICK
# ================================================
st.subheader("Candlestick Chart + Technical Indicators")

candle_stock = st.selectbox("Stock select karo", selected_stocks)
s = filtered[filtered["Stock"] == candle_stock]

fig1 = make_subplots(
    rows=3, cols=1,
    shared_xaxes=True,
    row_heights=[0.6, 0.2, 0.2],
    subplot_titles=(
        f"{candle_stock} — Price + Moving Averages + Bollinger Bands",
        "Volume",
        "RSI (14)"
    )
)

fig1.add_trace(go.Candlestick(
    x=s["Date"], open=s["Open"], high=s["High"],
    low=s["Low"], close=s["Close"],
    name="Price",
    increasing_line_color="#26a69a",
    decreasing_line_color="#ef5350"
), row=1, col=1)

for ma, color, width in [
    ("SMA_20", "#f39c12", 1.2),
    ("SMA_50", "#3498db", 1.2),
    ("SMA_200","#9b59b6", 1.5)
]:
    fig1.add_trace(go.Scatter(
        x=s["Date"], y=s[ma], name=ma,
        line=dict(color=color, width=width)
    ), row=1, col=1)

fig1.add_trace(go.Scatter(
    x=s["Date"], y=s["BB_Upper"], name="BB Upper",
    line=dict(color="gray", width=0.8, dash="dot"), opacity=0.5
), row=1, col=1)
fig1.add_trace(go.Scatter(
    x=s["Date"], y=s["BB_Lower"], name="BB Lower",
    line=dict(color="gray", width=0.8, dash="dot"),
    fill="tonexty", fillcolor="rgba(128,128,128,0.05)", opacity=0.5
), row=1, col=1)

colors = ["#26a69a" if r >= 0 else "#ef5350"
          for r in s["Daily_Return_Pct"].fillna(0)]
fig1.add_trace(go.Bar(
    x=s["Date"], y=s["Volume"],
    name="Volume", marker_color=colors, opacity=0.7
), row=2, col=1)

fig1.add_trace(go.Scatter(
    x=s["Date"], y=s["RSI_14"], name="RSI",
    line=dict(color="#e67e22", width=1.5)
), row=3, col=1)
fig1.add_hline(y=70, line_dash="dash", line_color="red",   row=3, col=1)
fig1.add_hline(y=30, line_dash="dash", line_color="green", row=3, col=1)

fig1.update_layout(
    height=650, template="plotly_dark",
    xaxis_rangeslider_visible=False,
    legend=dict(orientation="h", y=1.02)
)
st.plotly_chart(fig1, use_container_width=True)

st.divider()

# ================================================
# CHART 2 — CUMULATIVE RETURN COMPARISON
# ================================================
st.subheader("Cumulative Return % Comparison")

fig2 = px.line(
    filtered, x="Date", y="Cumulative_Return_Pct",
    color="Stock",
    labels={"Cumulative_Return_Pct": "Return %"},
    template="plotly_dark"
)
fig2.add_hline(y=0, line_dash="dash", line_color="white", opacity=0.3)
fig2.update_layout(height=400)
st.plotly_chart(fig2, use_container_width=True)

st.divider()

# ================================================
# CHART 3 + TABLE — TWO COLUMNS
# ================================================
col_left, col_right = st.columns(2)

with col_left:
    st.subheader("Top & Bottom Performers")
    perf = snapshot[["Stock","Cumulative_Return_Pct"]].sort_values("Cumulative_Return_Pct")
    top_bottom = pd.concat([perf.head(10), perf.tail(10)])
    fig3 = px.bar(
        top_bottom, x="Cumulative_Return_Pct", y="Stock",
        orientation="h",
        color="Cumulative_Return_Pct",
        color_continuous_scale=["#ef5350","#ffffff","#26a69a"],
        color_continuous_midpoint=0,
        template="plotly_dark",
        labels={"Cumulative_Return_Pct": "Return %"}
    )
    fig3.update_layout(height=450, showlegend=False)
    st.plotly_chart(fig3, use_container_width=True)

with col_right:
    st.subheader("Latest RSI Snapshot")
    rsi_df = snapshot[["Stock","Close","RSI_14","RSI_Signal","Cumulative_Return_Pct"]].copy()
    rsi_df.columns = ["Stock","Close","RSI","Signal","Return %"]
    rsi_df = rsi_df.sort_values("RSI", ascending=False).reset_index(drop=True)

    def color_signal(val):
        if val == "Overbought":
            return "background-color: #7f0000; color: white"
        elif val == "Oversold":
            return "background-color: #00441b; color: white"
        return ""

    st.dataframe(
rsi_df.style.map(color_signal, subset=["Signal"]),
        height=450, use_container_width=True
    )

st.divider()

# ================================================
# CHART 4 — 52 WEEK HIGH/LOW
# ================================================
col_a, col_b = st.columns(2)

with col_a:
    st.subheader("52 Week High/Low")
    st.dataframe(
        hw.sort_values("range_52w", ascending=False).reset_index(drop=True),
        height=400, use_container_width=True
    )

with col_b:
    st.subheader("Risk vs Return")
    snap2 = snapshot.copy()
    snap2["Avg_Vol"] = df.groupby("Stock")["Volatility_20d"].mean().values
    fig4 = px.scatter(
        snap2, x="Avg_Vol", y="Cumulative_Return_Pct",
        text="Stock", color="Cumulative_Return_Pct",
        color_continuous_scale=["#ef5350","#26a69a"],
        template="plotly_dark",
        labels={
            "Avg_Vol": "Avg Volatility (Risk)",
            "Cumulative_Return_Pct": "Return %"
        }
    )
    fig4.update_traces(textposition="top center", textfont_size=8)
    fig4.update_layout(height=400)
    st.plotly_chart(fig4, use_container_width=True)

st.divider()

# ================================================
# CHART 5 — MONTHLY TREND HEATMAP
# ================================================
st.subheader("Monthly Average Close — Heatmap")

monthly_filtered = monthly[monthly["Stock"].isin(selected_stocks[:10])]
pivot = monthly_filtered.pivot_table(
    index="Stock", columns="month", values="avg_close"
)
fig5 = px.imshow(
    pivot,
    color_continuous_scale="RdYlGn",
    template="plotly_dark",
    labels={"color": "Avg Close"},
    aspect="auto"
)
fig5.update_layout(height=400)
st.plotly_chart(fig5, use_container_width=True)

st.divider()
st.caption("Data source: Yahoo Finance via yfinance | Built with Python, Pandas, Plotly, Streamlit")