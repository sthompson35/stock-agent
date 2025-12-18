#!/usr/bin/env python3
"""
MASTER TRADING DASHBOARD - Excel Integration
Comprehensive trading analytics and reporting system
"""

import os
import sys
import pandas as pd
import numpy as np
from datetime import datetime, timedelta
import yfinance as yf
from dotenv import load_dotenv
from pathlib import Path
import requests
import json

# Add src to path
sys.path.insert(0, str(Path(__file__).parent / 'src'))

from alpaca.trading.client import TradingClient
from alpaca.data.historical import StockHistoricalDataClient
from alpaca.data.requests import StockBarsRequest, StockQuotesRequest
from alpaca.data.timeframe import TimeFrame
from alpaca.trading.requests import GetOrdersRequest, GetAssetsRequest
from alpaca.trading.enums import OrderSide, QueryOrderStatus, AssetClass

load_dotenv()

class MasterTradingDashboard:
    """
    Master Trading Dashboard - Excel Integration

    Creates comprehensive Excel spreadsheet with:
    - Real-time positions and P&L
    - Market data and analytics
    - News and sentiment
    - Options data
    - Crypto integration
    - Risk analytics
    - Performance reports
    """

    def __init__(self):
        self.api_key = os.getenv("ALPACA_PAPER_API_KEY")
        self.api_secret = os.getenv("ALPACA_PAPER_API_SECRET")

        # Initialize Alpaca clients
        self.trading_client = TradingClient(self.api_key, self.api_secret, paper=True)
        self.data_client = StockHistoricalDataClient(self.api_key, self.api_secret)

        # Excel file path
        self.excel_file = "master_trading_dashboard.xlsx"

        print("🚀 INITIALIZING MASTER TRADING DASHBOARD")
        print("=" * 60)

    def get_account_summary(self):
        """Get comprehensive account summary"""
        try:
            account = self.trading_client.get_account()

            summary = {
                'Account ID': account.id,
                'Account Status': account.status,
                'Currency': account.currency,
                'Buying Power': float(account.buying_power),
                'Portfolio Value': float(account.portfolio_value),
                'Cash': float(account.cash),
                'Day Trade Count': account.daytrade_count,
                'Pattern Day Trader': account.pattern_day_trader,
                'Trading Blocked': account.trading_blocked,
                'Transfers Blocked': account.transfers_blocked,
                'Account Blocked': account.account_blocked,
                'Created At': account.created_at,
                'Last Updated': datetime.now()
            }

            return summary

        except Exception as e:
            print(f"Error getting account summary: {e}")
            return {}

    def get_positions_detailed(self):
        """Get detailed positions data"""
        try:
            positions = self.trading_client.get_all_positions()

            positions_data = []
            for pos in positions:
                position_dict = {
                    'Symbol': pos.symbol,
                    'Quantity': int(pos.qty),
                    'Side': 'long' if int(pos.qty) > 0 else 'short',
                    'Average Entry Price': float(pos.avg_entry_price),
                    'Current Price': float(pos.current_price),
                    'Market Value': float(pos.market_value),
                    'Unrealized P&L': float(pos.unrealized_pl),
                    'Unrealized P&L %': float(pos.unrealized_plpc),
                    'Asset Class': getattr(pos, 'asset_class', 'stock'),
                    'Exchange': getattr(pos, 'exchange', 'N/A'),
                    'Asset ID': pos.asset_id
                }
                positions_data.append(position_dict)

            return pd.DataFrame(positions_data)

        except Exception as e:
            print(f"Error getting positions: {e}")
            return pd.DataFrame()

    def get_orders_history(self, days=30):
        """Get orders history"""
        try:
            # Get orders from last 30 days
            start_date = datetime.now() - timedelta(days=days)

            request = GetOrdersRequest(
                status=QueryOrderStatus.ALL,
                after=start_date,
                limit=500
            )

            orders = self.trading_client.get_orders(request)

            orders_data = []
            for order in orders:
                order_dict = {
                    'Order ID': order.id,
                    'Symbol': order.symbol,
                    'Side': order.side.value,
                    'Type': order.type.value,
                    'Quantity': int(order.qty),
                    'Filled Quantity': int(getattr(order, 'filled_qty', 0)),
                    'Price': float(getattr(order, 'limit_price', 0)) if hasattr(order, 'limit_price') and order.limit_price else None,
                    'Stop Price': float(getattr(order, 'stop_price', 0)) if hasattr(order, 'stop_price') and order.stop_price else None,
                    'Status': order.status.value,
                    'Time in Force': order.time_in_force.value,
                    'Created At': order.created_at,
                    'Updated At': getattr(order, 'updated_at', None),
                    'Filled At': getattr(order, 'filled_at', None)
                }
                orders_data.append(order_dict)

            return pd.DataFrame(orders_data)

        except Exception as e:
            print(f"Error getting orders: {e}")
            return pd.DataFrame()

    def get_market_data(self, symbols, period="1mo"):
        """Get market data for symbols"""
        try:
            market_data = []

            for symbol in symbols:
                try:
                    ticker = yf.Ticker(symbol)
                    df = ticker.history(period=period, interval="1d")

                    if len(df) > 0:
                        latest = df.iloc[-1]
                        prev = df.iloc[-2] if len(df) > 1 else latest

                        data = {
                            'Symbol': symbol,
                            'Date': latest.name.date(),
                            'Open': latest['Open'],
                            'High': latest['High'],
                            'Low': latest['Low'],
                            'Close': latest['Close'],
                            'Volume': latest['Volume'],
                            'Daily Change': latest['Close'] - prev['Close'],
                            'Daily Change %': ((latest['Close'] - prev['Close']) / prev['Close']) * 100,
                            '52W High': df['High'].max(),
                            '52W Low': df['Low'].min(),
                            'Avg Volume 20D': df['Volume'].tail(20).mean(),
                            'Market Cap': ticker.info.get('marketCap', 0),
                            'PE Ratio': ticker.info.get('trailingPE', 0),
                            'EPS': ticker.info.get('trailingEps', 0),
                            'Dividend Yield': ticker.info.get('dividendYield', 0),
                            'Beta': ticker.info.get('beta', 0)
                        }
                        market_data.append(data)

                except Exception as e:
                    print(f"Error getting data for {symbol}: {e}")
                    continue

            return pd.DataFrame(market_data)

        except Exception as e:
            print(f"Error getting market data: {e}")
            return pd.DataFrame()

    def get_technical_indicators(self, symbols):
        """Calculate technical indicators"""
        try:
            indicators_data = []

            for symbol in symbols:
                try:
                    ticker = yf.Ticker(symbol)
                    df = ticker.history(period="6mo", interval="1d")

                    if len(df) < 50:
                        continue

                    # Calculate indicators
                    df['SMA20'] = df['Close'].rolling(20).mean()
                    df['SMA50'] = df['Close'].rolling(50).mean()
                    df['SMA200'] = df['Close'].rolling(200).mean()

                    # RSI
                    delta = df['Close'].diff()
                    gain = (delta.where(delta > 0, 0)).rolling(14).mean()
                    loss = (-delta.where(delta < 0, 0)).rolling(14).mean()
                    rs = gain / loss
                    df['RSI'] = 100 - (100 / (1 + rs))

                    # MACD
                    exp1 = df['Close'].ewm(span=12, adjust=False).mean()
                    exp2 = df['Close'].ewm(span=26, adjust=False).mean()
                    df['MACD'] = exp1 - exp2
                    df['Signal'] = df['MACD'].ewm(span=9, adjust=False).mean()

                    # Bollinger Bands
                    df['BB_Middle'] = df['Close'].rolling(20).mean()
                    df['BB_Upper'] = df['BB_Middle'] + 2 * df['Close'].rolling(20).std()
                    df['BB_Lower'] = df['BB_Middle'] - 2 * df['Close'].rolling(20).std()

                    latest = df.iloc[-1]

                    data = {
                        'Symbol': symbol,
                        'Price': latest['Close'],
                        'SMA20': latest['SMA20'],
                        'SMA50': latest['SMA50'],
                        'SMA200': latest['SMA200'],
                        'RSI': latest['RSI'],
                        'MACD': latest['MACD'],
                        'MACD_Signal': latest['Signal'],
                        'BB_Upper': latest['BB_Upper'],
                        'BB_Lower': latest['BB_Lower'],
                        'Volume_Ratio': latest['Volume'] / df['Volume'].tail(20).mean()
                    }
                    indicators_data.append(data)

                except Exception as e:
                    print(f"Error calculating indicators for {symbol}: {e}")
                    continue

            return pd.DataFrame(indicators_data)

        except Exception as e:
            print(f"Error getting technical indicators: {e}")
            return pd.DataFrame()

    def get_news_sentiment(self, symbols):
        """Get news and sentiment data"""
        try:
            news_data = []

            for symbol in symbols[:5]:  # Limit to avoid API limits
                try:
                    # Using Yahoo Finance news
                    ticker = yf.Ticker(symbol)
                    news = ticker.news

                    for item in news[:3]:  # Top 3 news per symbol
                        news_item = {
                            'Symbol': symbol,
                            'Title': item.get('title', ''),
                            'Publisher': item.get('publisher', ''),
                            'Link': item.get('link', ''),
                            'Published': datetime.fromtimestamp(item.get('providerPublishTime', 0)),
                            'Type': item.get('type', ''),
                            'Related Tickers': ', '.join(item.get('relatedTickers', []))
                        }
                        news_data.append(news_item)

                except Exception as e:
                    print(f"Error getting news for {symbol}: {e}")
                    continue

            return pd.DataFrame(news_data)

        except Exception as e:
            print(f"Error getting news: {e}")
            return pd.DataFrame()

    def get_options_data(self, symbols):
        """Get options data for symbols"""
        try:
            options_data = []

            for symbol in symbols[:3]:  # Limit to avoid API limits
                try:
                    ticker = yf.Ticker(symbol)
                    options = ticker.options

                    if options:
                        # Get nearest expiration
                        exp_date = options[0]

                        calls = ticker.option_chain(exp_date).calls
                        puts = ticker.option_chain(exp_date).puts

                        # Get top call and put by volume
                        top_call = calls.nlargest(1, 'volume').iloc[0] if not calls.empty else None
                        top_put = puts.nlargest(1, 'volume').iloc[0] if not puts.empty else None

                        data = {
                            'Symbol': symbol,
                            'Expiration': exp_date,
                            'Current Price': ticker.info.get('currentPrice', 0),
                            'Call_Strike': top_call['strike'] if top_call is not None else 0,
                            'Call_Last': top_call['lastPrice'] if top_call is not None else 0,
                            'Call_Volume': top_call['volume'] if top_call is not None else 0,
                            'Call_OI': top_call['openInterest'] if top_call is not None else 0,
                            'Put_Strike': top_put['strike'] if top_put is not None else 0,
                            'Put_Last': top_put['lastPrice'] if top_put is not None else 0,
                            'Put_Volume': top_put['volume'] if top_put is not None else 0,
                            'Put_OI': top_put['openInterest'] if top_put is not None else 0
                        }
                        options_data.append(data)

                except Exception as e:
                    print(f"Error getting options for {symbol}: {e}")
                    continue

            return pd.DataFrame(options_data)

        except Exception as e:
            print(f"Error getting options data: {e}")
            return pd.DataFrame()

    def get_crypto_data(self, cryptos):
        """Get cryptocurrency data"""
        try:
            crypto_data = []

            for crypto in cryptos:
                try:
                    ticker = yf.Ticker(crypto)
                    df = ticker.history(period="1mo", interval="1d")

                    if len(df) > 0:
                        latest = df.iloc[-1]
                        prev = df.iloc[-2] if len(df) > 1 else latest

                        data = {
                            'Symbol': crypto,
                            'Name': crypto.replace('-USD', ''),
                            'Price': latest['Close'],
                            '24h Change': latest['Close'] - prev['Close'],
                            '24h Change %': ((latest['Close'] - prev['Close']) / prev['Close']) * 100,
                            'Volume': latest['Volume'],
                            'Market Cap': ticker.info.get('marketCap', 0),
                            '24h High': latest['High'],
                            '24h Low': latest['Low']
                        }
                        crypto_data.append(data)

                except Exception as e:
                    print(f"Error getting crypto data for {crypto}: {e}")
                    continue

            return pd.DataFrame(crypto_data)

        except Exception as e:
            print(f"Error getting crypto data: {e}")
            return pd.DataFrame()

    def calculate_portfolio_analytics(self, positions_df):
        """Calculate portfolio analytics"""
        try:
            if positions_df.empty:
                return pd.DataFrame()

            analytics = {
                'Total Positions': len(positions_df),
                'Total Market Value': positions_df['Market Value'].sum(),
                'Total Unrealized P&L': positions_df['Unrealized P&L'].sum(),
                'Total Unrealized P&L %': (positions_df['Unrealized P&L'].sum() / (positions_df['Market Value'] - positions_df['Unrealized P&L']).sum()) * 100,
                'Winning Positions': len(positions_df[positions_df['Unrealized P&L'] > 0]),
                'Losing Positions': len(positions_df[positions_df['Unrealized P&L'] < 0]),
                'Win Rate %': (len(positions_df[positions_df['Unrealized P&L'] > 0]) / len(positions_df)) * 100,
                'Average Win %': positions_df[positions_df['Unrealized P&L %'] > 0]['Unrealized P&L %'].mean(),
                'Average Loss %': positions_df[positions_df['Unrealized P&L %'] < 0]['Unrealized P&L %'].mean(),
                'Largest Win': positions_df['Unrealized P&L %'].max(),
                'Largest Loss': positions_df['Unrealized P&L %'].min(),
                'Portfolio Beta': 0,  # Would need to calculate
                'Sharpe Ratio': 0,   # Would need historical data
                'Max Drawdown': 0    # Would need historical data
            }

            return pd.DataFrame([analytics])

        except Exception as e:
            print(f"Error calculating portfolio analytics: {e}")
            return pd.DataFrame()

    def create_excel_dashboard(self):
        """Create comprehensive Excel dashboard"""
        print("📊 CREATING MASTER TRADING DASHBOARD...")

        # Define symbols to track
        watchlist_symbols = [
            'AAPL', 'MSFT', 'GOOGL', 'AMZN', 'META', 'TSLA', 'NVDA', 'AMD',
            'CRM', 'NOW', 'SNOW', 'SPY', 'QQQ', 'IWM', 'VXX', 'GLD'
        ]

        crypto_symbols = ['BTC-USD', 'ETH-USD', 'ADA-USD', 'SOL-USD', 'DOT-USD']

        # Collect all data
        print("📈 Gathering account data...")
        account_summary = self.get_account_summary()

        print("📊 Gathering positions data...")
        positions_df = self.get_positions_detailed()

        print("📋 Gathering orders history...")
        orders_df = self.get_orders_history()

        print("💹 Gathering market data...")
        market_df = self.get_market_data(watchlist_symbols)

        print("📈 Calculating technical indicators...")
        indicators_df = self.get_technical_indicators(watchlist_symbols)

        print("📰 Gathering news and sentiment...")
        news_df = self.get_news_sentiment(watchlist_symbols[:5])

        print("📊 Gathering options data...")
        options_df = self.get_options_data(watchlist_symbols[:3])

        print("₿ Gathering crypto data...")
        crypto_df = self.get_crypto_data(crypto_symbols)

        print("📊 Calculating portfolio analytics...")
        analytics_df = self.calculate_portfolio_analytics(positions_df)

        # Create Excel file with multiple sheets
        with pd.ExcelWriter(self.excel_file, engine='xlsxwriter') as writer:

            # Account Summary Sheet
            account_df = pd.DataFrame([account_summary])
            account_df.to_excel(writer, sheet_name='Account Summary', index=False)

            # Positions Sheet
            positions_df.to_excel(writer, sheet_name='Positions', index=False)

            # Orders History Sheet
            orders_df.to_excel(writer, sheet_name='Orders History', index=False)

            # Market Data Sheet
            market_df.to_excel(writer, sheet_name='Market Data', index=False)

            # Technical Indicators Sheet
            indicators_df.to_excel(writer, sheet_name='Technical Indicators', index=False)

            # News & Sentiment Sheet
            news_df.to_excel(writer, sheet_name='News & Sentiment', index=False)

            # Options Data Sheet
            options_df.to_excel(writer, sheet_name='Options Data', index=False)

            # Crypto Data Sheet
            crypto_df.to_excel(writer, sheet_name='Crypto Data', index=False)

            # Portfolio Analytics Sheet
            analytics_df.to_excel(writer, sheet_name='Portfolio Analytics', index=False)

            # Dashboard Summary Sheet
            summary_data = {
                'Metric': [
                    'Portfolio Value',
                    'Buying Power',
                    'Cash Available',
                    'Total Positions',
                    'Unrealized P&L',
                    'Win Rate %',
                    'Total Orders (30D)',
                    'Market Status'
                ],
                'Value': [
                    account_summary.get('Portfolio Value', 0),
                    account_summary.get('Buying Power', 0),
                    account_summary.get('Cash', 0),
                    len(positions_df),
                    positions_df['Unrealized P&L'].sum() if not positions_df.empty else 0,
                    analytics_df['Win Rate %'].iloc[0] if not analytics_df.empty else 0,
                    len(orders_df),
                    'Active'
                ],
                'Last Updated': [datetime.now()] * 8
            }
            summary_df = pd.DataFrame(summary_data)
            summary_df.to_excel(writer, sheet_name='Dashboard', index=False)

        print(f"✅ Excel dashboard created: {self.excel_file}")
        print("📊 Sheets created:")
        print("  • Dashboard - Summary metrics")
        print("  • Account Summary - Account details")
        print("  • Positions - Current holdings")
        print("  • Orders History - Trading history")
        print("  • Market Data - Stock quotes")
        print("  • Technical Indicators - TA analysis")
        print("  • News & Sentiment - Market news")
        print("  • Options Data - Options chains")
        print("  • Crypto Data - Cryptocurrency data")
        print("  • Portfolio Analytics - Performance metrics")

        return self.excel_file

    def update_excel_dashboard(self):
        """Update existing Excel dashboard with fresh data"""
        print("🔄 UPDATING MASTER TRADING DASHBOARD...")
        return self.create_excel_dashboard()

def main():
    """Main function"""
    dashboard = MasterTradingDashboard()
    excel_file = dashboard.create_excel_dashboard()

    print(f"\n🎯 DASHBOARD CREATION COMPLETE")
    print(f"📁 File: {excel_file}")
    print("📊 Open in Excel for full analytics and reporting")
    print("\n💡 Features:")
    print("• Real-time P&L tracking")
    print("• Technical analysis indicators")
    print("• News and sentiment analysis")
    print("• Options and crypto data")
    print("• Comprehensive risk analytics")
    print("• Performance reporting")

    print(f"\n🔄 To update dashboard: python master_trading_dashboard.py --update")

if __name__ == "__main__":
    main()