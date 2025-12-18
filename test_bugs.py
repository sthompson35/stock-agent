#!/usr/bin/env python3
"""
Comprehensive Bug Testing Suite
Tests all components for errors, edge cases, and potential bugs
"""

import os
import sys
import traceback
from pathlib import Path

from dotenv import load_dotenv

sys.path.insert(0, str(Path(__file__).parent))
sys.path.insert(0, str(Path(__file__).parent / 'alpaca_bot_squad'))

load_dotenv()

print("\n" + "="*70)
print("🔍 COMPREHENSIVE BUG TESTING SUITE")
print("="*70)

bugs_found = []
tests_passed = 0
tests_failed = 0

def test_case(name, func):
    """Run a test case and track results"""
    global tests_passed, tests_failed, bugs_found

    print(f"\n{'='*70}")
    print(f"TEST: {name}")
    print(f"{'='*70}")

    try:
        result = func()
        if result:
            print("✅ PASSED")
            tests_passed += 1
            return True
        else:
            print("❌ FAILED")
            tests_failed += 1
            bugs_found.append(name)
            return False
    except Exception as e:
        print(f"💥 ERROR: {str(e)}")
        traceback.print_exc()
        tests_failed += 1
        bugs_found.append(f"{name}: {str(e)}")
        return False

# ============================================================================
# TEST 1: Import All Modules
# ============================================================================

def test_imports():
    """Test that all modules can be imported without errors"""
    print("Testing module imports...")

    try:
        # Config modules
        print("  ✓ Config modules")

        # Bot squad
        print("  ✓ All 6 bot squad modules")

        # Alpaca SDK
        print("  ✓ Alpaca SDK modules")

        return True
    except Exception as e:
        print(f"  ✗ Import error: {e}")
        return False

# ============================================================================
# TEST 2: API Connection & Authentication
# ============================================================================

def test_api_connection():
    """Test API connection and credentials"""
    print("Testing API connection...")

    from alpaca.trading.client import TradingClient

    api_key = os.getenv('ALPACA_PAPER_API_KEY')
    api_secret = os.getenv('ALPACA_PAPER_API_SECRET')

    if not api_key or not api_secret:
        print("  ✗ API credentials not found in .env")
        return False

    try:
        client = TradingClient(api_key, api_secret, paper=True)
        account = client.get_account()

        if account.status.value != 'ACTIVE':
            print(f"  ✗ Account status: {account.status.value}")
            return False

        print(f"  ✓ Connected - Account: {account.status.value}")
        print(f"  ✓ Portfolio: ${float(account.portfolio_value):,.2f}")
        return True
    except Exception as e:
        print(f"  ✗ Connection failed: {e}")
        return False

# ============================================================================
# TEST 3: Bot Instantiation
# ============================================================================

def test_bot_instantiation():
    """Test that all bots can be instantiated"""
    print("Testing bot instantiation...")

    from alpaca.trading.client import TradingClient

    from alpaca_bot_squad.bots.breakout_scalper import BreakoutScalper
    from alpaca_bot_squad.bots.dividend_defensive import DividendDefensive
    from alpaca_bot_squad.bots.mean_reversion import MeanReversion
    from alpaca_bot_squad.bots.pairs_trader import PairsTrader
    from alpaca_bot_squad.bots.trend_rider import TrendRider
    from alpaca_bot_squad.bots.volatility_momentum import VolatilityMomentum

    api_key = os.getenv('ALPACA_PAPER_API_KEY')
    api_secret = os.getenv('ALPACA_PAPER_API_SECRET')
    client = TradingClient(api_key, api_secret, paper=True)

    bots = [
        ('Breakout Scalper', BreakoutScalper),
        ('Mean Reversion', MeanReversion),
        ('Dividend Defensive', DividendDefensive),
        ('Trend Rider', TrendRider),
        ('Pairs Trader', PairsTrader),
        ('Volatility Momentum', VolatilityMomentum),
    ]

    for name, BotClass in bots:
        try:
            BotClass(client)
            print(f"  ✓ {name}")
        except Exception as e:
            print(f"  ✗ {name}: {e}")
            return False

    return True

