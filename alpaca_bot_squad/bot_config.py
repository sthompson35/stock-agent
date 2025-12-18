"""
Alpaca Bot Squad Configuration
Dynasty Mode Trading Parameters
"""

# Capital Allocation Modes
ALLOCATION_MODES = {
    'conservative': {
        'risk_level': 'low',
        'max_position_size': 0.05,  # 5% per position
        'max_portfolio_risk': 0.10,  # 10% total risk
        'stop_loss_pct': 0.03,      # 3% stop loss
        'take_profit_pct': 0.06,     # 6% take profit
        'max_concurrent_positions': 3
    },
    'balanced': {
        'risk_level': 'medium',
        'max_position_size': 0.10,  # 10% per position
        'max_portfolio_risk': 0.15,  # 15% total risk
        'stop_loss_pct': 0.05,      # 5% stop loss
        'take_profit_pct': 0.10,     # 10% take profit
        'max_concurrent_positions': 5
    },
    'aggressive': {
        'risk_level': 'high',
        'max_position_size': 0.15,  # 15% per position
        'max_portfolio_risk': 0.20,  # 20% total risk
        'stop_loss_pct': 0.07,      # 7% stop loss
        'take_profit_pct': 0.15,     # 15% take profit
        'max_concurrent_positions': 8
    },
    'dynasty': {
        'risk_level': 'maximum',
        'max_position_size': 0.20,  # 20% per position
        'max_portfolio_risk': 0.25,  # 25% total risk
        'stop_loss_pct': 0.10,      # 10% stop loss
        'take_profit_pct': 0.20,     # 20% take profit
        'max_concurrent_positions': 10
    }
}

# Bot-Specific Settings
BOT_SETTINGS = {
    'breakout_scalper': {
        'min_volume': 1000000,
        'breakout_threshold': 0.02,
        'consolidation_days': 5,
        'time_in_trade_max': 3600  # 1 hour max
    },
    'mean_reversion': {
        'rsi_oversold': 30,
        'rsi_overbought': 70,
        'bb_std': 2.0,
        'lookback_period': 20
    },
    'dividend_defensive': {
        'min_dividend_yield': 0.02,  # 2%
        'min_payout_ratio': 0.30,
        'max_payout_ratio': 0.80,
        'min_years_dividend': 3
    },
    'trend_rider': {
        'ema_short': 12,
        'ema_long': 26,
        'atr_multiplier': 2.0,
        'min_trend_strength': 0.6
    },
    'pairs_trader': {
        'correlation_threshold': 0.7,
        'z_score_entry': 2.0,
        'z_score_exit': 0.5,
        'lookback_days': 60
    },
    'volatility_momentum': {
        'min_volatility': 0.15,
        'momentum_period': 20,
        'volume_factor': 1.5
    }
}

# Default scan parameters
DEFAULT_SCAN_PARAMS = {
    'max_stocks_per_bot': 5,
    'min_market_cap': 1e9,  # $1B minimum
    'exclude_sectors': [],
    'update_frequency': 300  # 5 minutes
}

# Risk management
RISK_LIMITS = {
    'max_daily_loss': 0.05,      # 5% max daily loss
    'max_drawdown': 0.15,         # 15% max drawdown
    'position_concentration': 0.25,  # Max 25% in single position
    'sector_concentration': 0.40     # Max 40% in single sector
}
