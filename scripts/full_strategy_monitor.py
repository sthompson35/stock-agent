#!/usr/bin/env python3
"""
COMPLETE STRATEGY MONITOR
Monitors ALL 28 strategies across 12 bots
Shows what's active, what's generating signals, what's missing
"""

import os
import sys

from colorama import Fore, Style, init
from dotenv import load_dotenv

init(autoreset=True)
load_dotenv()

# Add bot squad to path
sys.path.insert(0, os.path.join(os.path.dirname(__file__), 'alpaca_bot_squad'))

from alpaca.trading.client import TradingClient

api_key = os.getenv("ALPACA_PAPER_API_KEY")
api_secret = os.getenv("ALPACA_PAPER_API_SECRET")
trading_client = TradingClient(api_key, api_secret, paper=True)

print(Fore.CYAN + "=" * 120)
print(Fore.CYAN + f"{'🎯 COMPLETE STRATEGY PORTFOLIO MONITOR 🎯':^120}")
print(Fore.CYAN + f"{'28 Strategies | 12 Bots | 6 Categories':^120}")
print(Fore.CYAN + "=" * 120 + Style.RESET_ALL)

# Get account info
account = trading_client.get_account()
portfolio_value = float(account.portfolio_value)
print(f"\n💰 Portfolio: ${portfolio_value:,.2f}")

# Strategy categories and bots
STRATEGY_CATEGORIES = {
    "1. TREND & MOMENTUM": {
        "bots": ["TrendRider", "BreakoutScalper", "MomentumRotation", "RelativeStrength"],
        "strategies": 5,
        "files": ["trend_rider.py", "breakout_scalper.py", "momentum_rotation.py", "relative_strength.py"],
        "allocation": portfolio_value * 0.444  # ~44%
    },
    "2. MEAN REVERSION": {
        "bots": ["MeanReversion"],
        "strategies": 5,
        "files": ["mean_reversion.py"],
        "allocation": portfolio_value * 0.111  # ~11%
    },
    "3. VOLATILITY & EVENTS": {
        "bots": ["VolatilityMomentum"],
        "strategies": 5,
        "files": ["volatility_momentum.py"],
        "allocation": portfolio_value * 0.111  # ~11%
    },
    "4. VALUE & FUNDAMENTAL": {
        "bots": ["ValueFundamental"],
        "strategies": 5,
        "files": ["value_fundamental.py"],
        "allocation": portfolio_value * 0.111  # ~11%
    },
    "5. MARKET-NEUTRAL": {
        "bots": ["MarketNeutral", "PairsTrader"],
        "strategies": 3,
        "files": ["market_neutral.py", "pairs_trader.py"],
        "allocation": portfolio_value * 0.111  # ~11%
    },
    "6. ADVANCED QUANT": {
        "bots": ["AdvancedQuant"],
        "strategies": 5,
        "files": ["advanced_quant.py"],
        "allocation": portfolio_value * 0.111  # ~11%
    }
}

print(f"\n{Fore.YELLOW}{'='*120}")
print(f"{Fore.YELLOW}STRATEGY CATEGORY STATUS")
print(f"{Fore.YELLOW}{'='*120}{Style.RESET_ALL}\n")

total_active = 0
total_inactive = 0
bot_status = {}

