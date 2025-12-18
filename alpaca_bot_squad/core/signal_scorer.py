"""
Signal Scorer - 0-100 Signal Quality Scoring
Only trade signals with score >= 70
"""

from typing import Dict

import numpy as np
import yfinance as yf


class SignalScorer:
    """
    Professional-grade signal quality scoring
    Combines trend, volatility, volume, and regime factors
    """

    def __init__(self, regime_detector=None):
        self.regime_detector = regime_detector

    def score_signal(self,
                    symbol: str,
                    strategy_type: str,
                    current_price: float,
                    signal_direction: str = 'long') -> Dict:
        """
        Calculate 0-100 signal quality score

        Args:
            symbol: Stock symbol
            strategy_type: Strategy type
            current_price: Current price
            signal_direction: 'long' or 'short'

        Returns:
            {
                'total_score': 0-100,
                'trend_score': 0-25,
                'volatility_score': 0-25,
                'volume_score': 0-25,
                'regime_score': 0-25,
                'breakdown': str,
                'trade_allowed': bool
            }
        """
        # Get market data
        data = self._get_data(symbol)

        if data is None or len(data) < 50:
            return {
                'total_score': 0,
                'trade_allowed': False,
                'breakdown': 'Insufficient data'
            }

        # Calculate component scores
        trend_score = self._score_trend(data, signal_direction)
        volatility_score = self._score_volatility(data, strategy_type)
        volume_score = self._score_volume(data)
        regime_score = self._score_regime(strategy_type)

        total_score = trend_score + volatility_score + volume_score + regime_score

        breakdown = (
            f"Trend: {trend_score}/25, "
            f"Vol: {volatility_score}/25, "
            f"Volume: {volume_score}/25, "
            f"Regime: {regime_score}/25"
        )

        return {
            'total_score': round(total_score, 1),
            'trend_score': round(trend_score, 1),
            'volatility_score': round(volatility_score, 1),
            'volume_score': round(volume_score, 1),
            'regime_score': round(regime_score, 1),
            'breakdown': breakdown,
            'trade_allowed': total_score >= 70  # Only trade if >= 70
        }

    def _score_trend(self, data, direction: str) -> float:
        """
        Score trend strength (0-25)

        Components:
        - Price vs 20/50/200 MA
        - MA slope
        - ADX strength
        """
        score = 0
        current_price = data['Close'].iloc[-1]

        # Moving averages
        sma_20 = data['Close'].rolling(20).mean().iloc[-1]
        sma_50 = data['Close'].rolling(50).mean().iloc[-1]
        sma_200 = data['Close'].rolling(200).mean().iloc[-1] if len(data) >= 200 else sma_50

        if direction == 'long':
            # Bullish alignment
            if current_price > sma_20:
                score += 8
            if current_price > sma_50:
                score += 8
            if current_price > sma_200:
                score += 4

            # MA slope (20MA rising?)
            sma_20_10bars_ago = data['Close'].rolling(20).mean().iloc[-10]
            if sma_20 > sma_20_10bars_ago:
                score += 5

        else:  # short
            if current_price < sma_20:
                score += 8
            if current_price < sma_50:
                score += 8
            if current_price < sma_200:
                score += 4

            sma_20_10bars_ago = data['Close'].rolling(20).mean().iloc[-10]
            if sma_20 < sma_20_10bars_ago:
                score += 5

        return min(score, 25)

    def _score_volatility(self, data, strategy_type: str) -> float:
        """
        Score volatility appropriateness (0-25)

        Different strategies need different vol environments:
        - Mean reversion: needs elevated vol
        - Trend: needs stable/moderate vol
        - Breakout: needs expanding vol
        """
        score = 0

        # ATR-based volatility
        atr = self._calculate_atr(data)
        current_price = data['Close'].iloc[-1]
        atr_pct = (atr / current_price) * 100

        # Historical vol percentile
        atr_60 = data['Close'].rolling(60).std()
        atr_percentile = (atr_60.iloc[-1] > atr_60.quantile(0.5))

        # Volume expansion
        vol_20 = data['Volume'].rolling(20).mean()
        vol_expanding = data['Volume'].iloc[-1] > vol_20.iloc[-1] * 1.2

        # Strategy-specific vol preferences
        if strategy_type in ['MEAN_REVERSION', 'VOLATILITY']:
            # Want elevated volatility
            if atr_pct > 2.0:  # High vol
                score += 15
            elif atr_pct > 1.0:  # Moderate vol
                score += 10
            else:
                score += 5

        elif strategy_type in ['TREND', 'VALUE']:
            # Want stable/moderate volatility
            if 0.5 <= atr_pct <= 2.0:  # Sweet spot
                score += 15
            else:
                score += 5

        elif strategy_type in ['BREAKOUT', 'MOMENTUM']:
            # Want expanding volatility
            if vol_expanding:
                score += 15
            else:
                score += 8

        # Bonus for appropriate vol percentile
        if atr_percentile:
            score += 10
        else:
            score += 5

        return min(score, 25)

    def _score_volume(self, data) -> float:
        """
        Score volume confirmation (0-25)

        Components:
        - RVOL (relative volume)
        - Volume trend
        - Accumulation/distribution
        """
        score = 0

        current_volume = data['Volume'].iloc[-1]
        avg_volume_20 = data['Volume'].rolling(20).mean().iloc[-1]

        # Relative volume (RVOL)
        rvol = current_volume / avg_volume_20 if avg_volume_20 > 0 else 1.0

        if rvol >= 1.5:  # 50%+ above average
            score += 12
        elif rvol >= 1.2:  # 20%+ above average
            score += 8
        elif rvol >= 0.8:  # Normal volume
            score += 5
        else:  # Below average volume
            score += 2

        # Volume trend (increasing?)
        vol_5 = data['Volume'].rolling(5).mean()
        vol_trend_up = vol_5.iloc[-1] > vol_5.iloc[-10]

        if vol_trend_up:
            score += 8
        else:
            score += 3

        # Price-volume confirmation
        price_change = data['Close'].pct_change(5).iloc[-1]
        volume_change = vol_5.iloc[-1] / vol_5.iloc[-10] - 1

        # Both rising = bullish confirmation
        if price_change > 0 and volume_change > 0:
            score += 5
        elif price_change < 0 and volume_change < 0:  # Both falling = bearish
            score += 5

        return min(score, 25)

    def _score_regime(self, strategy_type: str) -> float:
        """
        Score regime appropriateness (0-25)

        Check if current market regime suits this strategy
        """
        if not self.regime_detector:
            return 15  # Neutral if no regime detector

        # Get current regime scores
        regime_scores = self.regime_detector.get_regime_score()

        # Strategy-regime mapping
        REGIME_PREFERENCES = {
            'TREND': {'TREND': 1.0, 'CHOP': 0.2, 'RISK_OFF': 0.5, 'EVENT': 0.6},
            'MOMENTUM': {'TREND': 1.0, 'CHOP': 0.3, 'RISK_OFF': 0.4, 'EVENT': 0.8},
            'BREAKOUT': {'TREND': 0.8, 'CHOP': 0.4, 'RISK_OFF': 0.3, 'EVENT': 1.0},
            'MEAN_REVERSION': {'TREND': 0.3, 'CHOP': 1.0, 'RISK_OFF': 0.6, 'EVENT': 0.7},
            'VOLATILITY': {'TREND': 0.5, 'CHOP': 0.6, 'RISK_OFF': 0.8, 'EVENT': 1.0},
            'VALUE': {'TREND': 0.6, 'CHOP': 0.7, 'RISK_OFF': 1.0, 'EVENT': 0.5},
            'PAIRS': {'TREND': 0.7, 'CHOP': 1.0, 'RISK_OFF': 0.8, 'EVENT': 0.6},
            'QUANT': {'TREND': 0.8, 'CHOP': 0.8, 'RISK_OFF': 0.7, 'EVENT': 0.7}
        }

        preferences = REGIME_PREFERENCES.get(strategy_type, {
            'TREND': 0.5, 'CHOP': 0.5, 'RISK_OFF': 0.5, 'EVENT': 0.5
        })

        # Calculate weighted regime score
        total_score = 0
        for regime_type, weight in preferences.items():
            regime_value = regime_scores.get(regime_type, 50)
            total_score += (regime_value / 100) * weight * 25

        return min(total_score, 25)

    def _get_data(self, symbol: str):
        """Get historical data for scoring"""
        try:
            ticker = yf.Ticker(symbol)
            data = ticker.history(period="1y")
            return data if len(data) > 0 else None
        except:
            return None

    def _calculate_atr(self, data, period: int = 14) -> float:
        """Calculate Average True Range"""
        try:
            high = data['High']
            low = data['Low']
            close = data['Close']

            tr1 = high - low
            tr2 = abs(high - close.shift())
            tr3 = abs(low - close.shift())

            import pandas as pd
            tr = pd.concat([tr1, tr2, tr3], axis=1).max(axis=1)
            atr = tr.rolling(period).mean().iloc[-1]

            return atr if not np.isnan(atr) else data['Close'].iloc[-1] * 0.02
        except:
            return data['Close'].iloc[-1] * 0.02 if 'Close' in data else 1.0
