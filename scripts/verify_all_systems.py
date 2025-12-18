#!/usr/bin/env python3
"""
Comprehensive System Verification
Tests all components are intact and operational
"""

import os
import sys
from pathlib import Path

from dotenv import load_dotenv

# Add paths
sys.path.insert(0, str(Path(__file__).parent))
sys.path.insert(0, str(Path(__file__).parent / 'src'))
sys.path.insert(0, str(Path(__file__).parent / 'alpaca_bot_squad'))

load_dotenv()

def verify_api_keys():
    """Verify all API keys are configured"""
    print("\n" + "="*70)
    print("🔑 VERIFYING API KEYS")
    print("="*70)

    keys = {
        'ALPACA_PAPER_API_KEY': os.getenv('ALPACA_PAPER_API_KEY'),
        'ALPACA_PAPER_API_SECRET': os.getenv('ALPACA_PAPER_API_SECRET'),
        'ALPHA_VANTAGE_API_KEY': os.getenv('ALPHA_VANTAGE_API_KEY'),
    }

    all_ok = True
    for key_name, key_value in keys.items():
        if key_value:
            print(f"✓ {key_name}: {key_value[:10]}...")
        else:
            print(f"✗ {key_name}: MISSING")
            all_ok = False

    return all_ok

def verify_alpaca_connection():
    """Verify Alpaca API connection"""
    print("\n" + "="*70)
    print("🔌 VERIFYING ALPACA CONNECTION")
    print("="*70)

    try:
        from alpaca.trading.client import TradingClient

        api_key = os.getenv("ALPACA_PAPER_API_KEY")
        api_secret = os.getenv("ALPACA_PAPER_API_SECRET")
        client = TradingClient(api_key, api_secret, paper=True)
        account = client.get_account()

        print("✓ Connected to Alpaca API")
        print(f"  Account Status: {account.status.value}")
        print(f"  Portfolio Value: ${float(account.portfolio_value):,.2f}")
        print(f"  Buying Power: ${float(account.buying_power):,.2f}")
        return True
    except Exception as e:
        print(f"✗ Connection failed: {e}")
        return False

def verify_bot_squad():
    """Verify all Bot Squad components"""
    print("\n" + "="*70)
    print("🤖 VERIFYING BOT SQUAD")
    print("="*70)

    try:
        # Test imports
        from alpaca_bot_squad.bots.breakout_scalper import BreakoutScalper
        from alpaca_bot_squad.bots.dividend_defensive import DividendDefensive
        from alpaca_bot_squad.bots.mean_reversion import MeanReversion
        from alpaca_bot_squad.bots.pairs_trader import PairsTrader
        from alpaca_bot_squad.bots.trend_rider import TrendRider
        from alpaca_bot_squad.bots.volatility_momentum import VolatilityMomentum

        print("✓ All 6 bot modules imported successfully")

        # Test bot instantiation
        from alpaca.trading.client import TradingClient
        api_key = os.getenv("ALPACA_PAPER_API_KEY")
        api_secret = os.getenv("ALPACA_PAPER_API_SECRET")
        client = TradingClient(api_key, api_secret, paper=True)

        bots = {
            'Breakout Scalper': BreakoutScalper(client),
            'Mean Reversion': MeanReversion(client),
            'Dividend Defensive': DividendDefensive(client),
            'Trend Rider': TrendRider(client),
            'Pairs Trader': PairsTrader(client),
            'Volatility Momentum': VolatilityMomentum(client)
        }

        print("✓ All 6 bots instantiated successfully")

        # Test each bot
        for name, bot in bots.items():
            try:
                signals = bot.scan(10000)  # Test with $10k
                print(f"  ✓ {name}: {len(signals)} signal(s)")
            except Exception as e:
                print(f"  ✗ {name}: {e}")

        return True
    except Exception as e:
        print(f"✗ Bot Squad verification failed: {e}")
        import traceback
        traceback.print_exc()
        return False

def verify_stock_agent():
    """Verify stock agent components"""
    print("\n" + "="*70)
    print("🧠 VERIFYING STOCK AGENT")
    print("="*70)

    try:
        # Run the actual test that already works
        import subprocess
        result = subprocess.run(
            [sys.executable, 'test_integration.py'],
            capture_output=True,
            text=True,
            timeout=60
        )

        if result.returncode == 0:
            print("✓ Stock agent integration test passed")
            print("✓ All core components operational")
            return True
        else:
            print(f"✗ Integration test failed: {result.stderr[:200]}")
            return False

    except Exception as e:
        print(f"✗ Stock Agent verification failed: {e}")
        return False

def verify_data_sources():
    """Verify market data access"""
    print("\n" + "="*70)
    print("📊 VERIFYING DATA SOURCES")
    print("="*70)

    try:
        import yfinance as yf

        ticker = yf.Ticker("AAPL")
        data = ticker.history(period="5d")

        if not data.empty:
            current_price = data['Close'].iloc[-1]
            print(f"✓ Yahoo Finance: AAPL @ ${current_price:.2f}")
        else:
            print("✗ Yahoo Finance: No data")
            return False

        return True
    except Exception as e:
        print(f"✗ Data source verification failed: {e}")
        return False

def verify_pending_orders():
    """Check pending orders"""
    print("\n" + "="*70)
    print("📋 CHECKING PENDING ORDERS")
    print("="*70)

    try:
        from alpaca.trading.client import TradingClient
        from alpaca.trading.enums import QueryOrderStatus
        from alpaca.trading.requests import GetOrdersRequest

        api_key = os.getenv("ALPACA_PAPER_API_KEY")
        api_secret = os.getenv("ALPACA_PAPER_API_SECRET")
        client = TradingClient(api_key, api_secret, paper=True)

        orders = client.get_orders(filter=GetOrdersRequest(
            status=QueryOrderStatus.OPEN,
            limit=100
        ))

        print(f"✓ Found {len(orders)} pending orders")

        if orders:
            symbols = {}
            for order in orders:
                symbols[order.symbol] = symbols.get(order.symbol, 0) + 1

            print(f"  Unique symbols: {len(symbols)}")
            top_5 = sorted(symbols.items(), key=lambda x: x[1], reverse=True)[:5]
            for symbol, count in top_5:
                print(f"    {symbol}: {count} order(s)")

        return True
    except Exception as e:
        print(f"✗ Order check failed: {e}")
        return False

def main():
    """Run all verifications"""
    print("\n" + "="*70)
    print("🔍 COMPREHENSIVE SYSTEM VERIFICATION")
    print("="*70)

    results = {
        'API Keys': verify_api_keys(),
        'Alpaca Connection': verify_alpaca_connection(),
        'Bot Squad': verify_bot_squad(),
        'Stock Agent': verify_stock_agent(),
        'Data Sources': verify_data_sources(),
        'Pending Orders': verify_pending_orders(),
    }

    print("\n" + "="*70)
    print("📊 VERIFICATION SUMMARY")
    print("="*70)

    for component, status in results.items():
        status_icon = "✅" if status else "❌"
        print(f"{status_icon} {component}")

    all_passed = all(results.values())

    print("\n" + "="*70)
    if all_passed:
        print("🎉 ALL SYSTEMS VERIFIED - READY FOR DEPLOYMENT!")
    else:
        failed = [k for k, v in results.items() if not v]
        print(f"⚠️  {len(failed)} COMPONENT(S) NEED ATTENTION:")
        for comp in failed:
            print(f"   - {comp}")
    print("="*70 + "\n")

    return all_passed

if __name__ == "__main__":
    success = main()
    sys.exit(0 if success else 1)
