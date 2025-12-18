"""
Alpaca Bot Squad - Advanced Trading Strategies
"""

from .advanced_quant import AdvancedQuant
from .breakout_scalper import BreakoutScalper
from .dividend_defensive import DividendDefensive
from .market_neutral import MarketNeutral
from .mean_reversion import MeanReversion
from .pairs_trader import PairsTrader
from .trend_rider import TrendRider
from .value_fundamental import ValueFundamental
from .volatility_momentum import VolatilityMomentum

__all__ = [
    'BreakoutScalper',
    'DividendDefensive',
    'MeanReversion',
    'PairsTrader',
    'TrendRider',
    'VolatilityMomentum',
    'ValueFundamental',
    'MarketNeutral',
    'AdvancedQuant'
]
