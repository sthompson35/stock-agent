"""
Configuration Test Script
Tests all components of the Stock Agent to ensure everything is working correctly
"""

import os
from datetime import datetime

from dotenv import load_dotenv

# Color codes for terminal output
GREEN = '\033[92m'
RED = '\033[91m'
YELLOW = '\033[93m'
BLUE = '\033[94m'
RESET = '\033[0m'

def print_header(text):
    print(f"\n{BLUE}{'='*60}{RESET}")
    print(f"{BLUE}{text:^60}{RESET}")
    print(f"{BLUE}{'='*60}{RESET}\n")

def print_success(text):
    print(f"{GREEN}✓ {text}{RESET}")

def print_error(text):
    print(f"{RED}✗ {text}{RESET}")

def print_warning(text):
    print(f"{YELLOW}⚠ {text}{RESET}")

def print_info(text):
    print(f"  {text}")

# Load environment variables
load_dotenv()

test_results = {
    "total": 0,
    "passed": 0,
    "failed": 0,
    "warnings": 0
}

print_header("Stock Agent Configuration Test")
print(f"Test started at: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n")

# Test 1: Environment Variables
print_header("1. Testing Environment Variables")
test_results["total"] += 1

env_vars = {
    "ALPACA_PAPER_API_KEY": os.getenv("ALPACA_PAPER_API_KEY"),
    "ALPACA_PAPER_API_SECRET": os.getenv("ALPACA_PAPER_API_SECRET"),
    "ALPACA_PAPER_BASE_URL": os.getenv("ALPACA_PAPER_BASE_URL"),
    "ALPHA_VANTAGE_API_KEY": os.getenv("ALPHA_VANTAGE_API_KEY"),
    "NEWS_API_KEY": os.getenv("NEWS_API_KEY"),
    "DATABASE_URL": os.getenv("DATABASE_URL"),
}

all_env_ok = True
for key, value in env_vars.items():
    if value:
        if key in ["ALPHA_VANTAGE_API_KEY"] and not value.strip():
            print_warning(f"{key}: Not configured (optional)")
            test_results["warnings"] += 1
        else:
            print_success(f"{key}: Configured")
    else:
        if key in ["ALPHA_VANTAGE_API_KEY"]:
            print_warning(f"{key}: Not configured (optional)")
            test_results["warnings"] += 1
        else:
            print_error(f"{key}: Missing")
            all_env_ok = False

if all_env_ok:
    print_success("Environment variables configured correctly")
    test_results["passed"] += 1
else:
    print_error("Some required environment variables are missing")
    test_results["failed"] += 1

# Test 2: Required Packages
print_header("2. Testing Required Packages")
test_results["total"] += 1

packages = [
    "pandas",
    "numpy",
    "yfinance",
    "alpaca.trading",
    "dotenv",
    "sqlalchemy",
]

all_packages_ok = True
for package in packages:
    try:
        if package == "dotenv":
            __import__("dotenv")
        elif package == "alpaca.trading":
            __import__("alpaca.trading")
        else:
            __import__(package)
        print_success(f"{package}: Installed")
    except ImportError:
        print_error(f"{package}: Not installed")
        all_packages_ok = False

if all_packages_ok:
    print_success("All required packages installed")
    test_results["passed"] += 1
else:
    print_error("Some required packages are missing")
    test_results["failed"] += 1

# Test 3: Alpaca API Connection
print_header("3. Testing Alpaca API Connection")
test_results["total"] += 1

try:
    from alpaca.trading.client import TradingClient

    api_key = os.getenv("ALPACA_PAPER_API_KEY")
    api_secret = os.getenv("ALPACA_PAPER_API_SECRET")

    if api_key and api_secret:
        trading_client = TradingClient(api_key, api_secret, paper=True)

        # Get account info
        account = trading_client.get_account()

        print_success("Connected to Alpaca API")
        print_info(f"Account Status: {account.status}")
        print_info(f"Buying Power: ${float(account.buying_power):,.2f}")
        print_info(f"Cash: ${float(account.cash):,.2f}")
        print_info(f"Portfolio Value: ${float(account.portfolio_value):,.2f}")

        test_results["passed"] += 1
    else:
        print_error("Alpaca API credentials not found in .env file")
        test_results["failed"] += 1

