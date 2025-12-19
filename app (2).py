import streamlit as st
import pandas as pd
import numpy as np
import plotly.graph_objects as go
import plotly.express as px
from datetime import datetime, timedelta
import yfinance as yf
import time

# Configure Streamlit page
st.set_page_config(
    page_title="Stock Market Price Analyzer",
    page_icon="📈",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Custom CSS for better styling
st.markdown("""
<style>
    .main-header {
        font-size: 2.5rem;
        font-weight: bold;
        color: #1f77b4;
        text-align: center;
        margin-bottom: 2rem;
    }
    .metric-card {
        background-color: #f0f2f6;
        padding: 1rem;
        border-radius: 10px;
        margin: 0.5rem 0;
    }
    .trend-up {
        color: #00cc00;
        font-weight: bold;
    }
    .trend-down {
        color: #ff4444;
        font-weight: bold;
    }
</style>
""", unsafe_allow_html=True)

# Initialize session state variables
if 'stocks' not in st.session_state:
    st.session_state.stocks = {
        'AAPL': {'price': 0, 'change': 0, 'history': []},
        'GOOGL': {'price': 0, 'change': 0, 'history': []},
        'MSFT': {'price': 0, 'change': 0, 'history': []}
    }

if 'refresh_interval' not in st.session_state:
    st.session_state.refresh_interval = 5

if 'auto_refresh' not in st.session_state:
    st.session_state.auto_refresh = False

def fetch_stock_data(symbol):
    """Fetch real-time stock data using yfinance"""
    try:
        stock = yf.Ticker(symbol)
        data = stock.history(period="1d", interval="1m")
        if not data.empty:
            current_price = data['Close'].iloc[-1]
            previous_close = stock.info.get('previousClose', current_price)
            change = current_price - previous_close
            change_percent = (change / previous_close) * 100 if previous_close > 0 else 0
            return current_price, change, change_percent, data
    except Exception as e:
        st.error(f"Error fetching data for {symbol}: {e}")
    return None, None, None, None

def calculate_technical_indicators(df):
    """Calculate technical indicators using pandas"""
    if len(df) < 20:
        return df
    
    # Moving Averages
    df['SMA_20'] = df['Close'].rolling(window=20).mean()
    df['SMA_50'] = df['Close'].rolling(window=50).mean() if len(df) >= 50 else np.nan
    
    # Bollinger Bands
    df['BB_Upper'] = df['SMA_20'] + (df['Close'].rolling(window=20).std() * 2)
    df['BB_Lower'] = df['SMA_20'] - (df['Close'].rolling(window=20).std() * 2)
    
    # RSI
    delta = df['Close'].diff()
    gain = (delta.where(delta > 0, 0)).rolling(window=14).mean()
    loss = (-delta.where(delta < 0, 0)).rolling(window=14).mean()
    rs = gain / loss
    df['RSI'] = 100 - (100 / (1 + rs))
    
    return df

def create_price_chart(df, symbol):
    """Create interactive price chart using Plotly"""
    fig = go.Figure()
    
    # Candlestick chart
    fig.add_trace(go.Candlestick(
        x=df.index,
        open=df['Open'],
        high=df['High'],
        low=df['Low'],
        close=df['Close'],
        name=symbol,
        increasing_line_color='#00cc00',
        decreasing_line_color='#ff4444'
    ))
    
    # Moving Averages
    if 'SMA_20' in df.columns:
        fig.add_trace(go.Scatter(
            x=df.index, y=df['SMA_20'],
            mode='lines', name='SMA 20', line=dict(color='blue', width=1)
        ))
    
    if 'SMA_50' in df.columns and not df['SMA_50'].isna().all():
        fig.add_trace(go.Scatter(
            x=df.index, y=df['SMA_50'],
            mode='lines', name='SMA 50', line=dict(color='orange', width=1)
        ))
    
    # Bollinger Bands
    if 'BB_Upper' in df.columns:
        fig.add_trace(go.Scatter(
            x=df.index, y=df['BB_Upper'],
            mode='lines', name='BB Upper', line=dict(color='gray', width=0.5), fill=None
        ))
        fig.add_trace(go.Scatter(
            x=df.index, y=df['BB_Lower'],
            mode='lines', name='BB Lower', line=dict(color='gray', width=0.5), 
            fill='tonexty', fillcolor='rgba(128,128,128,0.1)'
        ))
    
    fig.update_layout(
        title=f'{symbol} Price Chart',
        xaxis_title='Time',
        yaxis_title='Price ($)',
        template='plotly_white',
        height=400,
        showlegend=True
    )
    
    return fig

def create_rsi_chart(df, symbol):
    """Create RSI chart"""
    if 'RSI' not in df.columns:
        return None
    
    fig = go.Figure()
    fig.add_trace(go.Scatter(
        x=df.index, y=df['RSI'],
        mode='lines', name='RSI', line=dict(color='purple')
    ))
    
    # Add overbought/oversold lines
    fig.add_hline(y=70, line_dash="dash", line_color="red", annotation_text="Overbought")
    fig.add_hline(y=30, line_dash="dash", line_color="green", annotation_text="Oversold")
    
    fig.update_layout(
        title=f'{symbol} RSI (14)',
        xaxis_title='Time',
        yaxis_title='RSI',
        template='plotly_white',
        height=250,
        yaxis=dict(range=[0, 100])
    )
    
    return fig

def main():
    # Header
    st.markdown('<div class="main-header">📈 Real-Time Stock Market Analyzer</div>', unsafe_allow_html=True)
    
    # Sidebar
    st.sidebar.header("⚙️ Settings")
    
    # Stock selection
    default_symbols = list(st.session_state.stocks.keys())
    selected_symbols = st.sidebar.multiselect(
        "Select Stocks",
        options=['AAPL', 'GOOGL', 'MSFT', 'AMZN', 'TSLA', 'META', 'NVDA', 'NFLX'],
        default=default_symbols
    )
    
    # Update stocks in session state
    if selected_symbols:
        st.session_state.stocks = {symbol: st.session_state.stocks.get(symbol, {'price': 0, 'change': 0, 'history': []}) 
                                  for symbol in selected_symbols}
    
    # Refresh settings
    st.session_state.refresh_interval = st.sidebar.slider(
        "Refresh Interval (seconds)",
        min_value=1, max_value=60, value=st.session_state.refresh_interval
    )
    
    st.session_state.auto_refresh = st.sidebar.checkbox("Auto Refresh", value=st.session_state.auto_refresh)
    
    # Manual refresh button
    if st.sidebar.button("🔄 Refresh Now"):
        refresh_data()
    
    # Main content area
    if not st.session_state.stocks:
        st.warning("Please select at least one stock to monitor.")
        return
    
    # Fetch current data
    stock_dataframes = {}
    current_prices = {}
    
    with st.spinner("Fetching latest data..."):
        for symbol in st.session_state.stocks.keys():
            price, change, change_percent, df = fetch_stock_data(symbol)
            if df is not None and not df.empty:
                stock_dataframes[symbol] = calculate_technical_indicators(df)
                current_prices[symbol] = {
                    'price': price,
                    'change': change,
                    'change_percent': change_percent,
                    'volume': df['Volume'].iloc[-1] if 'Volume' in df.columns else 0
                }
    
    if not current_prices:
        st.error("Unable to fetch stock data. Please check your internet connection and try again.")
        return
    
    # Price overview cards
    st.subheader("📊 Real-Time Prices")
    cols = st.columns(len(current_prices))
    
    for i, (symbol, data) in enumerate(current_prices.items()):
        with cols[i]:
            trend_class = "trend-up" if data['change'] >= 0 else "trend-down"
            trend_icon = "📈" if data['change'] >= 0 else "📉"
            
            st.markdown(f"""
            <div class="metric-card">
                <h3>{symbol}</h3>
                <h2>${data['price']:.2f}</h2>
                <p class="{trend_class}">{trend_icon} {data['change']:+.2f} ({data['change_percent']:+.2f}%)</p>
                <small>Vol: {data['volume']:,}</small>
            </div>
            """, unsafe_allow_html=True)
    
    # Charts section
    st.subheader("📈 Technical Analysis")
    
    if len(current_prices) == 1:
        # Single stock detailed view
        symbol = list(current_prices.keys())[0]
        if symbol in stock_dataframes:
            df = stock_dataframes[symbol]
            
            # Price chart
            price_chart = create_price_chart(df, symbol)
            st.plotly_chart(price_chart, use_container_width=True)
            
            # RSI chart
            rsi_chart = create_rsi_chart(df, symbol)
            if rsi_chart:
                st.plotly_chart(rsi_chart, use_container_width=True)
            
            # Technical indicators table
            st.subheader("📋 Technical Indicators")
            latest_data = df.iloc[-1]
            
            indicators_data = {
                'Indicator': ['Current Price', 'SMA 20', 'RSI (14)', 'BB Upper', 'BB Lower', 'Volume'],
                'Value': [
                    f"${latest_data['Close']:.2f}",
                    f"${latest_data.get('SMA_20', 0):.2f}" if pd.notna(latest_data.get('SMA_20')) else 'N/A',
                    f"{latest_data.get('RSI', 0):.2f}" if pd.notna(latest_data.get('RSI')) else 'N/A',
                    f"${latest_data.get('BB_Upper', 0):.2f}" if pd.notna(latest_data.get('BB_Upper')) else 'N/A',
                    f"${latest_data.get('BB_Lower', 0):.2f}" if pd.notna(latest_data.get('BB_Lower')) else 'N/A',
                    f"{latest_data.get('Volume', 0):,}"
                ]
            }
            
            indicators_df = pd.DataFrame(indicators_data)
            st.dataframe(indicators_df, use_container_width=True)
    
    else:
        # Multiple stocks comparison
        # Comparison chart
        comparison_fig = go.Figure()
        
        for symbol in current_prices.keys():
            if symbol in stock_dataframes:
                df = stock_dataframes[symbol]
                comparison_fig.add_trace(go.Scatter(
                    x=df.index, y=df['Close'],
                    mode='lines', name=symbol
                ))
        
        comparison_fig.update_layout(
            title='Stock Price Comparison',
            xaxis_title='Time',
            yaxis_title='Price ($)',
            template='plotly_white',
            height=400
        )
        
        st.plotly_chart(comparison_fig, use_container_width=True)
        
        # Summary table
        summary_data = []
        for symbol, data in current_prices.items():
            summary_data.append({
                'Symbol': symbol,
                'Price': f"${data['price']:.2f}",
                'Change': f"{data['change']:+.2f}",
                'Change %': f"{data['change_percent']:+.2f}%",
                'Volume': f"{data['volume']:,}"
            })
        
        summary_df = pd.DataFrame(summary_data)
        st.dataframe(summary_df, use_container_width=True)
    
    # Auto refresh logic
    if st.session_state.auto_refresh:
        time.sleep(st.session_state.refresh_interval)
        st.experimental_rerun()

def refresh_data():
    """Refresh stock data"""
    for symbol in st.session_state.stocks.keys():
        price, change, change_percent, df = fetch_stock_data(symbol)
        if df is not None and not df.empty:
            st.session_state.stocks[symbol] = {
                'price': price,
                'change': change,
                'history': df['Close'].tolist()[-20:]  # Keep last 20 data points
            }
    
    st.experimental_rerun()

if __name__ == "__main__":
    main()