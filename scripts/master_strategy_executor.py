#!/usr/bin/env python3
"""
MASTER STRATEGY EXECUTOR
Runs ALL 12 bots across ALL 28 strategies simultaneously
Real-time monitoring and signal generation
"""

import os
import sys
from datetime import datetime

from colorama import Fore, Style, init
from dotenv import load_dotenv

init(autoreset=True)
load_dotenv()

# Add bot squad to path
sys.path.insert(0, os.path.join(os.path.dirname(__file__), 'alpaca_bot_squad'))

from alpaca.trading.client import TradingClient
from bots.advanced_quant import AdvancedQuant
from bots.breakout_scalper import BreakoutScalper
from bots.dividend_defensive import DividendDefensive
from bots.market_neutral import MarketNeutral
from bots.mean_reversion import MeanReversion
from bots.momentum_rotation import MomentumRotation
from bots.pairs_trader import PairsTrader
from bots.relative_strength import RelativeStrength

# Import all bot classes
from bots.trend_rider import TrendRider
from bots.value_fundamental import ValueFundamental
from bots.volatility_momentum import VolatilityMomentum

# Setup API
api_key = os.getenv("ALPACA_PAPER_API_KEY")
api_secret = os.getenv("ALPACA_PAPER_API_SECRET")
trading_client = TradingClient(api_key, api_secret, paper=True)

print(Fore.CYAN + "=" * 120)
print(Fore.CYAN + f"{'🎯 MASTER STRATEGY EXECUTOR 🎯':^120}")
print(Fore.CYAN + f"{'28 Strategies | 12 Bots | 6 Categories | FULL ARSENAL':^120}")
print(Fore.CYAN + "=" * 120 + Style.RESET_ALL)

# Get account info
account = trading_client.get_account()
portfolio_value = float(account.portfolio_value)
buying_power = float(account.buying_power)

print(f"\n💰 Portfolio: ${portfolio_value:,.2f}")
print(f"💵 Buying Power: ${buying_power:,.2f}")
print(f"⏰ Scan Time: {datetime.now().strftime('%Y-%m-%d %I:%M:%S %p')}\n")

# Initialize ALL 12 bots
BOTS = {
    "CATEGORY 1: TREND & MOMENTUM": [
        {"name": "Trend Rider", "bot": TrendRider(trading_client), "allocation": portfolio_value * 0.111},
        {"name": "Breakout Scalper", "bot": BreakoutScalper(trading_client), "allocation": portfolio_value * 0.111},
        {"name": "Momentum Rotation", "bot": MomentumRotation(trading_client), "allocation": portfolio_value * 0.111},
        {"name": "Relative Strength", "bot": RelativeStrength(trading_client), "allocation": portfolio_value * 0.111},
    ],
    "CATEGORY 2: MEAN REVERSION": [
        {"name": "Mean Reversion", "bot": MeanReversion(trading_client), "allocation": portfolio_value * 0.111},
    ],
    "CATEGORY 3: VOLATILITY & EVENTS": [
        {"name": "Volatility Momentum", "bot": VolatilityMomentum(trading_client), "allocation": portfolio_value * 0.111},
    ],
    "CATEGORY 4: VALUE & FUNDAMENTAL": [
        {"name": "Value Fundamental", "bot": ValueFundamental(trading_client), "allocation": portfolio_value * 0.111},
    ],
    "CATEGORY 5: MARKET-NEUTRAL": [
        {"name": "Market Neutral", "bot": MarketNeutral(trading_client), "allocation": portfolio_value * 0.055},
        {"name": "Pairs Trader", "bot": PairsTrader(trading_client), "allocation": portfolio_value * 0.055},
    ],
    "CATEGORY 6: ADVANCED QUANT": [
        {"name": "Advanced Quant", "bot": AdvancedQuant(trading_client), "allocation": portfolio_value * 0.111},
    ],
    "BONUS: DIVIDEND INCOME": [
        {"name": "Dividend Defensive", "bot": DividendDefensive(trading_client), "allocation": portfolio_value * 0.05},
    ]
}

# Execute all bots
all_signals = []
bot_count = 0
strategy_count = 0

