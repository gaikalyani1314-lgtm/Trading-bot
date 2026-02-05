import streamlit as st
import pandas as pd
import plotly.graph_objects as go

from bot.client import BinanceClient
from bot.orders import OrderManager

# ---------------- CONFIG ----------------
st.set_page_config(page_title="Crypto Trading Bot", layout="wide")

client = BinanceClient("", "")
manager = OrderManager(client)

# ---------------- SESSION ----------------
if "logged_in" not in st.session_state:
    st.session_state.logged_in = False

if "history" not in st.session_state:
    st.session_state.history = []

# ---------------- LOGIN ----------------
def login():
    st.title("🔐 Login")
    user = st.text_input("Username")
    pwd = st.text_input("Password", type="password")

    if st.button("Login"):
        if user == "admin" and pwd == "12345":
            st.session_state.logged_in = True
            st.success("Login successful")
            st.rerun()
        else:
            st.error("Invalid credentials")

if not st.session_state.logged_in:
    login()
    st.stop()

# ---------------- DASHBOARD ----------------
st.title("🚀 Crypto Trading Bot UI (Binance Testnet)")
st.caption("With Charts, Balance, P&L, History & Reports")

menu = st.sidebar.selectbox("Choose Action", [
    "Market Order",
    "Limit Order",
    "Check Price",
    "Check Balance",
    "Order History"
])

# ---------------- BALANCE CARDS ----------------
st.subheader("💰 Account Snapshot")
bal = client.get_balance()

col1, col2, col3 = st.columns(3)
col1.metric("USDT", bal.get("USDT", 0))
col2.metric("BTC", bal.get("BTC", 0))
col3.metric("BNB", bal.get("BNB", 0))

# ---------------- LIVE CHART ----------------
st.subheader("📈 Live Price Chart")
chart_symbol = st.text_input("Chart Symbol", "BTCUSDT")

prices = client.get_klines(chart_symbol)
df = pd.DataFrame(prices, columns=["time","open","high","low","close","volume"])
df["close"] = df["close"].astype(float)

fig = go.Figure()
fig.add_trace(go.Scatter(y=df["close"], mode="lines", name="Price"))
st.plotly_chart(fig, use_container_width=True)

# ---------------- PROFIT LOSS ----------------
st.subheader("📊 Profit / Loss")

if st.session_state.history:
    total_pnl = sum([h.get("pnl", 0) for h in st.session_state.history])
    st.metric("Total P&L (USDT)", round(total_pnl, 2))
else:
    st.info("No trades yet")

# ---------------- ACTIONS ----------------
if menu == "Market Order":
    st.subheader("🛒 Market Order")

    symbol = st.text_input("Symbol", "BTCUSDT")
    side = st.selectbox("Side", ["BUY", "SELL"])
    qty = st.number_input("Quantity", min_value=0.0, step=0.01)

    if st.button("Place Market Order"):
        res = manager.market_order(symbol, side, qty)

        current_price = float(client.get_price(symbol))
        price = current_price
        pnl = 0

        trade = {
            "symbol": symbol,
            "side": side,
            "qty": qty,
            "price": price,
            "current_price": current_price,
            "pnl": pnl
        }

        st.session_state.history.append(trade)
        st.success("Order Placed Successfully")

elif menu == "Limit Order":
    st.subheader("📌 Limit Order")

    symbol = st.text_input("Symbol", "BTCUSDT")
    side = st.selectbox("Side", ["BUY", "SELL"])
    price = st.number_input("Price", min_value=0.0, step=1.0)
    qty = st.number_input("Quantity", min_value=0.0, step=0.01)

    if st.button("Place Limit Order"):
        res = manager.limit_order(symbol, side, qty, price)

        current_price = float(client.get_price(symbol))
        pnl = (current_price - price) * qty if side == "BUY" else (price - current_price) * qty

        trade = {
            "symbol": symbol,
            "side": side,
            "qty": qty,
            "price": price,
            "current_price": current_price,
            "pnl": pnl
        }

        st.session_state.history.append(trade)
        st.success("Limit Order Placed")

elif menu == "Check Price":
    st.subheader("🔍 Check Price")

    symbol = st.text_input("Symbol", "BTCUSDT")

    if st.button("Get Price"):
        price = client.get_price(symbol)
        st.info(f"Current Price: {price}")

elif menu == "Check Balance":
    st.subheader("💼 Balance Details")
    st.table(pd.DataFrame(bal.items(), columns=["Asset", "Amount"]))

elif menu == "Order History":
    st.subheader("📜 Trade History")

    if st.session_state.history:
        df = pd.DataFrame(st.session_state.history)
        st.table(df)

        st.download_button(
            "⬇ Download CSV Report",
            df.to_csv(index=False),
            file_name="trade_report.csv",
            mime="text/csv"
        )
    else:
        st.info("No orders yet")