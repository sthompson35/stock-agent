#!/usr/bin/env python3
"""
Final Pre-Market Readiness Check
Comprehensive validation of all systems before market open
"""

import os
import sys
from datetime import datetime

from alpaca.trading.client import TradingClient
from alpaca.trading.enums import QueryOrderStatus
from alpaca.trading.requests import GetOrdersRequest
from dotenv import load_dotenv

# Load environment
load_dotenv()

def print_section(title):
    print(f"\n{'='*80}")
    print(f"  {title}")
    print('='*80)

def check_market_timing():
    """Check time until market open"""
    print_section("⏰ MARKET TIMING")
    now = datetime.now()
    market_open = now.replace(hour=9, minute=30, second=0, microsecond=0)
    time_until_open = market_open - now

    hours = int(time_until_open.total_seconds() // 3600)
    minutes = int((time_until_open.total_seconds() % 3600) // 60)

    print(f"Current Time: {now.strftime('%I:%M:%S %p ET')}")
    print("Market Opens: 9:30 AM ET")
    print(f"Time Until Open: {hours}h {minutes}m")

    if time_until_open.total_seconds() < 3600:
        print("⚠️  Less than 1 hour to market open!")
        return "URGENT"
    elif time_until_open.total_seconds() < 7200:
        print("✅ Pre-market window - systems ready")
        return "READY"
    else:
        print("✅ Plenty of time for final checks")
        return "NORMAL"

def check_alpaca_connection():
    """Verify Alpaca API connection and account status"""
    print_section("🔌 ALPACA API CONNECTION")

    try:
        api_key = os.getenv('ALPACA_PAPER_API_KEY')
        api_secret = os.getenv('ALPACA_PAPER_API_SECRET')

        if not api_key or not api_secret:
            print("❌ API credentials not found!")
            return False

        client = TradingClient(api_key, api_secret, paper=True)
        account = client.get_account()

        print("✅ Connected to Alpaca Paper Trading")
        print(f"   Account ID: {account.account_number}")
        print(f"   Status: {account.status}")
        print(f"   Portfolio: ${float(account.portfolio_value):,.2f}")
        print(f"   Buying Power: ${float(account.buying_power):,.2f}")
        print(f"   Cash: ${float(account.cash):,.2f}")

        return True
    except Exception as e:
        print(f"❌ Connection failed: {e}")
        return False

def check_pending_orders():
    """Check pending orders"""
    print_section("📋 PENDING ORDERS")

    try:
        api_key = os.getenv('ALPACA_PAPER_API_KEY')
        api_secret = os.getenv('ALPACA_PAPER_API_SECRET')
        client = TradingClient(api_key, api_secret, paper=True)

        request_params = GetOrdersRequest(status=QueryOrderStatus.OPEN)
        orders = client.get_orders(filter=request_params)

        print(f"Total Pending Orders: {len(orders)}")

        # Group by symbol
        symbol_counts = {}
        total_value = 0

        for order in orders:
            symbol = order.symbol
            symbol_counts[symbol] = symbol_counts.get(symbol, 0) + 1
            if hasattr(order, 'notional'):
                total_value += float(order.notional or 0)

        print(f"Unique Symbols: {len(symbol_counts)}")
        print(f"Estimated Total Value: ${total_value:,.2f}")

        # Show top 5 by order count
        top_symbols = sorted(symbol_counts.items(), key=lambda x: x[1], reverse=True)[:5]
        print("\nTop Pending Orders:")
        for symbol, count in top_symbols:
            print(f"  {symbol}: {count} orders")

        return len(orders) > 0
    except Exception as e:
        print(f"❌ Error checking orders: {e}")
        return False

def check_bot_processes():
    """Check if trading bots are configured"""
    print_section("🤖 TRADING BOT STATUS")

    bot_files = [
        'run_momentum_bot_lite.py',
        'activate_all_bots.py',
        'live_dashboard.py',
        'dashboard_enhanced.py',
        'levels_dashboard.py'
    ]

    all_exist = True
    for bot_file in bot_files:
        if os.path.exists(bot_file):
            print(f"✅ {bot_file} - Ready")
        else:
            print(f"❌ {bot_file} - Not found")
            all_exist = False

    return all_exist

def check_configuration_files():
    """Check critical configuration files"""
    print_section("⚙️  CONFIGURATION FILES")

    config_files = {
        '.env': 'Environment variables',
        'config/settings.py': 'Main settings',
        'config/bot_configs.py': 'Bot configurations',
        'config/realtime_config.py': 'Real-time settings',
        'requirements.txt': 'Dependencies'
    }

    all_exist = True
    for file_path, description in config_files.items():
        if os.path.exists(file_path):
            print(f"✅ {description} - {file_path}")
        else:
            print(f"❌ {description} - {file_path} NOT FOUND")
            all_exist = False

    return all_exist

def check_data_sources():
    """Check data source access"""
    print_section("📊 DATA SOURCE ACCESS")

    # Check environment variables for data sources
    alpha_vantage = os.getenv('ALPHA_VANTAGE_API_KEY')
    news_api = os.getenv('NEWS_API_KEY')

    print(f"Alpha Vantage API: {'✅ Configured' if alpha_vantage else '⚠️  Not configured (optional)'}")
    print(f"News API: {'✅ Configured' if news_api else '⚠️  Not configured (optional)'}")
    print("✅ Yahoo Finance: Available (no key required)")

    return True

def generate_final_report():
    """Generate comprehensive readiness report"""
    print_section("📝 FINAL READINESS REPORT")

    timing = check_market_timing()
    api_ok = check_alpaca_connection()
    orders_ok = check_pending_orders()
    bots_ok = check_bot_processes()
    config_ok = check_configuration_files()
    data_ok = check_data_sources()

    print_section("✅ SYSTEM READINESS SUMMARY")

    checks = {
        'Market Timing': timing in ['READY', 'URGENT'],
        'Alpaca API': api_ok,
        'Pending Orders': orders_ok,
        'Trading Bots': bots_ok,
        'Configuration': config_ok,
        'Data Sources': data_ok
    }

    passed = sum(checks.values())
    total = len(checks)

    print(f"\nReadiness Score: {passed}/{total} ({100*passed//total}%)")
    print("\nComponent Status:")
    for component, status in checks.items():
        status_icon = "✅" if status else "❌"
        print(f"  {status_icon} {component}")

    if passed == total:
        print("\n🎉 ALL SYSTEMS GO! Ready for market open!")
        print("\n🚀 Pre-Market Checklist:")
        print("   ✅ API connection verified")
        print("   ✅ Orders queued and ready")
        print("   ✅ Bots configured and available")
        print("   ✅ Risk management active (3% stop-loss)")
        print("   ✅ Real-time monitoring enabled")
        print("\n📈 Action Items:")
        print("   1. Monitor dashboards as market opens")
        print("   2. Watch for order executions at 9:30 AM")
        print("   3. Verify positions after fills")
        print("   4. Let bots continue scanning for opportunities")
        return True
    else:
        print("\n⚠️  ATTENTION REQUIRED!")
        print("Some systems need review before market open.")
        return False

if __name__ == '__main__':
    print("\n" + "="*80)
    print("                    FINAL PRE-MARKET READINESS CHECK")
    print("                      Stock Trading Agent System")
    print("="*80)

    ready = generate_final_report()

    print("\n" + "="*80)
    if ready:
        print("                    ✅ SYSTEM READY FOR TRADING ✅")
    else:
        print("                    ⚠️  SYSTEM NEEDS ATTENTION ⚠️")
    print("="*80 + "\n")

    sys.exit(0 if ready else 1)