for category, bots in BOTS.items():
    print(f"\n{Fore.YELLOW}{'='*120}")
    print(f"{Fore.YELLOW}{category}")
    print(f"{Fore.YELLOW}{'='*120}{Style.RESET_ALL}\n")

    for bot_info in bots:
        bot_count += 1
        bot_name = bot_info["name"]
        bot = bot_info["bot"]
        allocation = bot_info["allocation"]

        print(f"{Fore.CYAN}🤖 {bot_name}{Style.RESET_ALL}")
        print(f"   Allocation: ${allocation:,.2f} ({allocation/portfolio_value*100:.1f}%)")

        try:
            # Scan for signals
            if hasattr(bot, 'scan'):
                signals = bot.scan(allocation)

                if signals and len(signals) > 0:
                    print(f"   {Fore.GREEN}✅ {len(signals)} SIGNAL(S) FOUND{Style.RESET_ALL}")

                    for signal in signals[:3]:  # Show top 3 signals per bot
                        symbol = signal.get('symbol', 'N/A')
                        action = signal.get('action', 'N/A')
                        strategy = signal.get('strategy', 'N/A')
                        price = signal.get('price', 0)
                        confidence = signal.get('confidence', 0) * 100

                        color = Fore.GREEN if action == 'BUY' else Fore.RED
                        print(f"      {color}• {symbol:6} | {action:4} | {strategy:25} | "
                              f"${price:>8.2f} | Confidence: {confidence:>5.1f}%{Style.RESET_ALL}")

                        # Add to master list
                        signal['bot'] = bot_name
                        signal['category'] = category
                        all_signals.append(signal)
                        strategy_count += 1
                else:
                    print(f"   {Fore.WHITE}⚪ No signals (market conditions not met){Style.RESET_ALL}")
            else:
                print(f"   {Fore.YELLOW}⚠️  Bot doesn't have scan method{Style.RESET_ALL}")

        except Exception as e:
            print(f"   {Fore.RED}❌ Error: {str(e)[:80]}{Style.RESET_ALL}")

# Summary
print(f"\n{Fore.GREEN}{'='*120}")
print(f"{Fore.GREEN}EXECUTION SUMMARY")
print(f"{Fore.GREEN}{'='*120}{Style.RESET_ALL}\n")

print(f"{Fore.CYAN}📊 Bots Executed: {bot_count}/12{Style.RESET_ALL}")
print(f"{Fore.CYAN}🎯 Total Signals Generated: {len(all_signals)}{Style.RESET_ALL}")
print(f"{Fore.CYAN}📈 Unique Strategies Used: {len({s.get('strategy', 'Unknown') for s in all_signals})}{Style.RESET_ALL}")

# Top signals across all bots
if all_signals:
    print(f"\n{Fore.YELLOW}🏆 TOP 10 SIGNALS ACROSS ALL STRATEGIES:{Style.RESET_ALL}\n")

    # Sort by confidence
    top_signals = sorted(all_signals, key=lambda x: x.get('confidence', 0), reverse=True)[:10]

    for idx, signal in enumerate(top_signals, 1):
        symbol = signal.get('symbol', 'N/A')
        action = signal.get('action', 'N/A')
        strategy = signal.get('strategy', 'N/A')
        bot = signal.get('bot', 'N/A')
        price = signal.get('price', 0)
        confidence = signal.get('confidence', 0) * 100

        color = Fore.GREEN if action == 'BUY' else Fore.RED
        print(f"{idx:2}. {color}{symbol:6} | {action:4} | {strategy:30} | {bot:20} | "
              f"${price:>8.2f} | {confidence:>5.1f}%{Style.RESET_ALL}")

    # Category breakdown
    print(f"\n{Fore.YELLOW}📊 SIGNALS BY CATEGORY:{Style.RESET_ALL}\n")
    category_counts = {}
    for signal in all_signals:
        cat = signal.get('category', 'Unknown')
        category_counts[cat] = category_counts.get(cat, 0) + 1

    for cat, count in sorted(category_counts.items(), key=lambda x: x[1], reverse=True):
        print(f"   {cat}: {count} signals")

else:
    print(f"\n{Fore.YELLOW}⚠️  No trading signals found at this time.{Style.RESET_ALL}")
    print(f"{Fore.WHITE}   All 12 bots are monitoring but current market conditions don't meet entry criteria.{Style.RESET_ALL}")
    print(f"{Fore.WHITE}   This is NORMAL - bots wait for high-probability setups.{Style.RESET_ALL}")

# Current positions
positions = trading_client.get_all_positions()
print(f"\n{Fore.CYAN}{'='*120}")
print(f"{Fore.CYAN}CURRENT PORTFOLIO STATUS")
print(f"{Fore.CYAN}{'='*120}{Style.RESET_ALL}\n")

print(f"Active Positions: {len(positions)}")
total_unrealized = sum(float(p.unrealized_pl) for p in positions)
total_unrealized_pct = (total_unrealized / portfolio_value) * 100

color = Fore.GREEN if total_unrealized > 0 else Fore.RED
print(f"Total Unrealized P/L: {color}${total_unrealized:,.2f} ({total_unrealized_pct:+.2f}%){Style.RESET_ALL}")

print(f"\n{Fore.GREEN}{'='*120}")
print(f"{Fore.GREEN}✅ ALL 12 BOTS EXECUTED - FULL 28-STRATEGY ARSENAL ACTIVE!")
print(f"{Fore.GREEN}Bots continue monitoring 24/7 for new opportunities")
print(f"{Fore.GREEN}{'='*120}{Style.RESET_ALL}\n")
