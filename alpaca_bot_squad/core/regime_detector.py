"""
Regime Detector - Market Classification Engine
Prevents using the wrong trading tool in wrong market conditions
"""

from datetime import datetime, timedelta
from typing import Dict

import numpy as np
import yfinance as yf


class RegimeDetector:
    """
    Professional-grade market regime detection
    Classifies markets into: TREND, CHOP, RISK_OFF, EVENT
    """

    def __init__(self, client=None):
        self.client = client
        self.current_regime = {}
        self.last_update = None

    def get_regime_score(self) -> Dict[str, int]:
        """
        Calculate regime scores (0-100) for all regime types

        Returns:
            {
                'TREND': 0-100,
                'CHOP': 0-100,
                'RISK_OFF': 0-100,
                'EVENT': 0-100
            }
        """
        # Get SPY data
        spy = yf.Ticker("SPY")
        spy_data = spy.history(period="1y")

        if len(spy_data) < 200:
            return {'TREND': 50, 'CHOP': 50, 'RISK_OFF': 0, 'EVENT': 0}

        current_price = spy_data['Close'].iloc[-1]

        # Moving averages
        sma_200 = spy_data['Close'].rolling(200).mean().iloc[-1]
        sma_50 = spy_data['Close'].rolling(50).mean().iloc[-1]
        sma_50_10bars_ago = spy_data['Close'].rolling(50).mean().iloc[-10]

        # ADX for trend strength
        adx = self.calculate_adx(spy_data, period=14)

        # ATR for volatility
        atr = self.calculate_atr(spy_data, period=14)
        atr_pct = (atr / current_price) * 100
        atr_avg = spy_data['Close'].rolling(60).std().mean() / current_price * 100

        # VIX for risk sentiment
        try:
            vix = yf.Ticker("^VIX")
            vix_data = vix.history(period="1mo")
            vix_current = vix_data['Close'].iloc[-1]
            vix_sma = vix_data['Close'].rolling(20).mean().iloc[-1]
        except:
            vix_current = 15
            vix_sma = 15

        # Market breadth (using QQQ as proxy)
        breadth_score = self.calculate_breadth_proxy()

        # REGIME CLASSIFICATION
        regimes = {
            'TREND': 0,
            'CHOP': 0,
            'RISK_OFF': 0,
            'EVENT': 0
        }

        # === TREND REGIME ===
        # Criteria: SPY > 200DMA + 50DMA rising + ADX > 18
        if current_price > sma_200:
            regimes['TREND'] += 40
        if sma_50 > sma_50_10bars_ago:  # 50DMA rising
            regimes['TREND'] += 30
        if adx > 18:
            regimes['TREND'] += 30

        # === CHOP REGIME ===
        # Criteria: SPY near 200DMA + ADX < 18 + ATR elevated
        distance_from_200 = abs((current_price - sma_200) / sma_200) * 100
        if distance_from_200 < 3:  # Within 3%
            regimes['CHOP'] += 40
        if adx < 18:
            regimes['CHOP'] += 40
        if atr_pct > atr_avg:
            regimes['CHOP'] += 20

        # === RISK-OFF REGIME ===
        # Criteria: SPY < 200DMA + VIX rising + breadth weak
        if current_price < sma_200:
            regimes['RISK_OFF'] += 40
        if vix_current > vix_sma:
            regimes['RISK_OFF'] += 30
        if breadth_score < 45:
            regimes['RISK_OFF'] += 30

        # === EVENT REGIME ===
        # Criteria: Earnings season + volatility expansion
        if self.is_earnings_season():
            regimes['EVENT'] += 50
        if atr_pct > atr_avg * 1.3:
            regimes['EVENT'] += 50

        self.current_regime = regimes
        self.last_update = datetime.now()

        return regimes

    def is_strategy_allowed(self, strategy_name: str) -> bool:
        """
        Check if strategy is allowed to trade in current regime

        Args:
            strategy_name: Name of strategy (e.g., 'TIME_SERIES_MOMENTUM')

        Returns:
            True if strategy can trade, False otherwise
        """
        if not self.current_regime or self._is_stale():
            self.get_regime_score()

        # Regime requirements per strategy
        REQUIREMENTS = {
            # TREND STRATEGIES
            'TIME_SERIES_MOMENTUM': {'TREND': 60},
            'PULLBACK_IN_TREND': {'TREND': 50},
            'BREAKOUT_MOMENTUM': {'TREND': 40, 'EVENT': 40},
            'MOMENTUM_ROTATION': {'TREND': 55},
            'RELATIVE_STRENGTH': {'TREND': 65},

            # MEAN REVERSION
            'RSI_ZSCORE_OVERSOLD': {'CHOP': 50},
            'VWAP_REVERSION': {'CHOP': 40},
            'BB_REVERSION': {'CHOP': 60},
            'GAP_FILL': {'CHOP': 45},
            'SUPPORT_RESISTANCE': {'CHOP': 50},

            # EVENT STRATEGIES
            'EARNINGS_MOMENTUM': {'EVENT': 70},
            'POST_EARNINGS_DRIFT': {'EVENT': 60},
            'VOLATILITY_EXPANSION': {'EVENT': 50, 'CHOP': 40},
            'NEWS_CATALYST': {'EVENT': 65},
            'ORB': {'TREND': 40, 'EVENT': 40},

            # FUNDAMENTAL (lower thresholds)
            'VALUE_INVESTING': {'RISK_OFF': 40},
            'QUALITY_FACTOR': {'TREND': 30, 'CHOP': 30},
            'DIVIDEND_YIELD': {'RISK_OFF': 35, 'CHOP': 35},

            # MARKET-NEUTRAL (no requirements)
            'PAIRS_TRADING': {},
            'STAT_ARB': {},
            'MARKET_NEUTRAL_LS': {},
        }

        requirements = REQUIREMENTS.get(strategy_name, {})
        if not requirements:
            return True

        # Check if any regime meets threshold
        for regime_type, threshold in requirements.items():
            if self.current_regime.get(regime_type, 0) >= threshold:
                return True

        return False

    def calculate_adx(self, data, period=14):
        """Calculate Average Directional Index"""
        high = data['High']
        low = data['Low']
        close = data['Close']

        # True Range
        tr1 = high - low
        tr2 = abs(high - close.shift())
        tr3 = abs(low - close.shift())
        tr = pd.concat([tr1, tr2, tr3], axis=1).max(axis=1)
        atr = tr.rolling(period).mean()

        # Directional Movement
        up_move = high - high.shift()
        down_move = low.shift() - low

        plus_dm = np.where((up_move > down_move) & (up_move > 0), up_move, 0)
        minus_dm = np.where((down_move > up_move) & (down_move > 0), down_move, 0)

        plus_di = 100 * pd.Series(plus_dm).rolling(period).mean() / atr
        minus_di = 100 * pd.Series(minus_dm).rolling(period).mean() / atr

        dx = 100 * abs(plus_di - minus_di) / (plus_di + minus_di)
        adx = dx.rolling(period).mean().iloc[-1]

        return adx if not np.isnan(adx) else 20

    def calculate_atr(self, data, period=14):
        """Calculate Average True Range"""
        high = data['High']
        low = data['Low']
        close = data['Close']

        tr1 = high - low
        tr2 = abs(high - close.shift())
        tr3 = abs(low - close.shift())

        import pandas as pd
        tr = pd.concat([tr1, tr2, tr3], axis=1).max(axis=1)
        atr = tr.rolling(period).mean().iloc[-1]

        return atr if not np.isnan(atr) else close.iloc[-1] * 0.02

    def calculate_breadth_proxy(self):
        """Calculate market breadth using QQQ/SPY ratio as proxy"""
        try:
            qqq = yf.Ticker("QQQ")
            qqq_data = qqq.history(period="1mo")

            # Simple breadth: % of days with positive closes
            positive_days = (qqq_data['Close'].diff() > 0).sum()
            total_days = len(qqq_data)
            breadth = (positive_days / total_days) * 100

            return breadth
        except:
            return 50

    def is_earnings_season(self):
        """Check if currently in earnings season"""
        now = datetime.now()
        month = now.month

        # Earnings seasons: Jan, Apr, Jul, Oct (and 2 weeks after)
        earnings_months = [1, 2, 4, 5, 7, 8, 10, 11]

        return month in earnings_months

    def _is_stale(self):
        """Check if regime data is stale (>1 hour old)"""
        if not self.last_update:
            return True
        return (datetime.now() - self.last_update) > timedelta(hours=1)

    def get_regime_name(self):
        """Get dominant regime name"""
        if not self.current_regime or self._is_stale():
            self.get_regime_score()

        max_regime = max(self.current_regime, key=self.current_regime.get)
        return max_regime
