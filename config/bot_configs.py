"""
Trading Bot Configuration Templates

Pre-configured bot settings for different trading styles and markets.
Copy and customize these for your needs.
"""

# ============================================================================
# CONSERVATIVE TRADING
# ============================================================================

CONSERVATIVE_MULTI_STRATEGY = {
    "symbols": ["SPY", "QQQ", "DIA", "IWM"],  # Only ETFs
    "total_capital": 5000.0,
    "enable_momentum": False,
    "enable_mean_reversion": True,
    "enable_rsi": True,
    "enable_macd": False,
    "rebalance_interval": 7200  # 2 hours
}

CONSERVATIVE_MEAN_REVERSION = {
    "symbols": ["SPY", "QQQ", "DIA"],
    "bb_period": 20,
    "bb_std": 2.5,  # Wider bands
    "rsi_oversold": 25,  # More oversold
    "rsi_overbought": 75,  # More overbought
    "max_position_size": 1000.0,
    "stop_loss_pct": 0.03,
    "take_profit_pct": 0.04,
    "update_interval": 600  # 10 minutes
}

# ============================================================================
# MODERATE TRADING (Recommended for most users)
# ============================================================================

MODERATE_MULTI_STRATEGY = {
    "symbols": [
        "AAPL", "MSFT", "GOOGL", "AMZN", "META",
        "SPY", "QQQ"
    ],
    "total_capital": 10000.0,
    "enable_momentum": True,
    "enable_mean_reversion": True,
    "enable_rsi": True,
    "enable_macd": True,
    "rebalance_interval": 3600  # 1 hour
}

MODERATE_MOMENTUM = {
    "symbols": ["AAPL", "MSFT", "GOOGL", "NVDA", "AMD"],
    "lookback_period": 20,
    "roc_threshold": 2.0,
    "ma_period": 50,
    "max_position_size": 1500.0,
    "stop_loss_pct": 0.03,
    "take_profit_pct": 0.06,
    "update_interval": 300
}

MODERATE_RSI = {
    "symbols": ["AAPL", "MSFT", "NVDA", "AMD", "TSLA"],
    "rsi_period": 14,
    "rsi_oversold": 30,
    "rsi_overbought": 70,
    "use_divergence": True,
    "max_position_size": 1500.0,
    "stop_loss_pct": 0.05,
    "take_profit_pct": 0.08,
    "update_interval": 300
}

# ============================================================================
# AGGRESSIVE TRADING (Higher risk/reward)
# ============================================================================

AGGRESSIVE_MULTI_STRATEGY = {
    "symbols": [
        "TSLA", "NVDA", "AMD", "COIN", "MSTR",
        "PLTR", "SHOP", "SQ"
    ],
    "total_capital": 20000.0,
    "enable_momentum": True,
    "enable_mean_reversion": False,  # Less effective on volatile stocks
    "enable_rsi": True,
    "enable_macd": True,
    "rebalance_interval": 1800  # 30 minutes
}

AGGRESSIVE_MOMENTUM = {
    "symbols": ["TSLA", "NVDA", "AMD", "MSTR", "COIN"],
    "lookback_period": 10,  # Shorter = more reactive
    "roc_threshold": 3.0,  # Higher threshold
    "ma_period": 20,  # Shorter MA
    "max_position_size": 3000.0,
    "stop_loss_pct": 0.06,
    "take_profit_pct": 0.12,
    "update_interval": 180  # 3 minutes
}

AGGRESSIVE_MACD = {
    "symbols": ["TSLA", "NVDA", "AMD", "PLTR", "SHOP"],
    "fast_period": 8,  # Faster than standard 12
    "slow_period": 21,  # Faster than standard 26
    "signal_period": 5,  # Faster signals
    "use_histogram": True,
    "trend_filter": False,  # Allow counter-trend trades
    "max_position_size": 3000.0,
    "stop_loss_pct": 0.06,
    "take_profit_pct": 0.15,
    "update_interval": 180
}

# ============================================================================
# SECTOR-SPECIFIC STRATEGIES
# ============================================================================

TECH_SECTOR = {
    "name": "Tech Momentum",
    "bot_type": "momentum",
    "symbols": ["AAPL", "MSFT", "GOOGL", "META", "NVDA", "AMD", "INTC"],
    "lookback_period": 20,
    "roc_threshold": 2.5,
    "ma_period": 50,
    "max_position_size": 2000.0,
    "stop_loss_pct": 0.04,
    "take_profit_pct": 0.08
}

ENERGY_SECTOR = {
    "name": "Energy Mean Reversion",
    "bot_type": "mean_reversion",
    "symbols": ["XOM", "CVX", "COP", "SLB", "ET", "OXY"],
    "bb_period": 20,
    "bb_std": 2.0,
    "rsi_oversold": 30,
    "rsi_overbought": 70,
    "max_position_size": 1500.0,
    "stop_loss_pct": 0.05,
    "take_profit_pct": 0.07
}