except Exception as e:
    print_error(f"Alpaca API connection failed: {str(e)}")
    test_results["failed"] += 1

# Test 4: Market Data Access
print_header("4. Testing Market Data Access (Yahoo Finance)")
test_results["total"] += 1

try:
    import yfinance as yf

    # Test fetching data for a popular stock
    ticker = yf.Ticker("AAPL")
    hist = ticker.history(period="5d")

    if not hist.empty:
        print_success("Yahoo Finance data access working")
        print_info(f"Successfully fetched {len(hist)} days of AAPL data")
        print_info(f"Latest close price: ${hist['Close'].iloc[-1]:.2f}")
        test_results["passed"] += 1
    else:
        print_error("No data retrieved from Yahoo Finance")
        test_results["failed"] += 1

except Exception as e:
    print_error(f"Yahoo Finance data access failed: {str(e)}")
    test_results["failed"] += 1

# Test 5: Database Connection
print_header("5. Testing Database Connection")
test_results["total"] += 1

try:
    from sqlalchemy import create_engine, text

    db_url = os.getenv("DATABASE_URL", "sqlite:///stock_agent.db")
    engine = create_engine(db_url)

    with engine.connect() as connection:
        result = connection.execute(text("SELECT 1"))
        result.fetchone()

    print_success("Database connection successful")
    print_info(f"Database URL: {db_url}")
    test_results["passed"] += 1

except Exception as e:
    print_error(f"Database connection failed: {str(e)}")
    test_results["failed"] += 1

# Test 6: Project Structure
print_header("6. Testing Project Structure")
test_results["total"] += 1

required_dirs = [
    "src",
    "config",
    "scripts",
    "logs",
    "data",
]

all_dirs_ok = True
for dir_name in required_dirs:
    if os.path.exists(dir_name):
        print_success(f"Directory '{dir_name}' exists")
    else:
        print_warning(f"Directory '{dir_name}' not found")
        all_dirs_ok = False

if all_dirs_ok:
    print_success("Project structure intact")
    test_results["passed"] += 1
else:
    print_warning("Some directories are missing (may need creation)")
    test_results["warnings"] += 1
    test_results["passed"] += 1

# Test 7: Technical Analysis Libraries
print_header("7. Testing Technical Analysis Libraries")
test_results["total"] += 1

try:
    import pandas as pd
    import ta

    # Create sample data
    data = pd.DataFrame({
        'close': [100, 101, 102, 101, 103, 104, 103, 105],
        'high': [101, 102, 103, 102, 104, 105, 104, 106],
        'low': [99, 100, 101, 100, 102, 103, 102, 104],
        'volume': [1000000] * 8
    })

    # Test RSI calculation
    rsi = ta.momentum.RSIIndicator(data['close'], window=7)
    rsi_value = rsi.rsi().iloc[-1]

    print_success("Technical analysis library working")
    print_info(f"Sample RSI calculation: {rsi_value:.2f}")
    test_results["passed"] += 1

except Exception as e:
    print_error(f"Technical analysis library test failed: {str(e)}")
    test_results["failed"] += 1

# Summary
print_header("Test Summary")
print(f"Total Tests: {test_results['total']}")
print_success(f"Passed: {test_results['passed']}")
print_error(f"Failed: {test_results['failed']}")
print_warning(f"Warnings: {test_results['warnings']}")

success_rate = (test_results['passed'] / test_results['total'] * 100) if test_results['total'] > 0 else 0
print(f"\n{'Success Rate:':<20} {success_rate:.1f}%")

if test_results['failed'] == 0:
    print(f"\n{GREEN}{'='*60}{RESET}")
    print(f"{GREEN}{'All critical tests passed! ✓':^60}{RESET}")
    print(f"{GREEN}{'Your Stock Agent is ready to use!':^60}{RESET}")
    print(f"{GREEN}{'='*60}{RESET}\n")
else:
    print(f"\n{RED}{'='*60}{RESET}")
    print(f"{RED}{'Some tests failed - please review errors above':^60}{RESET}")
    print(f"{RED}{'='*60}{RESET}\n")

print_info("\nNext steps:")
print_info("1. To run a trading bot: python scripts/bots/quick_start.py")
print_info("2. To view documentation: see docs/TRADING_BOTS.md")
print_info("3. To backtest strategies: python scripts/backtest.py")
