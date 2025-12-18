#!/usr/bin/env python3
"""
Run RSI Trading Bot

Simple script to launch the RSI-based trading bot.
"""

import sys
from pathlib import Path

# Add src to path
root_path = Path(__file__).parent.parent.parent
sys.path.insert(0, str(root_path))
sys.path.insert(0, str(root_path / 'src'))

from agent.bots.rsi_bot import RSIBot

from config.logging_config import setup_logging


def main():
    # Setup logging
    setup_logging(level='INFO')

    # Define symbols to trade
    symbols = [
        "AAPL",  # Apple
        "MSFT",  # Microsoft
        "NVDA",  # NVIDIA
        "AMD",   # AMD
        "TSLA",  # Tesla
        "META",  # Meta
        "GOOGL"  # Google
    ]

    print("="*60)
    print("RSI TRADING BOT")
    print("="*60)
    print(f"Symbols: {', '.join(symbols)}")
    print("Strategy: RSI oversold/overbought with divergence detection")
    print("Max Position Size: $1500 per trade")
    print("Stop Loss: 5% | Take Profit: 8%")
    print("="*60)
    print()

    # Create and start bot
    bot = RSIBot(
        symbols=symbols,
        rsi_period=14,           # 14-day RSI
        rsi_oversold=30,         # Buy below 30
        rsi_overbought=70,       # Sell above 70
        use_divergence=True,     # Use divergence detection
        max_position_size=1500.0,
        stop_loss_pct=0.05,      # 5% stop loss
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