FINANCE_SECTOR = {
    "name": "Finance MACD",
    "bot_type": "macd",
    "symbols": ["JPM", "BAC", "WFC", "GS", "MS", "C"],
    "fast_period": 12,
    "slow_period": 26,
    "signal_period": 9,
    "use_histogram": True,
    "trend_filter": True,
    "max_position_size": 2000.0,
    "stop_loss_pct": 0.04,
    "take_profit_pct": 0.08
}

# ============================================================================
# MARKET CAP STRATEGIES
# ============================================================================

LARGE_CAP = {
    "name": "Large Cap Mean Reversion",
    "symbols": ["AAPL", "MSFT", "GOOGL", "AMZN", "META", "BRK.B", "JNJ", "V"],
    "bot_type": "mean_reversion",
    "bb_period": 20,
    "bb_std": 2.0,
    "max_position_size": 3000.0,
    "stop_loss_pct": 0.03,
    "take_profit_pct": 0.05
}

SMALL_CAP = {
    "name": "Small Cap Momentum",
    "symbols": ["IWM"],  # Russell 2000 ETF
    "bot_type": "momentum",
    "lookback_period": 15,
    "roc_threshold": 2.5,
    "ma_period": 30,
    "max_position_size": 1000.0,
    "stop_loss_pct": 0.06,
    "take_profit_pct": 0.10
}

# ============================================================================
# TIME-BASED STRATEGIES
# ============================================================================

INTRADAY_SCALPING = {
    "name": "Intraday Scalper",
    "symbols": ["SPY", "QQQ", "TQQQ"],
    "bot_type": "momentum",
    "lookback_period": 5,
    "roc_threshold": 1.0,
    "ma_period": 10,
    "max_position_size": 2000.0,
    "stop_loss_pct": 0.01,  # Tight stops
    "take_profit_pct": 0.02,  # Small profits
    "update_interval": 60  # 1 minute updates
}

SWING_TRADING = {
    "name": "Swing Trader",
    "symbols": ["AAPL", "MSFT", "NVDA", "AMD", "TSLA"],
    "bot_type": "macd",
    "fast_period": 12,
    "slow_period": 26,
    "signal_period": 9,
    "max_position_size": 2500.0,
    "stop_loss_pct": 0.05,
    "take_profit_pct": 0.10,
    "update_interval": 3600  # 1 hour updates
}

# ============================================================================
# HELPER FUNCTIONS
# ============================================================================

def get_config(strategy_name):
    """Get configuration by name"""
    configs = {
        # Conservative
        'conservative_multi': CONSERVATIVE_MULTI_STRATEGY,
        'conservative_mean_reversion': CONSERVATIVE_MEAN_REVERSION,

        # Moderate
        'moderate_multi': MODERATE_MULTI_STRATEGY,
        'moderate_momentum': MODERATE_MOMENTUM,
        'moderate_rsi': MODERATE_RSI,

        # Aggressive
        'aggressive_multi': AGGRESSIVE_MULTI_STRATEGY,
        'aggressive_momentum': AGGRESSIVE_MOMENTUM,
        'aggressive_macd': AGGRESSIVE_MACD,

        # Sector
        'tech': TECH_SECTOR,
        'energy': ENERGY_SECTOR,
        'finance': FINANCE_SECTOR,

        # Market cap
        'large_cap': LARGE_CAP,
        'small_cap': SMALL_CAP,

        # Time-based
        'intraday': INTRADAY_SCALPING,
        'swing': SWING_TRADING
    }

    return configs.get(strategy_name)


def list_available_configs():
    """Print all available configurations"""
    print("\nAvailable Configurations:")
    print("=" * 60)

    print("\nCONSERVATIVE:")
    print("  - conservative_multi")
    print("  - conservative_mean_reversion")

    print("\nMODERATE (Recommended):")
    print("  - moderate_multi")
    print("  - moderate_momentum")
    print("  - moderate_rsi")

    print("\nAGGRESSIVE:")
    print("  - aggressive_multi")
    print("  - aggressive_momentum")
    print("  - aggressive_macd")

    print("\nSECTOR-SPECIFIC:")
    print("  - tech")
    print("  - energy")
    print("  - finance")

    print("\nMARKET CAP:")
    print("  - large_cap")
    print("  - small_cap")

    print("\nTIME-BASED:")
    print("  - intraday")
    print("  - swing")

    print("=" * 60)


if __name__ == "__main__":
    list_available_configs()

    print("\nExample usage:")
    print("from config.bot_configs import get_config")
    print("config = get_config('moderate_multi')")
    print("bot = MultiStrategyBot(**config)")
