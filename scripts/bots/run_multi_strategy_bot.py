#!/usr/bin/env python3
"""
Run Multi-Strategy Trading Bot

Launches all trading strategies in parallel with intelligent allocation.
"""

import sys
from pathlib import Path

# Add src to path
root_path = Path(__file__).parent.parent.parent
sys.path.insert(0, str(root_path))
sys.path.insert(0, str(root_path / 'src'))

from agent.bots.multi_strategy_bot import MultiStrategyBot

from config.logging_config import setup_logging


def main():
    # Setup logging
    setup_logging(level='INFO')

    # Define symbols to trade
    symbols = [
        # Large cap tech
        "AAPL", "MSFT", "GOOGL", "AMZN", "META",
        # Semiconductors
        "NVDA", "AMD", "INTC",
        # Electric vehicles
        "TSLA",
        # ETFs
        "SPY", "QQQ", "DIA", "IWM"
    ]

    print("="*60)
    print("MULTI-STRATEGY TRADING BOT")
    print("="*60)
    print(f"Total Symbols: {len(symbols)}")
    print(f"Symbols: {', '.join(symbols)}")
    print()
    print("Active Strategies:")
    print("  1. Momentum - Price trends and moving averages")
    print("  2. Mean Reversion - Bollinger Bands + RSI")
    print("  3. RSI - Oversold/overbought with divergence")
    print("  4. MACD - Crossovers with trend confirmation")
    print()
    print("Total Capital: $10,000")
    print("Dynamic Allocation: Rebalances every hour based on performance")
    print("="*60)
    print()

    # Create and start multi-strategy bot
    bot = MultiStrategyBot(
        symbols=symbols,
        total_capital=10000.0,    # Total capital to allocate
        enable_momentum=True,
        enable_mean_reversion=True,
        enable_rsi=True,
        enable_macd=True,
        rebalance_interval=3600   # Rebalance every hour
    )

    try:
        bot.start()
    except KeyboardInterrupt:
        print("\nBot stopped by user")
    except Exception as e:
        print(f"\nError: {e}")

if __name__ == "__main__":
    main()
