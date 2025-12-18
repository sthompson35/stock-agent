#!/usr/bin/env python3
"""
Quick Integration Test - Simulates a trading cycle
"""

import os
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent / 'src'))

import yfinance as yf
from alpaca.trading.client import TradingClient
from analysis.technical_analysis import TechnicalAnalysis
from dotenv import load_dotenv

from data.sentiment_analyzer import SentimentAnalyzer

load_dotenv()

def run_trading_simulation():
    """Simulate a complete trading cycle"""
    print("\n" + "="*70)
    print(" INTEGRATION TEST: Complete Trading Cycle Simulation")
    print("="*70)

    # Step 1: Connect to broker
    print("\n[1/6] Connecting to Alpaca...")
    api_key = os.getenv("ALPACA_PAPER_API_KEY")
    api_secret = os.getenv("ALPACA_PAPER_API_SECRET")
    client = TradingClient(api_key, api_secret, paper=True)
    account = client.get_account()
    print(f"✓ Connected | Portfolio: ${float(account.portfolio_value):,.2f}")

    # Step 2: Fetch market data
    print("\n[2/6] Fetching market data...")
    symbol = "AAPL"
    ticker = yf.Ticker(symbol)
    data = ticker.history(period="30d")
    current_price = data['Close'].iloc[-1]
    print(f"✓ {symbol} Current Price: ${current_price:.2f}")

    # Step 3: Technical analysis
    print("\n[3/6] Running technical analysis...")
    TechnicalAnalysis()

    # Calculate simple indicators
    sma_20 = data['Close'].rolling(window=20).mean().iloc[-1]
    volume_avg = data['Volume'].rolling(window=10).mean().iloc[-1]
    current_volume = data['Volume'].iloc[-1]

    print(f"  20-day SMA: ${sma_20:.2f}")
    print(f"  Price vs SMA: {((current_price/sma_20 - 1)*100):+.2f}%")
    print(f"  Volume vs Avg: {((current_volume/volume_avg - 1)*100):+.2f}%")

    # Step 4: Sentiment analysis
    print("\n[4/6] Analyzing sentiment...")
    analyzer = SentimentAnalyzer(enable_transformers=False)
    sentiment = analyzer.analyze_textblob(f"{symbol} stock showing strong performance")
    print(f"  Sentiment: {sentiment['sentiment']} (polarity: {sentiment['polarity']:.2f})")

    # Step 5: Generate trading signal
    print("\n[5/6] Generating trading signal...")

    signal_score = 0
    reasons = []

    if current_price > sma_20:
        signal_score += 1
        reasons.append("Price above 20-day SMA")

    if current_volume > volume_avg * 1.2:
        signal_score += 1
        reasons.append("Volume surge detected")

    if sentiment['polarity'] > 0:
        signal_score += 1
        reasons.append("Positive sentiment")

    if signal_score >= 2:
        action = "BUY"
        confidence = signal_score / 3
    else:
        action = "HOLD"
        confidence = 1 - (signal_score / 3)

    print(f"  Signal: {action}")
    print(f"  Confidence: {confidence*100:.1f}%")
    print("  Reasons:")
    for reason in reasons:
        print(f"    - {reason}")

    # Step 6: Risk check
    print("\n[6/6] Risk assessment...")
    position_size = 10
    trade_value = position_size * current_price
    portfolio_value = float(account.portfolio_value)
    position_pct = (trade_value / portfolio_value) * 100

    print(f"  Position Size: {position_size} shares")
    print(f"  Trade Value: ${trade_value:,.2f}")
    print(f"  Portfolio %: {position_pct:.2f}%")

    stop_loss_price = current_price * 0.95
    take_profit_price = current_price * 1.06

    print(f"  Stop Loss: ${stop_loss_price:.2f} (-5%)")
    print(f"  Take Profit: ${take_profit_price:.2f} (+6%)")

    risk_ok = position_pct < 10
    print(f"  Risk Check: {'✓ PASS' if risk_ok else '✗ FAIL - Position too large'}")

    # Summary
    print("\n" + "="*70)
    print(" SIMULATION COMPLETE")
    print("="*70)

    if action == "BUY" and risk_ok:
        print(f"\n✓ RECOMMENDATION: BUY {position_size} shares of {symbol} @ ${current_price:.2f}")
        print(f"  Entry: ${current_price:.2f}")
        print(f"  Stop: ${stop_loss_price:.2f}")
        print(f"  Target: ${take_profit_price:.2f}")
        print(f"  Confidence: {confidence*100:.1f}%")
    else:
        print(f"\n○ RECOMMENDATION: {action}")
        print("  Current market conditions suggest waiting for better entry.")

    print("\n" + "="*70 + "\n")

    return True

if __name__ == "__main__":
    try:
        run_trading_simulation()
        print("✓ Integration test completed successfully!\n")
        exit(0)
    except Exception as e:
        print(f"\n✗ Integration test failed: {e}\n")
        import traceback
        traceback.print_exc()
        exit(1)
