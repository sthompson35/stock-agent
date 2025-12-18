"""
Trading Bots Package

This package contains specialized trading bots with different strategies.
"""

from .macd_bot import MACDBot
from .mean_reversion_bot import MeanReversionBot
from .momentum_bot import MomentumBot
from .multi_strategy_bot import MultiStrategyBot
from .rsi_bot import RSIBot

__all__ = [
    'MomentumBot',
    'MeanReversionBot',
    'RSIBot',
    'MACDBot',
    'MultiStrategyBot'
]
