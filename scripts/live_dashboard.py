#!/usr/bin/env python3
"""
Live Trading Dashboard - Quick Status
"""

import os
from datetime import datetime

import yfinance as yf
from alpaca.trading.client import TradingClient
from alpaca.trading.enums import QueryOrderStatus
from alpaca.trading.requests import GetOrdersRequest
from dotenv import load_dotenv

load_dotenv()

api_key = os.getenv("ALPACA_PAPER_API_KEY")
api_secret = os.getenv("ALPACA_PAPER_API_SECRET")
client = TradingClient(api_key, api_secret, paper=True)

print("\n" + "="*80)
print(f"{'🚀 LIVE TRADING DASHBOARD 🚀':^80}")
print(f"{datetime.now().strftime('%Y-%m-%d %H:%M:%S'):^80}")
print("="*80)

# Account Overview
account = client.get_account()
print("\n💰 ACCOUNT OVERVIEW")
print(f"   Status: {account.status.value.upper()}")
print(f"   Portfolio Value: ${float(account.portfolio_value):,.2f}")
print(f"   Buying Power: ${float(account.buying_power):,.2f}")
print(f"   Cash: ${float(account.cash):,.2f}")

# Pending Orders
pending_orders = client.get_orders(filter=GetOrdersRequest(status=QueryOrderStatus.OPEN, limit=100))
print(f"\n📋 PENDING ORDERS: {len(pending_orders)}")

if pending_orders:
    total_value = 0
    symbols = {}

    for order in pending_orders:
        if order.symbol not in symbols:
            symbols[order.symbol] = {'qty': 0, 'orders': 0}
        symbols[order.symbol]['qty'] += int(order.qty)
        symbols[order.symbol]['orders'] += 1

    print("\n   Symbol Breakdown:")
    for symbol, data in sorted(symbols.items()):
        try:
            ticker = yf.Ticker(symbol)
            current_price = ticker.history(period="1d")['Close'].iloc[-1]
            est_value = data['qty'] * current_price
            total_value += est_value
            print(f"   {symbol:6} | {data['orders']:2} order(s) | {data['qty']:4} shares | ~${est_value:,.2f}")
        except:
            print(f"   {symbol:6} | {data['orders']:2} order(s) | {data['qty']:4} shares")

    print(f"\n   Estimated Total Order Value: ~${total_value:,.2f}")

# Active Positions
positions = client.get_all_positions()
print(f"\n📊 OPEN POSITIONS: {len(positions)}")

if positions:
    total_market_value = 0
    total_pl = 0

    for pos in positions:
        market_value = float(pos.market_value)
        pl = float(pos.unrealized_pl)
        pl_pct = float(pos.unrealized_plpc) * 100

        total_market_value += market_value
        total_pl += pl

        pl_symbol = "🟢" if pl > 0 else "🔴" if pl < 0 else "⚪"
        print(f"   {pl_symbol} {pos.symbol:6} | {pos.qty:4} shares @ ${float(pos.avg_entry_price):.2f}")
        print(f"      Current: ${float(pos.current_price):.2f} | P&L: ${pl:+,.2f} ({pl_pct:+.2f}%)")

    print(f"\n   Total Position Value: ${total_market_value:,.2f}")
    print(f"   Total P&L: ${total_pl:+,.2f}")

# Market Status
print("\n🌐 MARKET STATUS")
clock = client.get_clock()
if clock.is_open:
    print("   Status: 🟢 OPEN")
    print(f"   Closes: {clock.next_close}")
else:
    print("   Status: 🔴 CLOSED")
    print(f"   Opens: {clock.next_open}")

print("\n" + "="*80)
print(f"{'Ready to trade! 🎯':^80}")
print("="*80 + "\n")
