"""
Quick Test Script - Verify Trading Bot Setup

This script tests:
1. Import all bot modules
2. Connect to Alpaca API
3. Get account information
4. Test basic bot initialization
"""

import sys
from pathlib import Path

# Add src to path
sys.path.insert(0, str(Path(__file__).parent / 'src'))

print("="*60)
print("TRADING BOT SETUP TEST")
print("="*60)
print()

# Test 1: Import bot modules
print("Test 1: Importing bot modules...")
try:
    from agent.bots.momentum_bot import MomentumBot
    print("✅ All bot modules imported successfully!")
except Exception as e:
    print(f"❌ Error importing bots: {e}")
    sys.exit(1)

print()

# Test 2: Check configuration
print("Test 2: Checking API configuration...")
try:
    from config.api_keys import ALPACA_API_KEY, ALPACA_BASE_URL

    if "your_alpaca" in ALPACA_API_KEY.lower():
        print("⚠️  Warning: API keys not configured yet")
        print("   Please edit config/api_keys.py with your real keys")
    else:
        print("✅ API keys are configured")
        print(f"   Base URL: {ALPACA_BASE_URL}")
except Exception as e:
    print(f"❌ Error loading config: {e}")
    sys.exit(1)

print()

# Test 3: Test Alpaca connection
print("Test 3: Testing Alpaca API connection...")
try:
    from trading.broker_interface import BrokerInterface

    broker = BrokerInterface()
    account = broker.get_account()

    if account:
        print("✅ Successfully connected to Alpaca!")
        print(f"   Account Status: {account.get('status', 'N/A')}")
        print(f"   Buying Power: ${float(account.get('buying_power', 0)):,.2f}")
        print(f"   Cash: ${float(account.get('cash', 0)):,.2f}")
    else:
        print("⚠️  Connected but couldn't get account info")
        print("   This might be okay if using mock data")

except Exception as e:
    print(f"⚠️  API connection issue: {e}")
    print("   This is okay for testing bot logic without real connection")

print()

# Test 4: Test bot initialization
print("Test 4: Testing bot initialization...")
try:
    test_bot = MomentumBot(
        symbols=["AAPL"],
        max_position_size=100.0,
        update_interval=300
    )
    print("✅ Momentum bot initialized successfully!")
    print(f"   Bot name: {test_bot.name}")
    print(f"   Symbols: {test_bot.symbols}")
    print(f"   Max position size: ${test_bot.max_position_size}")
except Exception as e:
    print(f"❌ Error initializing bot: {e}")
    import traceback
    traceback.print_exc()

print()

# Test 5: Test data fetching
print("Test 5: Testing data fetcher...")
try:
    from data.data_fetcher import DataFetcher

    fetcher = DataFetcher()
    data = fetcher.get_stock_data("AAPL", period="5d", interval="1d")

    if data is not None and len(data) > 0:
        print("✅ Data fetcher working!")
        print(f"   Retrieved {len(data)} days of data for AAPL")
        print(f"   Latest close: ${data['Close'].iloc[-1]:.2f}")
    else:
        print("⚠️  No data retrieved - check internet connection")
except Exception as e:
    print(f"⚠️  Data fetcher issue: {e}")

print()
print("="*60)
print("SETUP TEST COMPLETE")
print("="*60)
print()
print("Next Steps:")
print("1. If API keys not configured, edit config/api_keys.py")
print("2. Run a bot: python scripts/bots/quick_start.py")
print("3. Check docs/QUICK_REFERENCE.md for commands")
print()
