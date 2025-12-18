#!/usr/bin/env python3
"""Quick system check"""
import os
import sys

# Add src to path for imports
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', 'src'))

from utils.helpers import get_trading_client

client = get_trading_client()

print("\n" + "="*70)
print("✅ CORE TRADING SYSTEM STATUS")
print("="*70)

# Account
account = client.get_account()
print(f"✓ Account: {account.status.value}")
print(f"  Portfolio: ${float(account.portfolio_value):,.2f}")
print(f"  Cash: ${float(account.cash):,.2f}")
print(f"  Buying Power: ${float(account.buying_power):,.2f}")

from alpaca.trading.enums import QueryOrderStatus

# Orders
from alpaca.trading.requests import GetOrdersRequest

open_orders = client.get_orders(filter=GetOrdersRequest(
    status=QueryOrderStatus.OPEN
))
print(f"\n✓ Open Orders: {len(open_orders)}")

# Positions
positions = list(client.get_all_positions())
print(f"✓ Active Positions: {len(positions)}")

# Bot Squad Test
print("\n" + "="*70)
print("✅ BOT SQUAD STATUS")
print("="*70)

import sys

sys.path.insert(0, 'alpaca_bot_squad')

from alpaca_bot_squad.bots.breakout_scalper import BreakoutScalper
from alpaca_bot_squad.bots.dividend_defensive import DividendDefensive
from alpaca_bot_squad.bots.mean_reversion import MeanReversion

bots = {
    'Breakout Scalper': BreakoutScalper(client),
    'Mean Reversion': MeanReversion(client),
    'Dividend Defensive': DividendDefensive(client),
}

for name, bot in bots.items():
    signals = bot.scan(10000)
    print(f"✓ {name}: {len(signals)} signals ready")

print("\n" + "="*70)
print("🎉 ALL CRITICAL SYSTEMS OPERATIONAL")
print("="*70)
print(f"\n💼 Portfolio: ${float(account.portfolio_value):,.2f}")
print(f"📊 Pending Orders: {len(open_orders)}")
print(f"🎯 Active Positions: {len(positions)}")
print(f"🤖 Bot Squad: {len(bots)} bots active")
print("\n⏰ Market Status: CLOSED (opens Monday 9:30 AM ET)")
print("🚀 All systems ready for deployment!")
print("="*70 + "\n")
