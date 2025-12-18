#!/usr/bin/env python3
"""
Run MACD Trading Bot

Simple script to launch the MACD crossover bot.
"""

import sys
from pathlib import Path

# Add src to path
root_path = Path(__file__).parent.parent.parent
sys.path.insert(0, str(root_path))
sys.path.insert(0, str(root_path / 'src'))

from agent.bots.macd_bot import MACDBot

from config.logging_config import setup_logging


def main():
    # Setup logging
    setup_logging(level='INFO')

    # Define symbols to trade
    symbols = [
        "AAPL",  # Apple
        "MSFT",  # Microsoft
        "GOOGL", # Google
        "AMZN",  # Amazon
        "META",  # Meta
        "NVDA",  # NVIDIA
        "TSLA"   # Tesla
    ]

    print("="*60)
    print("MACD CROSSOVER TRADING BOT")
    print("="*60)
    print(f"Symbols: {', '.join(symbols)}")
    print("Strategy: MACD crossovers with histogram and trend filter")
    print("Max Position Size: $2000 per trade")
    print("Stop Loss: 4% | Take Profit: 8%")
    print("="*60)
    print()

    # Create and start bot
    bot = MACDBot(
        symbols=symbols,
        fast_period=12,          # 12-day fast EMA
        slow_period=26,          # 26-day slow EMA
        signal_period=9,         # 9-day signal line
        use_histogram=True,      # Use histogram for confirmation
        trend_filter=True,       # Filter by 200-day MA trend
        max_position_size=2000.0,
        stop_loss_pct=0.04,      # 4% stop loss
        take_profit_pct=0.08,    # 8% take profit
        update_interval=300      # Check every 5 minutes
    )

    try:
        bot.start()
    except KeyboardInterrupt:
        print("\nBot stopped by user")
    except Exception as e:
        print(f"\nError: {e}")

if __name__ == "__main__":
    main()
