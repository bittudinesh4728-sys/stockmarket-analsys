import time
import random
import pandas as pd
import numpy as np
from datetime import datetime, timedelta
import matplotlib.pyplot as plt
import seaborn as sns
from tabulate import tabulate

# Set style for better visualization
plt.style.use('seaborn-v0_8')
sns.set_palette("husl")

class StockMarketAnalyzer:
    def __init__(self):
        # Initialize stock data with pandas DataFrames
        self.stocks = {
            'IROBOT': {'price': 180.50, 'df': pd.DataFrame()},
            'DEXPATH': {'price': 400.30, 'df': pd.DataFrame()},
            'ECOWAX': {'price': 378.90, 'df': pd.DataFrame()}
        }
        self.all_data = pd.DataFrame()
        self.metrics_history = []
        
    def generate_realistic_price_change(self, current_price):
        """Generate more realistic price movements using pandas"""
        # Base volatility depends on price level
        volatility = current_price * 0.02  # 2% base volatility
        
        # Add trend and momentum
        trend_factor = np.random.normal(0, volatility * 0.3)
        momentum = np.random.normal(0, volatility * 0.2)
        
        # Market sentiment factor
        sentiment = np.random.choice([-1, 1]) * np.random.uniform(0, volatility * 0.5)
        
        change = trend_factor + momentum + sentiment
        return change
    
    def update_stock_prices(self):
        """Update all stock prices with realistic movements"""
        timestamp = datetime.now()
        
        for symbol, data in self.stocks.items():
            # Generate price change
            change = self.generate_realistic_price_change(data['price'])
            old_price = data['price']
            new_price = max(0.01, old_price + change)  # Ensure price doesn't go negative
            
            # Calculate metrics
            percent_change = (change / old_price) * 100
            volume = np.random.randint(100000, 5000000)
            
            # Create new data row
            new_row = pd.DataFrame({
                'timestamp': [timestamp],
                'price': [new_price],
                'change': [change],
                'percent_change': [percent_change],
                'volume': [volume],
                'high': [new_price * 1.01],  # Simulated intraday high
                'low': [new_price * 0.99],   # Simulated intraday low
                'open': [old_price],         # Opening price
                'close': [new_price]         # Closing price
            })
            
            # Update stock data
            if data['df'].empty:
                data['df'] = new_row
            else:
                data['df'] = pd.concat([data['df'], new_row], ignore_index=True)
            
            # Keep only last 100 records for performance
            if len(data['df']) > 100:
                data['df'] = data['df'].tail(100).reset_index(drop=True)
            
            # Update current price
            data['price'] = new_price
            
            # Update master dataframe
            stock_row = pd.DataFrame({
                'timestamp': [timestamp],
                'symbol': [symbol],
                'price': [new_price],
                'change': [change],
                'percent_change': [percent_change],
                'volume': [volume]
            })
            
            if self.all_data.empty:
                self.all_data = stock_row
            else:
                self.all_data = pd.concat([self.all_data, stock_row], ignore_index=True)
    
    def calculate_technical_indicators(self, symbol):
        """Calculate technical indicators using pandas"""
        if symbol not in self.stocks or self.stocks[symbol]['df'].empty:
            return {}
        
        df = self.stocks[symbol]['df'].copy()
        indicators = {}
        
        if len(df) >= 20:
            # Simple Moving Averages
            indicators['SMA_20'] = df['price'].rolling(window=20).mean().iloc[-1]
            indicators['SMA_10'] = df['price'].rolling(window=10).mean().iloc[-1]
            
            # Exponential Moving Average
            indicators['EMA_12'] = df['price'].ewm(span=12).mean().iloc[-1]
            indicators['EMA_26'] = df['price'].ewm(span=26).mean().iloc[-1]
            
            # Bollinger Bands
            sma_20 = indicators['SMA_20']
            std_20 = df['price'].rolling(window=20).std().iloc[-1]
            indicators['BB_Upper'] = sma_20 + (std_20 * 2)
            indicators['BB_Lower'] = sma_20 - (std_20 * 2)
            indicators['BB_Width'] = indicators['BB_Upper'] - indicators['BB_Lower']
            
            # RSI (Relative Strength Index)
            if len(df) >= 14:
                delta = df['price'].diff()
                gain = (delta.where(delta > 0, 0)).rolling(window=14).mean()
                loss = (-delta.where(delta < 0, 0)).rolling(window=14).mean()
                rs = gain / loss
                indicators['RSI'] = 100 - (100 / (1 + rs.iloc[-1]))
            
            # Volatility
            indicators['Volatility'] = df['percent_change'].rolling(window=20).std().iloc[-1]
            
            # MACD
            indicators['MACD'] = indicators['EMA_12'] - indicators['EMA_26']
            indicators['MACD_Signal'] = (indicators['MACD'] * 0.75 + indicators['MACD_Signal'] * 0.25) if 'MACD_Signal' in indicators else indicators['MACD'] * 0.8
        
        return indicators
    
    def calculate_market_metrics(self):
        """Calculate overall market metrics using pandas"""
        if self.all_data.empty:
            return {}
        
        latest_data = self.all_data.groupby('symbol').last().reset_index()
        
        metrics = {
            'total_volume': latest_data['volume'].sum(),
            'avg_volume': latest_data['volume'].mean(),
            'avg_price': latest_data['price'].mean(),
            'price_std': latest_data['price'].std(),
            'gainers': len(latest_data[latest_data['percent_change'] > 0]),
            'losers': len(latest_data[latest_data['percent_change'] < 0]),
            'max_gain': latest_data['percent_change'].max(),
            'max_loss': latest_data['percent_change'].min(),
            'total_market_cap': (latest_data['price'] * latest_data['volume'] / 1000).sum()  # Simplified
        }
        
        return metrics
    
    def display_dashboard(self, update_num):
        """Display enhanced dashboard with pandas formatting"""
        print(f"\n📈 Stock Market Dashboard - Update {update_num}")
        print("=" * 80)
        print(f"🕐 Timestamp: {datetime.now().strftime('%H:%M:%S')}")
        print("-" * 80)
        
        # Stock prices table using tabulate
        stock_data = []
        for symbol, data in self.stocks.items():
            change = data['df']['percent_change'].iloc[-1] if not data['df'].empty else 0
            volume = data['df']['volume'].iloc[-1] if not data['df'].empty else 0
            trend = "📈" if change >= 0 else "📉"
            
            stock_data.append([
                symbol,
                f"${data['price']:7.2f}",
                f"{trend} {change:+7.2f}%",
                f"{volume:,}"
            ])
        
        headers = ['Symbol', 'Price', 'Change', 'Volume']
        print(tabulate(stock_data, headers=headers, tablefmt='grid'))
        
        # Market metrics
        print("\n📊 Market Metrics:")
        metrics = self.calculate_market_metrics()
        if metrics:
            metrics_data = [
                ['Total Volume', f"{metrics['total_volume']:,}"],
                ['Avg Price', f"${metrics['avg_price']:.2f}"],
                ['Gainers', metrics['gainers']],
                ['Losers', metrics['losers']],
                ['Max Gain', f"{metrics['max_gain']:+.2f}%"],
                ['Max Loss', f"{metrics['max_loss']:+.2f}%"]
            ]
            print(tabulate(metrics_data, tablefmt='grid'))
        
        # Technical indicators
        print("\n🔧 Technical Indicators:")
        indicators_data = []
        for symbol in self.stocks.keys():
            indicators = self.calculate_technical_indicators(symbol)
            if indicators:
                row = [symbol]
                for key in ['SMA_20', 'RSI', 'Volatility']:
                    value = indicators.get(key, 'N/A')
                    if isinstance(value, (int, float)):
                        if key == 'RSI':
                            row.append(f"{value:.1f}")
                        elif key == 'Volatility':
                            row.append(f"{value:.2f}%")
                        else:
                            row.append(f"${value:.2f}")
                    else:
                        row.append('N/A')
                indicators_data.append(row)
        
        if indicators_data:
            headers = ['Symbol', 'SMA(20)', 'RSI(14)', 'Volatility']
            print(tabulate(indicators_data, headers=headers, tablefmt='grid'))
    
    def generate_summary_report(self):
        """Generate comprehensive summary report using pandas"""
        print("\n" + "=" * 80)
        print("📋 COMPREHENSIVE ANALYSIS REPORT")
        print("=" * 80)
        
        # Performance statistics for each stock
        performance_data = []
        for symbol, data in self.stocks.items():
            if not data['df'].empty:
                df = data['df']
                stats = {
                    'Symbol': symbol,
                    'Current Price': f"${data['price']:.2f}",
                    'Avg Price': f"${df['price'].mean():.2f}",
                    'Min Price': f"${df['price'].min():.2f}",
                    'Max Price': f"${df['price'].max():.2f}",
                    'Total Return': f"{((data['price'] - df['price'].iloc[0]) / df['price'].iloc[0] * 100):+.2f}%",
                    'Volatility': f"{df['percent_change'].std():.2f}%",
                    'Total Volume': f"{df['volume'].sum():,}"
                }
                performance_data.append(stats)
        
        if performance_data:
            print("\n📈 Performance Statistics:")
            headers = ['Symbol', 'Current', 'Average', 'Min', 'Max', 'Return', 'Volatility', 'Total Volume']
            df_performance = pd.DataFrame(performance_data)
            print(tabulate(df_performance, headers=headers, tablefmt='grid', showindex=False))
        
        # Correlation analysis
        if len(self.stocks) > 1:
            print("\n🔗 Price Correlation Matrix:")
            correlation_data = {}
            for symbol, data in self.stocks.items():
                if not data['df'].empty:
                    correlation_data[symbol] = data['df']['price'].values
            
            if correlation_data:
                df_corr = pd.DataFrame(correlation_data)
                correlation_matrix = df_corr.corr()
                print(tabulate(correlation_matrix.round(3), headers='keys', tablefmt='grid'))
        
        # Trading signals
        print("\n🚦 Trading Signals:")
        signals_data = []
        for symbol in self.stocks.keys():
            indicators = self.calculate_technical_indicators(symbol)
            if indicators:
                signals = []
                
                # RSI signals
                if 'RSI' in indicators:
                    if indicators['RSI'] > 70:
                        signals.append("Overbought ⚠️")
                    elif indicators['RSI'] < 30:
                        signals.append("Oversold 📉")
                    else:
                        signals.append("Neutral ➡️")
                
                # Bollinger Bands signals
                if 'BB_Upper' in indicators and 'BB_Lower' in indicators:
                    current_price = self.stocks[symbol]['price']
                    if current_price > indicators['BB_Upper']:
                        signals.append("Above BB 📈")
                    elif current_price < indicators['BB_Lower']:
                        signals.append("Below BB 📉")
                    else:
                        signals.append("Within BB 📊")
                
                signals_data.append([symbol, " | ".join(signals)])
        
        if signals_data:
            print(tabulate(signals_data, headers=['Symbol', 'Signal'], tablefmt='grid'))
    
    def export_data(self, filename='stock_data.csv'):
        """Export data to CSV using pandas"""
        if not self.all_data.empty:
            self.all_data.to_csv(filename, index=False)
            print(f"\n💾 Data exported to {filename}")
            
            # Export individual stock data
            for symbol, data in self.stocks.items():
                if not data['df'].empty:
                    individual_filename = f"{symbol.lower()}_data.csv"
                    data['df'].to_csv(individual_filename, index=False)
                    print(f"📊 {symbol} data exported to {individual_filename}")

def main():
    # Initialize the analyzer
    analyzer = StockMarketAnalyzer()
    
    print("🚀 Enhanced Stock Market Price Analyzer with Pandas")
    print("=" * 80)
    print("📊 Real-time monitoring with advanced analytics")
    print("🔧 Technical indicators and market metrics")
    print("📈 Professional-grade analysis dashboard")
    print("=" * 80)
    
    # Run for 15 updates
    for i in range(15):
        # Update data
        analyzer.update_stock_prices()
        
        # Display dashboard
        analyzer.display_dashboard(i + 1)
        
        # Calculate and store metrics history
        metrics = analyzer.calculate_market_metrics()
        metrics['timestamp'] = datetime.now()
        analyzer.metrics_history.append(metrics)
        
        # Wait between updates
        time.sleep(1.5)
    
    # Generate comprehensive report
    analyzer.generate_summary_report()
    
    # Export data
    analyzer.export_data()
    
    print("\n🎉 Analysis complete! Check exported CSV files for detailed data.")
    print("📈 Thank you for using the Enhanced Stock Market Analyzer!")

if __name__ == "__main__":
    main()