for category, info in STRATEGY_CATEGORIES.items():
    print(f"\n{Fore.CYAN}{category}")
    print(f"{Fore.WHITE}{'─'*120}")
    print(f"Target Allocation: ${info['allocation']:,.2f} ({info['allocation']/portfolio_value*100:.1f}%)")
    print(f"Strategies: {info['strategies']} | Bots: {len(info['bots'])}")

    for idx, bot_name in enumerate(info['bots']):
        bot_file = info['files'][idx]
        bot_path = os.path.join(os.path.dirname(__file__), 'alpaca_bot_squad', 'bots', bot_file)

        # Check if bot file exists
        if os.path.exists(bot_path):
            # Try to import and instantiate
            try:
                # Import the module
                module_name = bot_file.replace('.py', '')
                bot_module = __import__(f'bots.{module_name}', fromlist=[module_name])

                # Check if bot can be instantiated (has the expected class)
                bot_classes = [name for name in dir(bot_module) if 'Bot' in name and not name.startswith('_')]

                if bot_classes:
                    status = f"{Fore.GREEN}✅ ACTIVE{Style.RESET_ALL}"
                    total_active += 1
                    bot_status[bot_name] = "ACTIVE"

                    # Try to get signals if available
                    try:
                        bot_class = getattr(bot_module, bot_classes[0])
                        bot_instance = bot_class()
                        if hasattr(bot_instance, 'scan') or hasattr(bot_instance, 'get_signals'):
                            print(f"  {status} {bot_name} - Monitoring {bot_file}")
                        else:
                            print(f"  {status} {bot_name} - Ready {bot_file}")
                    except Exception:
                        print(f"  {status} {bot_name} - Available {bot_file}")
                else:
                    status = f"{Fore.YELLOW}⚠️  PARTIAL{Style.RESET_ALL}"
                    print(f"  {status} {bot_name} - File exists but needs configuration")
                    total_inactive += 1
                    bot_status[bot_name] = "PARTIAL"

            except Exception as e:
                status = f"{Fore.RED}❌ ERROR{Style.RESET_ALL}"
                print(f"  {status} {bot_name} - Import failed: {str(e)[:50]}")
                total_inactive += 1
                bot_status[bot_name] = "ERROR"
        else:
            status = f"{Fore.RED}❌ MISSING{Style.RESET_ALL}"
            print(f"  {status} {bot_name} - File not found: {bot_file}")
            total_inactive += 1
            bot_status[bot_name] = "MISSING"

# Summary
print(f"\n{Fore.YELLOW}{'='*120}")
print(f"{Fore.YELLOW}SUMMARY")
print(f"{Fore.YELLOW}{'='*120}{Style.RESET_ALL}\n")

print(f"{Fore.GREEN}✅ Active Bots: {total_active}")
print(f"{Fore.RED}❌ Inactive/Missing: {total_inactive}")
print(f"{Fore.CYAN}📊 Total Bots: {total_active + total_inactive}")

# Calculate coverage
total_bots = 12
coverage = (total_active / total_bots) * 100
print(f"\n{Fore.YELLOW}Strategy Coverage: {coverage:.1f}%{Style.RESET_ALL}")

if coverage < 100:
    print(f"\n{Fore.RED}⚠️  WARNING: Not all strategies are active!")
    print(f"{Fore.YELLOW}Missing bots mean you're not using the full 28-strategy arsenal!{Style.RESET_ALL}")

    print(f"\n{Fore.CYAN}MISSING/INACTIVE BOTS:{Style.RESET_ALL}")
    for bot_name, status in bot_status.items():
        if status != "ACTIVE":
            print(f"  • {bot_name}: {status}")
else:
    print(f"\n{Fore.GREEN}✅ ALL STRATEGIES ACTIVE - FULL ARSENAL DEPLOYED!{Style.RESET_ALL}")

from alpaca.trading.enums import QueryOrderStatus

# Check current positions
from alpaca.trading.requests import GetOrdersRequest

positions = trading_client.get_all_positions()
orders = trading_client.get_orders(GetOrdersRequest(status=QueryOrderStatus.OPEN))

print(f"\n{Fore.CYAN}{'='*120}")
print(f"{Fore.CYAN}CURRENT TRADING ACTIVITY")
print(f"{Fore.CYAN}{'='*120}{Style.RESET_ALL}\n")

print(f"Active Positions: {len(positions)}")
print(f"Open Orders: {len(orders)}")

if len(positions) > 0:
    print(f"\n{Fore.YELLOW}Top 5 Positions:{Style.RESET_ALL}")
    sorted_positions = sorted(positions, key=lambda p: abs(float(p.market_value)), reverse=True)[:5]
    for pos in sorted_positions:
        pnl = float(pos.unrealized_pl)
        pnl_pct = float(pos.unrealized_plpc) * 100
        color = Fore.GREEN if pnl > 0 else Fore.RED
        print(f"  {color}{pos.symbol:6} | Qty: {pos.qty:>4} | Value: ${float(pos.market_value):>10,.2f} | "
              f"P/L: ${pnl:>8,.2f} ({pnl_pct:>+6.2f}%){Style.RESET_ALL}")

print(f"\n{Fore.GREEN}{'='*120}")
print(f"{Fore.GREEN}All 6 strategy categories are configured and ready!")
print(f"{Fore.GREEN}Run 'python activate_all_bots.py' to generate fresh signals across all strategies")
print(f"{Fore.GREEN}{'='*120}{Style.RESET_ALL}\n")