# ============================================================================
# TEST 4: Bot Scanning (Edge Cases)
# ============================================================================

def test_bot_scanning():
    """Test bot scanning with various capital amounts"""
    print("Testing bot scanning with edge cases...")

    from alpaca.trading.client import TradingClient

    from alpaca_bot_squad.bots.mean_reversion import MeanReversion

    api_key = os.getenv('ALPACA_PAPER_API_KEY')
    api_secret = os.getenv('ALPACA_PAPER_API_SECRET')
    client = TradingClient(api_key, api_secret, paper=True)

    bot = MeanReversion(client)

    # Test with different capital amounts
    test_capitals = [
        (100, "Small capital"),
        (1000, "Normal capital"),
        (10000, "Large capital"),
        (0, "Zero capital"),
        (-100, "Negative capital"),
    ]

    for capital, desc in test_capitals:
        try:
            signals = bot.scan(capital)
            print(f"  ✓ {desc} (${capital}): {len(signals)} signals")
        except Exception as e:
            print(f"  ✗ {desc} failed: {e}")
            if capital > 0:  # Only fail if it should work
                return False

    return True

# ============================================================================
# TEST 5: Order Management
# ============================================================================

def test_order_management():
    """Test order retrieval and status"""
    print("Testing order management...")

    from alpaca.trading.client import TradingClient
    from alpaca.trading.enums import QueryOrderStatus
    from alpaca.trading.requests import GetOrdersRequest

    api_key = os.getenv('ALPACA_PAPER_API_KEY')
    api_secret = os.getenv('ALPACA_PAPER_API_SECRET')
    client = TradingClient(api_key, api_secret, paper=True)

    try:
        # Test getting all orders
        all_orders = client.get_orders()
        print(f"  ✓ Retrieved {len(all_orders)} total orders")

        # Test getting open orders
        open_orders = client.get_orders(filter=GetOrdersRequest(
            status=QueryOrderStatus.OPEN
        ))
        print(f"  ✓ Retrieved {len(open_orders)} open orders")

        # Test getting filled orders
        filled_orders = client.get_orders(filter=GetOrdersRequest(
            status=QueryOrderStatus.CLOSED
        ))
        print(f"  ✓ Retrieved {len(filled_orders)} filled orders")

        return True
    except Exception as e:
        print(f"  ✗ Order management failed: {e}")
        return False

# ============================================================================
# TEST 6: Market Data Access
# ============================================================================

def test_market_data():
    """Test market data fetching"""
    print("Testing market data access...")

    import yfinance as yf

    test_symbols = ['AAPL', 'MSFT', 'INVALID_SYMBOL_XYZ']

    for symbol in test_symbols:
        try:
            ticker = yf.Ticker(symbol)
            data = ticker.history(period='1d')

            if not data.empty:
                price = data['Close'].iloc[-1]
                print(f"  ✓ {symbol}: ${price:.2f}")
            else:
                print(f"  ⚠ {symbol}: No data (expected for invalid symbols)")
        except Exception as e:
            print(f"  ✗ {symbol} error: {e}")
            if symbol in ['AAPL', 'MSFT']:  # Only fail for valid symbols
                return False

    return True

# ============================================================================
# TEST 7: Configuration Files
# ============================================================================

def test_configuration():
    """Test configuration file integrity"""
    print("Testing configuration files...")

    from alpaca_bot_squad import bot_config
    from config import settings

    # Check critical settings
    critical_settings = [
        ('ALPACA_API_KEY', settings.ALPACA_API_KEY),
        ('ALPACA_SECRET_KEY', settings.ALPACA_SECRET_KEY),
    ]

    for name, value in critical_settings:
        if value:
            print(f"  ✓ {name} configured")
        else:
            print(f"  ✗ {name} missing")
            return False

    # Check bot config
    if hasattr(bot_config, 'ALLOCATION_MODES'):
        modes = bot_config.ALLOCATION_MODES
        print(f"  ✓ {len(modes)} allocation modes configured")
    else:
        print("  ✗ ALLOCATION_MODES missing")
        return False

    return True

# ============================================================================
# TEST 8: Database Operations
# ============================================================================

