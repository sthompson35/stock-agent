"""Configuration package for Stock Agent"""

from .logging_config import get_logger, setup_logging
from .realtime_config import (
    BOT_SPECIFIC_INTERVALS,
    DEFAULT_REALTIME_INTERVAL,
    get_optimal_interval,
    is_high_frequency_bot,
)
from .settings import *

__all__ = [
    'get_logger',
    'setup_logging',
    'LOG_LEVEL',
    'LOG_FILE',
    'API_KEY',
    'API_SECRET',
    'BASE_URL',
    'DEFAULT_REALTIME_INTERVAL',
    'BOT_SPECIFIC_INTERVALS',
    'get_optimal_interval',
    'is_high_frequency_bot',
]
