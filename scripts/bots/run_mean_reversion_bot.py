#!/usr/bin/env python3
"""
Run Mean Reversion Trading Bot

Simple script to launch the mean reversion bot.
"""

import sys
from pathlib import Path

# Add src to path
root_path = Path(__file__).parent.parent.parent
sys.path.insert(0, str(root_path))
sys.path.insert(0, str(root_path / 'src'))

from agent.bots.mean_reversion_bot import MeanReversionBot

from config.logging_config import setup_logging


def main():
    # Setup logging
    setup_logging(level='INFO')

    # Define symbols to trade (ETFs work well for mean reversion)
    symbols = [
        "SPY",   # S&P 500 ETF
        "QQQ",   # NASDAQ ETF
        "DIA",   # Dow Jones ETF
        "IWM",   # Russell 2000 ETF
        "AAPL",  # Apple
        "MSFT"   # Microsoft
    ]

    print("="*60)
    print("MEAN REVERSION TRADING BOT")
    print("="*60)
    print(f"Symbols: {', '.join(symbols)}")
    print("Strategy: Bollinger Bands + RSI oversold/overbought")
    print("Max Position Size: $2000 per trade")
    print("Stop Loss: 4% | Take Profit: 5%")
    print("="*60)
    print()

    # Create and start bot
    bot = MeanReversionBot(
        symbols=symbols,
        bb_period=20,            # 20-day Bollinger Bands
        bb_std=2.0,              # 2 standard deviations
        rsi_period=14,           # 14-day RSI
        rsi_oversold=30,         # Oversold below 30
        rsi_overbought=70,       # Overbought above 70
        max_position_size=2000.0,
        stop_loss_pct=0.04,      # 4% stop loss
        take_profit_pct=0.05,    # 5% take profit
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
