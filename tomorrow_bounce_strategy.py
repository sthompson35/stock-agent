#!/usr/bin/env python3
"""
TOMORROW'S MARKET STRATEGY - POST-MARKET ANALYSIS
Based on today's -1.1% decline, implementing defensive strategy
"""

import os
import sys
import numpy as np
import pandas as pd
from datetime import datetime, timedelta
from pathlib import Path
from dotenv import load_dotenv

# Add src to path
sys.path.insert(0, str(Path(__file__).parent / 'src'))

from alpaca.trading.client import TradingClient
from alpaca.trading.requests import MarketOrderRequest
from alpaca.trading.enums import OrderSide, TimeInForce
import yfinance as yf

class TomorrowStrategy:
    """
    Tomorrow's Strategy: Defensive Bounce Play

    Today's Market: -1.1% decline (SPY/IWM)
    Strategy: Wait for morning bounce, focus on oversold stocks
    """

    def __init__(self):
        load_dotenv()
        self.api_key = os.getenv("ALPACA_PAPER_API_KEY")
        self.api_secret = os.getenv("ALPACA_PAPER_API_SECRET")
        self.client = TradingClient(self.api_key, self.api_secret, paper=True)

        # Conservative parameters for tomorrow
        self.max_position_size = 0.015  # 1.5% per trade (reduced)
        self.max_portfolio_risk = 0.20  # 20% max risk (reduced)
        self.min_confidence = 0.50      # 50% minimum confidence (increased)
        self.target_profit = 0.03       # 3% target (reduced)
        self.stop_loss = 0.02          # 2% stop loss (increased)

        # Focus on bounce candidates
        self.focus_stocks = [
            'META', 'CRM', 'NOW', 'SNOW', 'AMD', 'NVDA', 'TSLA',
            'SPY', 'QQQ', 'IWM'  # Add ETFs for diversification
        ]

    def get_market_sentiment(self):
        """Analyze market sentiment after today's decline"""
        symbols = ['SPY', 'QQQ', 'IWM', 'VIX']
        sentiment = {}

        for symbol in symbols:
            try:
                ticker = yf.Ticker(symbol)
                df = ticker.history(period="2d", interval="1d")
                if len(df) >= 2:
                    today_change = (df.iloc[-1]['Close'] - df.iloc[-2]['Close']) / df.iloc[-2]['Close']
                    sentiment[symbol] = today_change
            except:
                continue

        avg_decline = np.mean([v for v in sentiment.values() if v < 0])
        return sentiment, avg_decline

    def find_bounce_candidates(self):
        """Find stocks likely to bounce tomorrow"""
        candidates = []

        for symbol in self.focus_stocks:
            try:
                ticker = yf.Ticker(symbol)
                df = ticker.history(period="5d", interval="1d")

                if len(df) < 3:
                    continue

                # Calculate bounce indicators
                recent_low = df['Low'].tail(3).min()
                current_price = df.iloc[-1]['Close']
                recent_high = df['High'].tail(5).max()

                # Oversold conditions
                rsi = self.calculate_rsi(df)
                macd_signal = self.check_macd_divergence(df)

                # Bounce score (0-100)
                bounce_score = 0

                # Price near recent low (potential bounce)
                if current_price <= recent_low * 1.02:
                    bounce_score += 30

                # RSI oversold
                if rsi < 35:
                    bounce_score += 25

                # MACD divergence (bullish)
                if macd_signal:
                    bounce_score += 20

                # Volume increasing
                avg_volume = df['Volume'].tail(10).mean()
                recent_volume = df['Volume'].tail(3).mean()
                if recent_volume > avg_volume * 1.1:
                    bounce_score += 15

                # Within 10% of 5-day high (not too extended)
                if current_price >= recent_high * 0.9:
                    bounce_score += 10

                if bounce_score >= 50:
                    candidates.append({
                        'symbol': symbol,
                        'bounce_score': bounce_score,
                        'rsi': rsi,
                        'price': current_price,
                        'near_low': current_price <= recent_low * 1.02
                    })

            except Exception as e:
                print(f"Error analyzing {symbol}: {e}")
                continue

        return sorted(candidates, key=lambda x: x['bounce_score'], reverse=True)

    def calculate_rsi(self, df, period=14):
        """Calculate RSI"""
        delta = df['Close'].diff()
        gain = (delta.where(delta > 0, 0)).rolling(period).mean()
        loss = (-delta.where(delta < 0, 0)).rolling(period).mean()
        rs = gain / loss
        return 100 - (100 / (1 + rs)).iloc[-1]

    def check_macd_divergence(self, df):
        """Check for bullish MACD divergence"""
        exp1 = df['Close'].ewm(span=12, adjust=False).mean()
        exp2 = df['Close'].ewm(span=26, adjust=False).mean()
        macd = exp1 - exp2
        signal = macd.ewm(span=9, adjust=False).mean()

        # Bullish divergence: MACD higher, price lower (relative to recent lows)
        recent_macd = macd.tail(5)
        recent_price = df['Close'].tail(5)

        if recent_macd.iloc[-1] > recent_macd.iloc[0] and recent_price.iloc[-1] < recent_price.min():
            return True
        return False

    def execute_bounce_strategy(self):
        """Execute tomorrow's bounce strategy"""
        print("🔍 ANALYZING TOMORROW'S BOUNCE OPPORTUNITIES...")

        sentiment, avg_decline = self.get_market_sentiment()
        print(".1%")
        for symbol, change in sentiment.items():
            print(".1%")

        candidates = self.find_bounce_candidates()

        print(f"\n🎯 FOUND {len(candidates)} BOUNCE CANDIDATES")

        executed_trades = 0
        for candidate in candidates[:3]:  # Top 3 candidates
            symbol = candidate['symbol']
            score = candidate['bounce_score']
            rsi = candidate['rsi']

            print(f"\n📊 {symbol}: Bounce Score {score}/100, RSI {rsi:.1f}")
            print(f"   Near Recent Low: {'Yes' if candidate['near_low'] else 'No'}")

            # Conservative position sizing
            account = self.client.get_account()
            position_size = float(account.buying_power) * self.max_position_size

            try:
                indicators = self.calculate_technical_indicators(symbol)
                if indicators:
                    price = indicators['price']
                    qty = int(position_size / price)

                    if qty > 0:
                        order_data = MarketOrderRequest(
                            symbol=symbol,
                            qty=qty,
                            side=OrderSide.BUY,
                            time_in_force=TimeInForce.DAY
                        )

                        order = self.client.submit_order(order_data)
                        print(f"✅ BUY {qty} {symbol} @ market - Bounce Strategy (Score: {score})")
                        executed_trades += 1

            except Exception as e:
                print(f"❌ Error executing {symbol}: {e}")

        if executed_trades == 0:
            print("\n⚠️  No bounce opportunities met criteria. Waiting for better setup.")

        print(f"\n✅ BOUNCE STRATEGY COMPLETE - {executed_trades} trades executed")

    def calculate_technical_indicators(self, symbol, period="5d"):
        """Calculate technical indicators for bounce analysis"""
        try:
            ticker = yf.Ticker(symbol)
            df = ticker.history(period=period, interval="1d")

            if len(df) < 5:
                return None

            latest = df.iloc[-1]
            return {
                'price': latest['Close'],
                'volume': latest['Volume']
            }

        except Exception as e:
            return None

def main():
    """Main function"""
    print("="*70)
    print(" "*20 + "TOMORROW'S BOUNCE STRATEGY")
    print("="*70)
    print("Today's Market: -1.1% decline → Tomorrow: Bounce Play")
    print("Strategy: Conservative, wait for oversold bounce signals")
    print("="*70)

    strategy = TomorrowStrategy()
    strategy.execute_bounce_strategy()

    print(f"\n🎯 STRATEGY COMPLETE")
    print("⚠️  IMPORTANT: This is a defensive strategy after today's decline")
    print("• Only trade if bounce signals are strong")
    print("• Use tight stops (2%)")
    print("• Take profits quickly (3%)")

if __name__ == "__main__":
    main()