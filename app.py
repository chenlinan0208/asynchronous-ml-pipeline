# app.py
import streamlit as st
import sqlite3
import pandas as pd
import plotly.express as px
import time

# 1. Page Branding & Wide Layout Configuration
st.set_page_config(page_title="AlphaMind Institutional Terminal", layout="wide")

st.title("📊 AlphaMind: Quantitative Sentiment & Decision Engine")
st.text("📡 Containerized streaming pipeline connectivity active.")
st.markdown("---")

# 2. Secure Database Reader Function
def load_market_data():
    """Extracts processed live transaction payloads straight from SQLite file disk."""
    conn = sqlite3.connect("news.db")
    query = """
        SELECT ticker, headline, sentiment_score, timestamp 
        FROM news_articles 
        WHERE sentiment_score IS NOT NULL
        ORDER BY timestamp DESC
    """
    df = pd.read_sql(query, conn)
    conn.close()
    return df

try:
    df = load_market_data()
except Exception:
    st.warning("⚠️ Scanning network for database streaming transaction feeds... Please ensure your backend container is running.")
    st.stop()

# 3. Sidebar Navigation Filter
st.sidebar.header("🔍 Asset Scanner Selection")
available_tickers = sorted(df['ticker'].unique()) if not df.empty else ["AAPL", "NVDA", "TSLA", "SPY"]
selected_ticker = st.sidebar.selectbox("Select Target Ticker:", available_tickers)

# Focus strictly on our selected asset data timeline sorted chronologically
ticker_df = df[df['ticker'] == selected_ticker].sort_values(by="timestamp", ascending=True)

if not ticker_df.empty:
    # ----------------------------------------------------
    # CORE QUANT DATA CALCULATIONS (The Decision Brains)
    # ----------------------------------------------------
    scores_series = ticker_df['sentiment_score']
    
    # Feature 1: Fast Momentum vs Slow Baseline Averages
    fast_ma = scores_series.rolling(window=2, min_periods=1).mean().iloc[-1]
    slow_ma = scores_series.rolling(window=5, min_periods=1).mean().iloc[-1]
    
    latest_score = scores_series.iloc[-1]
    latest_headline = ticker_df['headline'].iloc[-1]
    
    # Feature 2: Trading Signal Decision Logic Engine (The Strategy Matrix)
    if fast_ma > slow_ma and latest_score > 0.1:
        trade_signal = "🚀 STRONG BUY"
        signal_color = "green"
        strategy_text = "Bullish momentum crossover detected. Semantic support lines are widening. Accumulate asset positions."
    elif fast_ma < slow_ma and latest_score < -0.1:
        trade_signal = "⚠️ STRONG SELL"
        signal_color = "red"
        strategy_text = "Bearish sentiment breakdown confirmed. High-velocity downside panic pressure. De-risk assets immediately."
    else:
        trade_signal = "🔄 HOLD / NEUTRAL"
        signal_color = "orange"
        strategy_text = "Sentiment convergence trading within normal historical deviations. Market baseline stable. Maintain current exposure."

    # ----------------------------------------------------
    # UI FRONT END LAYOUT DISPLAY
    # ----------------------------------------------------
    
    # Feature 3: Extreme Volatility Flash Warning System
    if abs(latest_score) >= 0.75:
        if latest_score > 0:
            st.success(f"🔥 **MAJOR UPWARD CATALYST**: '{latest_headline}' scored an extreme hyper-positive sentiment rating of {latest_score:.2f}!")
        else:
            st.error(f"🚨 **SYSTEM PROTECTION LIQUIDATION WARNING**: '{latest_headline}' scored a highly dangerous market panic rating of {latest_score:.2f}!")

    # Top Metric Displays Rows
    st.markdown("### 📊 Real-Time Analytics")
    col1, col2, col3, col4 = st.columns(4)
    with col1:
        st.markdown(f"**Current Signal:** <h2 style='color:{signal_color}; margin-top:0;'>{trade_signal}</h2>", unsafe_allow_html=True)
    with col2:
        st.metric(label="Latest Headline Score", value=f"{latest_score:.2f}")
    with col3:
        st.metric(label="Fast Momentum Line (MA 2)", value=f"{fast_ma:.2f}")
    with col4:
        st.metric(label="Slow Baseline Line (MA 5)", value=f"{slow_ma:.2f}")

    # Display Strategic Advice Card
    st.info(f"💡 **STRATEGIC INVESTMENT EXECUTION ADVICE**: {strategy_text}")
    st.markdown("---")

    # Layout for charts and raw transaction ledger lists side-by-side
    chart_col, data_col = st.columns(2)
    
    with chart_col:
        st.markdown("### 📈 Technical Sentiment Trajectory & Momentum Crossings")
        
        # Build out a plotting tracking matrix comparing raw score trends with structural baselines
        chart_data = ticker_df.copy()
        chart_data['Fast Momentum Line'] = chart_data['sentiment_score'].rolling(window=2, min_periods=1).mean()
        chart_data['Slow Baseline Line'] = chart_data['sentiment_score'].rolling(window=5, min_periods=1).mean()
        
        fig = px.line(
            chart_data, 
            x="timestamp", 
            y=["sentiment_score", "Fast Momentum Line", "Slow Baseline Line"],
            labels={"value": "Sentiment Score Spectrum (-1 to +1)", "timestamp": "Execution Timeline"},
            markers=True
        )
        fig.update_layout(hovermode="x unified", legend_title_text="Data Layers")
        st.plotly_chart(fig, use_container_width=True)
        
    with data_col:
        st.markdown("### 📰 Ingested Headline Ledger")
        st.dataframe(ticker_df.sort_values(by="timestamp", ascending=False)[['headline', 'sentiment_score']], height=400, use_container_width=True)

else:
    st.info(f"Scanning data pipelines... No data points located for asset ticker '{selected_ticker}' yet. Keep your internal pipeline loop running to stream data items!")

# ----------------------------------------------------
# 💡 FIXED: Universal Auto-Refresh Trigger Loop Added at the ABSOLUTE BOTTOM
# ----------------------------------------------------
time.sleep(3.0)
st.rerun()
