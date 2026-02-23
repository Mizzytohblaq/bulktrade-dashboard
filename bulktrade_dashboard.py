import streamlit as st
import requests

st.set_page_config(page_title="Bulktrade Dashboard", page_icon="📊", layout="wide")

st.markdown("""
<style>
    #MainMenu {visibility: hidden;}
    footer {visibility: hidden;}
    header {visibility: hidden;}
    .stDeployButton {display: none;}
    [data-testid="stToolbar"] {visibility: hidden;}
</style>
""", unsafe_allow_html=True)

st.title("📊 Bulktrade Testnet Dashboard")

st.markdown("""
<div style='text-align: right;'>
    <a href='https://x.com/mizzytohblaq' target='_blank'
    style='background-color:#1DA1F2; color:white; padding:8px 16px;
    border-radius:20px; text-decoration:none; font-weight:bold;'>
    🐦 Get Help on X
    </a>
</div>
""", unsafe_allow_html=True)

st.markdown("Enter your bulk address to view your trading stats")

wallet = st.text_input("🔍 Paste Wallet Address", placeholder="e.g. AG5EgSvBaELeu381EYGBmewCx32UqDuHs4jNV7NCfNJV")

if wallet:
    with st.spinner("Fetching account data..."):
        try:
            res = requests.post(
                "https://exchange-api2.bulk.trade/api/v1/account",
                json={"type": "fullAccount", "user": wallet}
            )
            data = res.json()
            account = data[0]["fullAccount"]
            margin = account["margin"]
            positions = account["positions"]

            # Top metrics
            col1, col2, col3, col4 = st.columns(4)
            col1.metric("💰 Total Balance", f"${float(margin['totalBalance']):,.2f}")
            col2.metric("🏦 Available Balance", f"${float(margin['availableBalance']):,.2f}")
            col3.metric("📉 Unrealized PnL", f"${float(margin['unrealizedPnl']):,.2f}")
            col4.metric("📈 Realized PnL", f"${float(margin['realizedPnl']):,.2f}")

            col5, col6, col7 = st.columns(3)
            col5.metric("🔒 Margin Used", f"${float(margin['marginUsed']):,.2f}")
            col6.metric("💸 Fees Paid", f"${float(margin['fees']):,.2f}")
            col7.metric("💹 Funding", f"${float(margin['funding']):,.2f}")

            # Positions
            st.subheader("📋 Open Positions")
            if positions:
                import pandas as pd
                rows = []
                for p in positions:
                    rows.append({
                        "Market": p["symbol"],
                        "Size": f"{float(p['size']):,}",
                        "Entry Price": f"${float(p['price']):,.2f}",
                        "Fair Price": f"${float(p['fairPrice']):,.2f}",
                        "Liq. Price": f"${float(p['liquidationPrice']):,.2f}",
                        "Notional": f"${float(p['notional']):,.2f}",
                        "Unrealized PnL": f"${float(p['unrealizedPnl']):,.2f}",
                        "Leverage": f"{float(p['leverage'])}x",
                    })
                df = pd.DataFrame(rows)
                st.dataframe(df, use_container_width=True)
            else:
                st.info("No open positions for this wallet.")

            # Leverage settings
            st.subheader("⚙️ Leverage Settings")
            lev = account.get("leverageSettings", [])
            if lev:
                import pandas as pd
                lev_df = pd.DataFrame([{"Market": l["symbol"], "Leverage": f"{l['leverage']}x"} for l in lev])
                st.dataframe(lev_df, use_container_width=True)

        except Exception as e:
            st.error(f"Could not fetch data. Make sure the wallet address is correct.\n\nError: {e}")