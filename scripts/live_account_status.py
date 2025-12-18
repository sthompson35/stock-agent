#!/usr/bin/env python3
"""
Live Trading Account Status Monitor
Shows real-time status of your LIVE Alpaca trading account
⚠️ This connects to your REAL MONEY account
"""

import os
from datetime import datetime

from alpaca.trading.client import TradingClient
from alpaca.trading.enums import QueryOrderStatus
from alpaca.trading.requests import GetOrdersRequest
from dotenv import load_dotenv

load_dotenv()

def get_account_mode():
    """Determine if we're in live or paper mode"""
    mode = os.getenv('AGENT_MODE', 'paper')
    use_live = os.getenv('USE_LIVE_TRADING', 'false').lower() == 'true'

    if mode == 'live' or use_live:
        return 'LIVE'
    return 'PAPER'

def connect_to_account():
    """Connect to the appropriate account (live or paper)"""
    mode = get_account_mode()

    if mode == 'LIVE':
        api_key = os.getenv('ALPACA_LIVE_API_KEY')
        api_secret = os.getenv('ALPACA_LIVE_API_SECRET')

        if not api_key or not api_secret:
            print("\n❌ ERROR: Live API credentials not found in .env file")
            print("Please run: python setup_live_trading.py\n")
            return None, None

        client = TradingClient(api_key, api_secret, paper=False)
        print("\n🔴 CONNECTED TO LIVE TRADING ACCOUNT (REAL MONEY)")
    else:
        api_key = os.getenv('ALPACA_PAPER_API_KEY')
        api_secret = os.getenv('ALPACA_PAPER_API_SECRET')
        client = TradingClient(api_key, api_secret, paper=True)
        print("\n🟢 CONNECTED TO PAPER TRADING ACCOUNT (SIMULATED)")

    return client, mode

def display_account_status(client, mode):
    """Display comprehensive account status"""
    try:
        account = client.get_account()

        print("\n" + "="*70)
        print(f"💰 {mode} TRADING ACCOUNT STATUS")
        print("="*70)

        # Basic account info
        print("\n📋 Account Information:")
        print(f"   Account Number: {account.account_number}")
        print(f"   Status: {account.status}")
        print(f"   Currency: {account.currency}")
        print(f"   Created: {account.created_at}")

        # Financial overview
        portfolio_value = float(account.portfolio_value)
        cash = float(account.cash)
        buying_power = float(account.buying_power)
        equity = float(account.equity)

        print("\n💵 Financial Overview:")
        print(f"   Portfolio Value: ${portfolio_value:>15,.2f}")
        print(f"   Cash:            ${cash:>15,.2f}")
        print(f"   Equity:          ${equity:>15,.2f}")
        print(f"   Buying Power:    ${buying_power:>15,.2f}")

        # P&L
        print("\n📊 Profit & Loss:")
        print(f"   Last Equity:     ${float(account.last_equity):>15,.2f}")

        if hasattr(account, 'equity') and hasattr(account, 'last_equity'):
            daily_pl = equity - float(account.last_equity)
            daily_pl_pct = (daily_pl / float(account.last_equity) * 100) if float(account.last_equity) > 0 else 0
            status_emoji = "🟢" if daily_pl >= 0 else "🔴"
            print(f"   Daily P/L:       {status_emoji} ${daily_pl:>13,.2f} ({daily_pl_pct:>6.2f}%)")

        # Day trading info
        print("\n🔄 Day Trading Status:")
        print(f"   Pattern Day Trader: {account.pattern_day_trader}")
        print(f"   Day Trade Count: {account.daytrade_count}/3 (last 5 days)")
        print(f"   Trading Blocked: {account.trading_blocked}")
        print(f"   Account Blocked: {account.account_blocked}")

        # Margin info
        if hasattr(account, 'multiplier'):
            print("\n💳 Margin Information:")
            print(f"   Multiplier: {account.multiplier}x")
            print(f"   Initial Margin: ${float(account.initial_margin):,.2f}")
            print(f"   Maintenance Margin: ${float(account.maintenance_margin):,.2f}")
            print(f"   Long Market Value: ${float(account.long_market_value):,.2f}")
            print(f"   Short Market Value: ${float(account.short_market_value):,.2f}")

        return account

    except Exception as e:
        print(f"\n❌ Error retrieving account info: {str(e)}\n")
        return None

