"""
ALPACA BOT SQUAD - MAIN ORCHESTRATOR
Dynasty Mode: All Bots Maximum Power
"""

import os
import sys
from datetime import datetime
from pathlib import Path

from dotenv import load_dotenv

# Add parent directory to path
sys.path.insert(0, str(Path(__file__).parent.parent))
sys.path.insert(0, str(Path(__file__).parent.parent / 'src'))

import argparse

from alpaca.trading.client import TradingClient

load_dotenv()

# Import all bots
from .bots.breakout_scalper import BreakoutScalper
from .bots.dividend_defensive import DividendDefensive
from .bots.mean_reversion import MeanReversion
from .bots.pairs_trader import PairsTrader
from .bots.trend_rider import TrendRider
from .bots.volatility_momentum import VolatilityMomentum


class BotSquadCommander:
    """Master controller for the Bot Squad"""

    def __init__(self, mode="balanced"):
        self.mode = mode
        self.api_key = os.getenv("ALPACA_PAPER_API_KEY")
        self.api_secret = os.getenv("ALPACA_PAPER_API_SECRET")
        self.client = TradingClient(self.api_key, self.api_secret, paper=True)

        # Initialize all bots
        self.bots = {
            'breakout_scalper': BreakoutScalper(self.client),
            'dividend_defensive': DividendDefensive(self.client),
            'mean_reversion': MeanReversion(self.client),
            'pairs_trader': PairsTrader(self.client),
            'trend_rider': TrendRider(self.client),
            'volatility_momentum': VolatilityMomentum(self.client)
        }

        # Allocations by mode
        self.allocations = self._get_allocations()

    def _get_allocations(self):
        """Get capital allocation based on mode"""
        allocations = {
            'conservative': {
                'dividend_defensive': 0.40,
                'mean_reversion': 0.30,
                'pairs_trader': 0.20,
                'trend_rider': 0.10,
                'breakout_scalper': 0.00,
                'volatility_momentum': 0.00
            },
            'balanced': {
                'dividend_defensive': 0.25,
                'mean_reversion': 0.20,
                'pairs_trader': 0.15,
                'trend_rider': 0.20,
                'breakout_scalper': 0.10,
                'volatility_momentum': 0.10
            },
            'aggressive': {
                'dividend_defensive': 0.10,
                'mean_reversion': 0.15,
                'pairs_trader': 0.10,
                'trend_rider': 0.30,
                'breakout_scalper': 0.20,
                'volatility_momentum': 0.15
            },
            'dynasty': {
                'dividend_defensive': 0.20,
                'mean_reversion': 0.15,
                'pairs_trader': 0.15,
                'trend_rider': 0.20,
                'breakout_scalper': 0.15,
                'volatility_momentum': 0.15
            }
        }
        return allocations.get(self.mode, allocations['balanced'])

    def deploy_squad(self):
        """Deploy all bots with their allocations"""
        print("\n" + "="*80)
        print(f"{'🤖 ALPACA BOT SQUAD DEPLOYMENT 🤖':^80}")
        print(f"{'Mode: ' + self.mode.upper():^80}")
        print(f"{datetime.now().strftime('%Y-%m-%d %H:%M:%S'):^80}")
        print("="*80)

        # Get account info
        account = self.client.get_account()
        total_capital = float(account.portfolio_value)

        print(f"\n💰 Total Capital: ${total_capital:,.2f}")
        print(f"\n📊 Bot Allocations ({self.mode.upper()}):")

        results = {}
        for bot_name, allocation in self.allocations.items():
            if allocation > 0:
                capital = total_capital * allocation
                print(f"\n🤖 {bot_name.replace('_', ' ').title()}")
                print(f"   Allocation: {allocation*100:.1f}% (${capital:,.2f})")

                try:
                    bot = self.bots[bot_name]
                    signals = bot.scan(capital)
                    results[bot_name] = {
                        'capital': capital,
                        'signals': signals,
                        'status': 'active'
                    }

                    if signals:
                        print(f"   ✓ Found {len(signals)} signal(s)")
                        for signal in signals[:3]:  # Show top 3
                            print(f"      • {signal['symbol']}: {signal['action']} "
                                  f"(confidence: {signal.get('confidence', 0)*100:.0f}%)")
                    else:
                        print("   ○ No signals at this time")

                except Exception as e:
                    print(f"   ✗ Error: {e}")
                    results[bot_name] = {'status': 'error', 'error': str(e)}

        print("\n" + "="*80)
        print(f"{'✓ BOT SQUAD DEPLOYED':^80}")
        print("="*80 + "\n")

        return results

    def status_report(self):
        """Generate status report for all bots"""
        print("\n" + "="*80)
        print(f"{'📊 BOT SQUAD STATUS REPORT 📊':^80}")
        print("="*80)

        for bot_name, bot in self.bots.items():
            allocation = self.allocations.get(bot_name, 0)
            status = "🟢 ACTIVE" if allocation > 0 else "⚪ STANDBY"
            print(f"\n{bot_name.replace('_', ' ').title():30} {status}")
            print(f"   Allocation: {allocation*100:5.1f}%")

            try:
                stats = bot.get_stats()
                if stats:
                    print(f"   Trades: {stats.get('trades', 0)}")
                    print(f"   Win Rate: {stats.get('win_rate', 0)*100:.1f}%")
                    print(f"   P&L: ${stats.get('pnl', 0):+,.2f}")
            except:
                pass

        print("\n" + "="*80 + "\n")


def main():
    parser = argparse.ArgumentParser(description='Alpaca Bot Squad Commander')
    parser.add_argument('--mode', choices=['conservative', 'balanced', 'aggressive', 'dynasty'],
                       default='balanced', help='Deployment mode')
    parser.add_argument('--bot', type=str, help='Run specific bot only')
    parser.add_argument('--status', action='store_true', help='Show status report')

    args = parser.parse_args()

    commander = BotSquadCommander(mode=args.mode)

    if args.status:
        commander.status_report()
    else:
        commander.deploy_squad()


if __name__ == "__main__":
    main()
