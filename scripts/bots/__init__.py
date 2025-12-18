"""
Bot Runner Scripts

Quick-start scripts for launching trading bots.
"""

from pathlib import Path

SCRIPTS_DIR = Path(__file__).parent

print("""
Available Trading Bots:
=======================

1. Momentum Bot (run_momentum_bot.py)
   - Trades based on price momentum and moving averages
   - Best for trending markets

2. Mean Reversion Bot (run_mean_reversion_bot.py)
   - Trades oversold/overbought conditions
   - Best for ranging markets

3. RSI Bot (run_rsi_bot.py)
   - Pure RSI strategy with divergence detection
   - Best for identifying reversals

4. MACD Bot (run_macd_bot.py)
   - MACD crossover strategy with trend filter
   - Best for catching momentum shifts

5. Multi-Strategy Bot (run_multi_strategy_bot.py)
   - Runs all strategies in parallel
   - Automatically allocates capital based on performance

Usage:
------
python scripts/bots/run_momentum_bot.py
python scripts/bots/run_multi_strategy_bot.py

Or on Windows:
python scripts\\bots\\run_momentum_bot.py
""")
