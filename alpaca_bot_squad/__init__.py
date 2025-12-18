"""
Alpaca Bot Squad - Dynasty Mode Trading System
Multi-strategy bot deployment for maximum market coverage
"""

from . import bot_config
from .main import BotSquadCommander

__version__ = '1.0.0'
__all__ = ['BotSquadCommander', 'bot_config']