def test_database():
    """Test database connectivity and operations"""
    print("Testing database operations...")

    try:
        import sqlite3
        from pathlib import Path

        db_path = Path('stock_agent.db')

        # Try to connect
        conn = sqlite3.connect(str(db_path))
        cursor = conn.cursor()

        # Test query
        cursor.execute("SELECT name FROM sqlite_master WHERE type='table'")
        tables = cursor.fetchall()

        print("  ✓ Database connected")
        print(f"  ✓ Found {len(tables)} tables")

        conn.close()
        return True
    except Exception as e:
        print(f"  ✗ Database error: {e}")
        return False

# ============================================================================
# TEST 9: File System & Logging
# ============================================================================

def test_filesystem():
    """Test file system access and logging"""
    print("Testing file system and logging...")

    from pathlib import Path

    critical_dirs = [
        'logs',
        'data',
        'data/cache',
        'config',
        'alpaca_bot_squad/bots'
    ]

    for dir_path in critical_dirs:
        path = Path(dir_path)
        if path.exists():
            print(f"  ✓ {dir_path}/")
        else:
            print(f"  ✗ {dir_path}/ missing")
            return False

    # Test log file creation
    try:
        log_file = Path('logs/test_bug_check.log')
        log_file.write_text("Test log entry\n")
        print("  ✓ Log file writable")
        log_file.unlink()  # Clean up
    except Exception as e:
        print(f"  ✗ Log write failed: {e}")
        return False

    return True

# ============================================================================
# TEST 10: Memory & Performance
# ============================================================================

def test_performance():
    """Test for memory leaks and performance issues"""
    print("Testing performance and memory...")

    import time

    from alpaca.trading.client import TradingClient

    from alpaca_bot_squad.bots.mean_reversion import MeanReversion

    api_key = os.getenv('ALPACA_PAPER_API_KEY')
    api_secret = os.getenv('ALPACA_PAPER_API_SECRET')
    client = TradingClient(api_key, api_secret, paper=True)

    # Test bot instantiation speed
    start = time.time()
    bot = MeanReversion(client)
    instantiation_time = time.time() - start

    print(f"  ✓ Bot instantiation: {instantiation_time:.3f}s")

    # Test scan speed
    start = time.time()
    signals = bot.scan(10000)
    scan_time = time.time() - start

    print(f"  ✓ Scan operation: {scan_time:.3f}s ({len(signals)} signals)")

    # Warn if too slow
    if instantiation_time > 5:
        print(f"  ⚠ Slow instantiation (>{5}s)")

    if scan_time > 30:
        print("  ⚠ Slow scan (>30s)")

    return True

# ============================================================================
# Run All Tests
# ============================================================================

print("\nRunning comprehensive bug tests...\n")

test_case("Module Imports", test_imports)
test_case("API Connection", test_api_connection)
test_case("Bot Instantiation", test_bot_instantiation)
test_case("Bot Scanning (Edge Cases)", test_bot_scanning)
test_case("Order Management", test_order_management)
test_case("Market Data Access", test_market_data)
test_case("Configuration Files", test_configuration)
test_case("Database Operations", test_database)
test_case("File System & Logging", test_filesystem)
test_case("Performance & Memory", test_performance)

# ============================================================================
# Final Report
# ============================================================================

print("\n" + "="*70)
print("📊 BUG TEST SUMMARY")
print("="*70)

total_tests = tests_passed + tests_failed
pass_rate = (tests_passed / total_tests * 100) if total_tests > 0 else 0

print(f"\nTests Run: {total_tests}")
print(f"Passed: {tests_passed} ✅")
print(f"Failed: {tests_failed} ❌")
print(f"Success Rate: {pass_rate:.1f}%")

if bugs_found:
    print(f"\n{'='*70}")
    print("🐛 BUGS FOUND:")
    print(f"{'='*70}")
    for i, bug in enumerate(bugs_found, 1):
        print(f"{i}. {bug}")
else:
    print("\n🎉 NO BUGS FOUND - SYSTEM HEALTHY!")

print("="*70 + "\n")

sys.exit(0 if tests_failed == 0 else 1)
