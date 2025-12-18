#!/usr/bin/env python3
"""
Unified Trading System Deployment
- Stocks/ETFs/Options: Monday-Friday, 9:30 AM - 4:00 PM ET
- Crypto: 24/7/365
"""

import os
import sys
import time
from pathlib import Path

from dotenv import load_dotenv

sys.path.insert(0, str(Path(__file__).parent))
sys.path.insert(0, str(Path(__file__).parent / 'alpaca_bot_squad'))

load_dotenv()

from alpaca.trading.client import TradingClient

# Import all bots
from alpaca_bot_squad.bots.breakout_scalper import BreakoutScalper
from alpaca_bot_squad.bots.crypto_trader import CryptoBot
from alpaca_bot_squad.bots.dividend_defensive import DividendDefensive
from alpaca_bot_squad.bots.mean_reversion import MeanReversion
from alpaca_bot_squad.bots.pairs_trader import PairsTrader
from alpaca_bot_squad.bots.trend_rider import TrendRider
from alpaca_bot_squad.bots.volatility_momentum import VolatilityMomentum
from market_schedule import MarketSchedule


class UnifiedTradingSystem:
    """Manages both stock trading (M-F) and crypto trading (24/7)"""

    def __init__(self, mode='balanced'):
        self.mode = mode
        self.schedule = MarketSchedule()

        # Initialize Alpaca client
        self.client = TradingClient(
            os.getenv('ALPACA_PAPER_API_KEY'),
            os.getenv('ALPACA_PAPER_API_SECRET'),
            paper=True
        )

        # Get account info
        self.account = self.client.get_account()
        self.total_capital = float(self.account.buying_power)

        # Initialize bots
        self._init_stock_bots()
        self._init_crypto_bot()

        # Capital allocation
        self.crypto_allocation = 0.20  # 20% to crypto
        self.stock_allocation = 0.80   # 80% to stocks

    def _init_stock_bots(self):
        """Initialize stock/ETF/options bots (Monday-Friday)"""
        self.stock_bots = {
            'Breakout Scalper': BreakoutScalper(self.client),
            'Mean Reversion': MeanReversion(self.client),
            'Dividend Defensive': DividendDefensive(self.client),
            'Trend Rider': TrendRider(self.client),
            'Pairs Trader': PairsTrader(self.client),
            'Volatility Momentum': VolatilityMomentum(self.client),
        }

    def _init_crypto_bot(self):
        """Initialize crypto bot (24/7)"""
        self.crypto_bot = CryptoBot(self.client)

    def run_scan(self):
        """Run appropriate scans based on market schedule"""
        print("\n" + "="*70)
        print("🚀 UNIFIED TRADING SYSTEM")
        print("="*70)

        status = self.schedule.get_asset_trading_status()

        print(f"Time: {status['timestamp']}")
        print(f"Day: {status['day_of_week']}")
        print(f"Total Capital: ${self.total_capital:,.2f}")
        print(f"Mode: {self.mode.upper()}")
        print("="*70)

        all_signals = []

        # CRYPTO TRADING (Always active)
        crypto_capital = self.total_capital * self.crypto_allocation
        print(f"\n💰 CRYPTO ALLOCATION: ${crypto_capital:,.2f} (24/7)")
        print(f"Status: {status['crypto']['status']}")

        crypto_signals = self.crypto_bot.scan(crypto_capital)
        all_signals.extend([{'type': 'crypto', 'signal': s} for s in crypto_signals])

        # STOCK TRADING (Monday-Friday, market hours)
        stock_capital = self.total_capital * self.stock_allocation
        print(f"\n📈 STOCK ALLOCATION: ${stock_capital:,.2f} (Mon-Fri)")
        print(f"Status: {status['stocks']['status']}")

        if self.schedule.is_stock_market_hours():
            print("\n🟢 MARKET IS OPEN - Running all stock bots...")

            capital_per_bot = stock_capital / len(self.stock_bots)

            for bot_name, bot in self.stock_bots.items():
                print(f"\n{'='*70}")
                print(f"Running: {bot_name}")
                signals = bot.scan(capital_per_bot)
                all_signals.extend([{'type': 'stock', 'bot': bot_name, 'signal': s}
                                   for s in signals])
        else:
            print("\n🔴 MARKET IS CLOSED")
            print(f"   {self.schedule.time_until_market_open()}")
            print("   Stock bots will activate at market open")

        # Summary
        print(f"\n{'='*70}")
        print("📊 SCAN SUMMARY")
        print(f"{'='*70}")

        crypto_count = len([s for s in all_signals if s['type'] == 'crypto'])
        stock_count = len([s for s in all_signals if s['type'] == 'stock'])

        print(f"Total Signals: {len(all_signals)}")
        print(f"  Crypto Signals: {crypto_count} (24/7 trading)")
        print(f"  Stock Signals: {stock_count} (Market hours only)")

        print(f"\n{'='*70}")
        print("⏰ TRADING WINDOWS")
        print(f"{'='*70}")
        print("Crypto: ACTIVE NOW (trades 24/7)")

        if self.schedule.is_stock_market_hours():
            print("Stocks: ACTIVE NOW (market open)")
        else:
            print(f"Stocks: WAITING ({self.schedule.time_until_market_open()})")

        print("="*70 + "\n")

        return all_signals

    def continuous_operation(self, interval_minutes=5):
        """Run continuous trading (crypto 24/7, stocks M-F)"""
        print("\n" + "="*70)
        print("🔄 CONTINUOUS TRADING MODE ACTIVATED")
        print("="*70)
        print("Crypto: Running 24/7")
        print("Stocks: Running Monday-Friday, 9:30 AM - 4:00 PM ET")
        print(f"Scan Interval: Every {interval_minutes} minute(s)")
        print("="*70 + "\n")

        iteration = 0

        try:
            while True:
                iteration += 1

                print(f"\n{'='*70}")
                print(f"🔄 Iteration #{iteration}")
                print(f"{'='*70}")

                # Run scan
                self.run_scan()

                # Wait for next iteration
                print(f"\n⏳ Waiting {interval_minutes} minute(s) until next scan...")
                time.sleep(interval_minutes * 60)

        except KeyboardInterrupt:
            print("\n\n" + "="*70)
            print("🛑 TRADING STOPPED BY USER")
            print("="*70)
            print(f"Total iterations: {iteration}")
            print("="*70 + "\n")


def main():
    """Main entry point"""
    import argparse

    parser = argparse.ArgumentParser(description='Unified Trading System')
    parser.add_argument('--mode', choices=['conservative', 'balanced', 'aggressive', 'dynasty'],
                       default='balanced', help='Trading mode')
    parser.add_argument('--continuous', action='store_true',
                       help='Run in continuous mode (24/7 for crypto, M-F for stocks)')
    parser.add_argument('--interval', type=int, default=5,
                       help='Scan interval in minutes for continuous mode')

    args = parser.parse_args()

    # Initialize system
    system = UnifiedTradingSystem(mode=args.mode)

    if args.continuous:
        # Run continuously
        system.continuous_operation(interval_minutes=args.interval)
    else:
        # Single scan
        signals = system.run_scan()

        print(f"\n✅ Scan complete: {len(signals)} total signals generated")
        print("="*70 + "\n")


if __name__ == "__main__":
    main()
