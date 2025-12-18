#!/usr/bin/env python3
"""
Comprehensive System Test
Tests all major components of the stock trading system
"""

import os
import sys
from pathlib import Path

# Add src to path
sys.path.insert(0, str(Path(__file__).parent / 'src'))

import yfinance as yf
from alpaca.trading.client import TradingClient
from dotenv import load_dotenv

load_dotenv()

def test_alpaca_connection():
    """Test Alpaca API connection"""
    print("\n" + "="*60)
    print("TEST 1: Alpaca API Connection")
    print("="*60)
    try:
        api_key = os.getenv("ALPACA_PAPER_API_KEY")
        api_secret = os.getenv("ALPACA_PAPER_API_SECRET")
        client = TradingClient(api_key, api_secret, paper=True)
        account = client.get_account()

        print("✓ Connected to Alpaca API")
        print(f"  Portfolio Value: ${float(account.portfolio_value):,.2f}")
        print(f"  Buying Power: ${float(account.buying_power):,.2f}")
        print(f"  Cash: ${float(account.cash):,.2f}")
        return True
    except Exception as e:
        print(f"✗ Error: {e}")
        return False

def test_data_fetching():
    """Test market data fetching"""
    print("\n" + "="*60)
    print("TEST 2: Market Data Fetching")
    print("="*60)
    try:
        symbols = ["AAPL", "MSFT", "GOOGL"]
        for symbol in symbols:
            ticker = yf.Ticker(symbol)
            hist = ticker.history(period="5d")
            if not hist.empty:
                current_price = hist['Close'].iloc[-1]
                print(f"✓ {symbol}: ${current_price:.2f}")
            else:
                print(f"✗ {symbol}: No data")
        return True
    except Exception as e:
        print(f"✗ Error: {e}")
        return False

def test_database():
    """Test database connection"""
    print("\n" + "="*60)
    print("TEST 3: Database")
    print("="*60)
    try:
        from database.db_manager import DatabaseManager
        db = DatabaseManager()
        db.initialize_database()
        print("✓ Database initialized successfully")
        return True
    except Exception as e:
        print(f"✗ Error: {e}")
        return False

def test_portfolio_manager():
    """Test portfolio manager"""
    print("\n" + "="*60)
    print("TEST 4: Portfolio Manager")
    print("="*60)
    try:
        from trading.broker_interface import BrokerInterface
        from trading.order_manager import OrderManager
        from trading.portfolio_manager import PortfolioManager

        broker = BrokerInterface()
        order_manager = OrderManager(broker=broker)
        portfolio = PortfolioManager(broker=broker, order_manager=order_manager)
        portfolio.initialize_portfolio()

        status = portfolio.get_portfolio_summary()
        print("✓ Portfolio Manager initialized")
        print(f"  Total Value: ${status.get('total_value', 0):,.2f}")
        return True
    except Exception as e:
        print(f"✗ Error: {e}")
        return False

def test_technical_analysis():
    """Test technical analysis"""
    print("\n" + "="*60)
    print("TEST 5: Technical Analysis")
    print("="*60)
    try:
        from analysis.technical_analysis import TechnicalAnalysis

        # Get some sample data
        ticker = yf.Ticker("AAPL")
        data = ticker.history(period="30d")

        ta = TechnicalAnalysis()
        indicators = ta.calculate_all_indicators(data)

        print("✓ Technical Analysis working")
        print(f"  Indicators calculated: {len(indicators)}")
        if 'rsi' in indicators:
            print(f"  RSI: {indicators['rsi']:.2f}")
        return True
    except Exception as e:
        print(f"✗ Error: {e}")
        return False

def test_sentiment_analysis():
    """Test sentiment analysis"""
    print("\n" + "="*60)
    print("TEST 6: Sentiment Analysis (Lightweight)")
    print("="*60)
    try:
        from data.sentiment_analyzer import SentimentAnalyzer

        analyzer = SentimentAnalyzer(enable_transformers=False)
        result = analyzer.analyze_textblob("Apple stock surges to new highs!")

        print("✓ Sentiment Analysis working")
        print(f"  Sentiment: {result['sentiment']}")
        print(f"  Polarity: {result['polarity']:.2f}")
        return True
    except Exception as e:
        print(f"✗ Error: {e}")
        return False

def test_risk_manager():
    """Test risk manager"""
    print("\n" + "="*60)
    print("TEST 7: Risk Manager")
    print("="*60)
    try:
        from trading.broker_interface import BrokerInterface
        from trading.risk_manager import RiskManager

        broker = BrokerInterface()
        risk_mgr = RiskManager(broker=broker)

        # Test risk assessment
        risk = risk_mgr.assess_trade_risk("AAPL", 10, "buy", 150.0)

        print("✓ Risk Manager working")
        print(f"  Trade Approved: {risk['approved']}")
        print(f"  Risk Score: {risk['risk_score']:.2f}")
        print(f"  Stop Loss Price: ${risk['stop_loss_price']:.2f}")

        # Test drawdown calculation
        drawdown = risk_mgr.calculate_drawdown()
        print(f"  Current Drawdown: {drawdown['current_drawdown']:.2%}")

        return True
    except Exception as e:
        print(f"✗ Error: {e}")
        return False

def main():
    """Run all tests"""
    print("\n" + "="*60)
    print("STOCK AGENT SYSTEM TEST SUITE")
    print("="*60)

    tests = [
        test_alpaca_connection,
        test_data_fetching,
        test_database,
        test_portfolio_manager,
        test_technical_analysis,
        test_sentiment_analysis,
        test_risk_manager,
    ]

    results = []
    for test in tests:
        try:
            result = test()
            results.append(result)
        except Exception as e:
            print(f"\n✗ Test failed with exception: {e}")
            results.append(False)

    # Summary
    print("\n" + "="*60)
    print("TEST SUMMARY")
    print("="*60)
    passed = sum(results)
    total = len(results)
    print(f"Passed: {passed}/{total}")
    print(f"Success Rate: {passed/total*100:.1f}%")

    if passed == total:
        print("\n✓ ALL TESTS PASSED! System is fully operational.")
    else:
        print(f"\n⚠ {total-passed} test(s) failed. Review errors above.")

    return passed == total

if __name__ == "__main__":
    success = main()
    exit(0 if success else 1)