def display_positions(client):
    """Display current positions"""
    try:
        positions = client.get_all_positions()

        if not positions:
            print("\n📊 POSITIONS: None")
            return

        print(f"\n📊 CURRENT POSITIONS ({len(positions)} total):")
        print("-" * 70)

        total_market_value = 0
        total_unrealized_pl = 0

        for pos in sorted(positions, key=lambda x: float(x.market_value), reverse=True):
            symbol = pos.symbol
            qty = float(pos.qty)
            avg_entry = float(pos.avg_entry_price)
            current_price = float(pos.current_price)
            market_value = float(pos.market_value)
            unrealized_pl = float(pos.unrealized_pl)
            unrealized_plpc = float(pos.unrealized_plpc) * 100

            total_market_value += market_value
            total_unrealized_pl += unrealized_pl

            status = "🟢" if unrealized_pl >= 0 else "🔴"

            print(f"{status} {symbol:6} | Qty: {qty:>8.0f} | Entry: ${avg_entry:>8.2f} | "
                  f"Current: ${current_price:>8.2f} | Value: ${market_value:>10,.2f} | "
                  f"P/L: ${unrealized_pl:>8.2f} ({unrealized_plpc:>6.2f}%)")

        print("-" * 70)
        print(f"TOTAL          | Market Value: ${total_market_value:>10,.2f} | "
              f"Unrealized P/L: ${total_unrealized_pl:>8,.2f}")

    except Exception as e:
        print(f"\n❌ Error retrieving positions: {str(e)}\n")

def display_recent_orders(client, limit=10):
    """Display recent orders"""
    try:
        request = GetOrdersRequest(
            status=QueryOrderStatus.ALL,
            limit=limit
        )
        orders = client.get_orders(filter=request)

        if not orders:
            print("\n📋 RECENT ORDERS: None")
            return

        print(f"\n📋 RECENT ORDERS (Last {limit}):")
        print("-" * 70)

        for order in orders:
            symbol = order.symbol
            side = order.side.value
            qty = order.qty
            order_type = order.type.value
            status = order.status.value

            submitted = order.submitted_at.strftime("%Y-%m-%d %H:%M:%S") if order.submitted_at else "N/A"

            status_emoji = {
                'filled': '✅',
                'new': '⏳',
                'partially_filled': '🔄',
                'canceled': '❌',
                'rejected': '🚫',
                'pending_new': '⏳'
            }.get(status, '❓')

            print(f"{status_emoji} {symbol:6} | {side:4} {qty:>6} | {order_type:12} | "
                  f"{status:15} | {submitted}")

    except Exception as e:
        print(f"\n❌ Error retrieving orders: {str(e)}\n")

def display_warnings(account, mode):
    """Display important warnings and alerts"""
    if not account:
        return

    warnings = []

    # Check for blocked trading
    if account.trading_blocked:
        warnings.append("🚨 TRADING IS BLOCKED on this account!")

    if account.account_blocked:
        warnings.append("🚨 ACCOUNT IS BLOCKED!")

    # Check day trade count
    if account.daytrade_count >= 2:
        warnings.append(f"⚠️  Day trade count: {account.daytrade_count}/3 - Approaching PDT limit!")

    # Check if pattern day trader without sufficient equity
    if account.pattern_day_trader and float(account.equity) < 25000:
        warnings.append("⚠️  PDT flagged but equity < $25,000 - Trading may be restricted!")

    # Check buying power
    buying_power = float(account.buying_power)
    if buying_power < 100:
        warnings.append(f"⚠️  Low buying power: ${buying_power:.2f}")

    # Live account specific warnings
    if mode == 'LIVE':
        warnings.append("🔴 YOU ARE IN LIVE TRADING MODE - ALL TRADES USE REAL MONEY!")

    if warnings:
        print("\n" + "="*70)
        print("⚠️  IMPORTANT ALERTS:")
        print("="*70)
        for warning in warnings:
            print(f"  {warning}")
        print("="*70)

def main():
    """Main execution"""
    print("\n" + "="*70)
    print("🔍 LIVE ACCOUNT STATUS MONITOR")
    print("="*70)
    print(f"Timestamp: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")

    # Connect to account
    client, mode = connect_to_account()
    if not client:
        return

    # Display account status
    account = display_account_status(client, mode)

    # Display positions
    display_positions(client)

    # Display recent orders
    display_recent_orders(client, limit=10)

    # Display warnings
    display_warnings(account, mode)

    print("\n" + "="*70)
    print("✅ Status check complete")
    print("="*70 + "\n")

    # Provide guidance
    if mode == 'PAPER':
        print("💡 To switch to LIVE trading: python setup_live_trading.py")
    else:
        print("💡 To return to PAPER trading: Edit .env file - AGENT_MODE=paper")
    print()

if __name__ == "__main__":
    main()
