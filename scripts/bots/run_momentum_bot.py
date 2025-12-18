#!/usr/bin/env python3
"""
Run Momentum Trading Bot

Simple script to launch the momentum trading bot.
"""

import sys
from pathlib import Path

# Add src to path
root_path = Path(__file__).parent.parent.parent
sys.path.insert(0, str(root_path))
sys.path.insert(0, str(root_path / 'src'))

from agent.bots.momentum_bot import MomentumBot

from config.logging_config import setup_logging


def main():
    # Setup logging
    setup_logging(level='INFO')

    # Define symbols to trade
    symbols = [
        "AAPL",  # Apple
        "MSFT",  # Microsoft
        "GOOGL", # Google
        "NVDA",  # NVIDIA
        "TSLA",  # Tesla
        "AMD",   # AMD
        "META",  # Meta
        "AMZN"   # Amazon
    ]

    print("="*60)
    print("MOMENTUM TRADING BOT")
    print("="*60)
    print(f"Symbols: {', '.join(symbols)}")
    print("Strategy: Price momentum with moving average confirmation")
    print("Max Position Size: $1000 per trade")
    print("Stop Loss: 3% | Take Profit: 6%")
    print("="*60)
    print()

    # Create and start bot
    bot = MomentumBot(
        symbols=symbols,
        lookback_period=20,      # 20-day momentum
        roc_threshold=2.0,       # 2% rate of change minimum
        ma_period=50,            # 50-day moving average
        max_position_size=1000.0,
        stop_loss_pct=0.03,      # 3% stop loss
        take_profit_pct=0.06,    # 6% take profit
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
