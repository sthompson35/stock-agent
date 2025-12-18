"""
Real-Time Trading Configuration
Optimized settings for live market performance
"""

# ============================================================================
# REAL-TIME PERFORMANCE SETTINGS
# ============================================================================

# Update intervals (in seconds) - optimized for real-time trading
REALTIME_UPDATE_INTERVALS = {
    'ultra_fast': 5,      # 5 seconds - for scalping/day trading
    'fast': 15,           # 15 seconds - for active trading
    'normal': 60,         # 1 minute - balanced approach
    'moderate': 300,      # 5 minutes - swing trading
    'slow': 900,          # 15 minutes - position trading
}

# Default real-time settings
DEFAULT_REALTIME_INTERVAL = REALTIME_UPDATE_INTERVALS['normal']

# Bot-specific intervals for optimal performance
BOT_SPECIFIC_INTERVALS = {
    'scalper': REALTIME_UPDATE_INTERVALS['ultra_fast'],
    'momentum': REALTIME_UPDATE_INTERVALS['fast'],
    'rsi': REALTIME_UPDATE_INTERVALS['fast'],
    'macd': REALTIME_UPDATE_INTERVALS['normal'],
    'mean_reversion': REALTIME_UPDATE_INTERVALS['normal'],
    'breakout': REALTIME_UPDATE_INTERVALS['fast'],
    'dividend': REALTIME_UPDATE_INTERVALS['slow'],
    'value': REALTIME_UPDATE_INTERVALS['slow'],
}

# ============================================================================
# MARKET DATA REFRESH RATES
# ============================================================================

# How often to refresh market data
MARKET_DATA_REFRESH_RATE = 60  # seconds

# Price quote refresh (real-time quotes)
PRICE_QUOTE_REFRESH = 5  # seconds for active monitoring

# Position monitoring
POSITION_CHECK_INTERVAL = 30  # seconds

# Account balance refresh
ACCOUNT_REFRESH_INTERVAL = 60  # seconds

# ============================================================================
# EXECUTION SETTINGS
# ============================================================================

# Order execution timeout
ORDER_EXECUTION_TIMEOUT = 30  # seconds

# Max retries for failed orders
MAX_ORDER_RETRIES = 3

# Delay between retry attempts
RETRY_DELAY = 5  # seconds

# Order confirmation check interval
ORDER_CONFIRMATION_INTERVAL = 2  # seconds

# ============================================================================
# RISK MANAGEMENT REAL-TIME SETTINGS
# ============================================================================

# How often to check risk limits
RISK_CHECK_INTERVAL = 60  # seconds

# Stop-loss monitoring frequency
STOP_LOSS_CHECK_INTERVAL = 15  # seconds

# Portfolio rebalancing check
REBALANCE_CHECK_INTERVAL = 3600  # 1 hour

# ============================================================================
# DATA CACHING AND OPTIMIZATION
# ============================================================================

# Cache expiration times (seconds)
CACHE_EXPIRATION = {
    'price_data': 30,        # Recent prices
    'indicators': 60,        # Technical indicators
    'fundamentals': 3600,    # Fundamental data
    'news': 300,             # News sentiment
    'account': 30,           # Account information
}

# Maximum cache size (number of symbols)
MAX_CACHE_SIZE = 100

# Enable aggressive caching for performance
AGGRESSIVE_CACHING = True

# ============================================================================
# CONNECTION AND API SETTINGS
# ============================================================================

# API request timeout
API_TIMEOUT = 15  # seconds

# Connection pool size for concurrent requests
CONNECTION_POOL_SIZE = 10

# Max concurrent API requests
MAX_CONCURRENT_REQUESTS = 5

# Rate limiting delays (to avoid API throttling)
API_RATE_LIMIT_DELAY = 0.1  # seconds between requests

# ============================================================================
# LOGGING AND MONITORING
# ============================================================================

# Log level for real-time operation
REALTIME_LOG_LEVEL = 'INFO'  # Use 'DEBUG' for troubleshooting

# Performance metrics collection interval
METRICS_COLLECTION_INTERVAL = 300  # 5 minutes

# Alert check frequency
ALERT_CHECK_INTERVAL = 60  # seconds

# ============================================================================
# MARKET HOURS OPTIMIZATION
# ============================================================================

# Different update intervals for market hours vs off-hours
MARKET_HOURS_INTERVAL = 60      # More frequent during market hours
OFF_HOURS_INTERVAL = 300        # Less frequent when market is closed

# Pre-market and after-hours intervals
EXTENDED_HOURS_INTERVAL = 120   # 2 minutes

# ============================================================================
# STRATEGY-SPECIFIC OPTIMIZATIONS
# ============================================================================

# Momentum strategy real-time settings
MOMENTUM_REALTIME = {
    'update_interval': 15,
    'lookback_period': 20,
    'data_points_required': 50,
}

# Mean reversion real-time settings
MEAN_REVERSION_REALTIME = {
    'update_interval': 60,
    'lookback_period': 20,
    'data_points_required': 30,
}

# RSI real-time settings
RSI_REALTIME = {
    'update_interval': 30,
    'rsi_period': 14,
    'data_points_required': 30,
}

# MACD real-time settings
MACD_REALTIME = {
    'update_interval': 60,
    'fast_period': 12,
    'slow_period': 26,
    'signal_period': 9,
    'data_points_required': 50,
}

# Scalping real-time settings (most aggressive)
SCALPING_REALTIME = {
    'update_interval': 5,
    'quick_profit_target': 0.005,  # 0.5%
    'stop_loss': 0.003,            # 0.3%
    'max_hold_time': 300,          # 5 minutes
}

# ============================================================================
# PERFORMANCE TUNING
# ============================================================================

# Enable parallel processing for multiple symbols
ENABLE_PARALLEL_PROCESSING = True

# Number of worker threads
WORKER_THREADS = 4

# Batch size for processing multiple symbols
BATCH_SIZE = 10

# Enable async operations where possible
ENABLE_ASYNC_OPERATIONS = True

# ============================================================================
# EMERGENCY CONTROLS
# ============================================================================

# Circuit breaker settings for extreme volatility
CIRCUIT_BREAKER_THRESHOLD = 0.05  # 5% portfolio drawdown
CIRCUIT_BREAKER_COOLDOWN = 300    # 5 minutes

# Maximum daily loss limit
MAX_DAILY_LOSS_PCT = 0.03  # 3%

# Auto-pause trading on errors
AUTO_PAUSE_ON_ERROR = True
ERROR_PAUSE_DURATION = 60  # seconds

# ============================================================================
# HELPER FUNCTIONS
# ============================================================================

def get_optimal_interval(bot_type: str, market_open: bool = True) -> int:
    """
    Get optimal update interval for bot type and market conditions

    Args:
        bot_type: Type of trading bot
        market_open: Whether market is currently open

    Returns:
        Optimal update interval in seconds
    """
    base_interval = BOT_SPECIFIC_INTERVALS.get(bot_type, DEFAULT_REALTIME_INTERVAL)

    if not market_open:
        # Use longer intervals when market is closed
        return max(base_interval, OFF_HOURS_INTERVAL)

    return base_interval


def is_high_frequency_bot(bot_type: str) -> bool:
    """Check if bot requires high-frequency updates"""
    high_freq_bots = ['scalper', 'momentum', 'rsi', 'breakout']
    return bot_type.lower() in high_freq_bots


def get_cache_ttl(data_type: str) -> int:
    """Get cache time-to-live for data type"""
    return CACHE_EXPIRATION.get(data_type, 60)
