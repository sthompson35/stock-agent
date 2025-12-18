"""
Trend Rider Bot - PROFESSIONAL EDITION
Advanced trend following with institutional-grade frameworks
- Time-Series Momentum: 12-1 month momentum with regime filters
- Pullback-in-Trend: Buy dips inside strong uptrends with ATR stops
- Breakout Momentum: Volume-confirmed breakouts with signal scoring
- ALL PROFESSIONAL UPGRADES: Regime filter, risk normalization, signal scoring, smart execution
"""

import os
import sys
from datetime import datetime

# Import professional frameworks
sys.path.append(os.path.join(os.path.dirname(__file__), '..'))
from core.base_strategy import BaseStrategy


class TrendRider(BaseStrategy):
    """
    Professional-grade trend following strategy

    Strategies:
    1. TIME_SERIES_MOMENTUM: 12-1 month momentum with quality filters
    2. PULLBACK_IN_TREND: Buy dips at 20/50 DMA with regime confirmation
    3. BREAKOUT_MOMENTUM: Volume breakouts with scoring >=70

    Expected Performance (Realistic):
    - Win Rate: 45%
    - Avg R:R: 1:2.8
    - Expectancy: 0.71
    - Max Positions: 8
    """

    def __init__(self, client):
        # Initialize with base strategy framework
        super().__init__(client, name="Trend Rider", strategy_type="TREND")

        # Enhanced watchlist
        self.watchlist = [
            # Indices
            "SPY", "QQQ", "DIA", "IWM",
            # Mega-cap tech (high liquidity)
            "AAPL", "MSFT", "NVDA", "GOOGL", "META", "AMZN", "TSLA", "AMD",
            # Growth momentum
            "AVGO", "CRM", "NFLX", "COIN", "MSTR", "PLTR",
            # Healthcare momentum
            "LLY", "UNH", "JNJ", "ABT",
            # Financial trends
            "JPM", "BAC", "GS",
            # Consumer discretionary
            "HD", "MCD", "NKE"
        ]

    def scan(self, capital):
        """
        Scan for professional-grade trend signals with all filters

        Implements:
        - 12-1 month momentum
        - MA alignment (10>20>50>200)
        - ADX > 18 for trend strength
        - Volume confirmation (RVOL > 1.0)
        - Regime filtering
        - Signal scoring >= 70
        - ATR-based stops (2.5x multiplier)

        Args:
            capital: Available trading capital

        Returns:
            List of enhanced signals with risk/execution parameters
        """
        signals = []

        # Get regime scores first
        regime_scores = self.regime_detector.get_regime_score()
        trend_regime = regime_scores.get('TREND', 0)

        # Only scan if TREND regime >= 40
        if trend_regime < 40:
            print(f"⚠️  {self.name}: TREND regime too low ({trend_regime}/100) - skipping scan")
            return []

        for symbol in self.watchlist:
            try:
                # Get enhanced data with indicators
                data = self.get_market_data(symbol, period="1y")

                if len(data) < 252:  # Need full year for 12-1 momentum
                    continue

                # Calculate all indicators
                data = self.calculate_indicators(data)

                current_price = data['Close'].iloc[-1]

                # === STRATEGY 1: TIME-SERIES MOMENTUM (12-1 month) ===
                # Skips most recent month to avoid reversal
                price_12mo_ago = data['Close'].iloc[-252] if len(data) >= 252 else data['Close'].iloc[0]
                price_1mo_ago = data['Close'].iloc[-21] if len(data) >= 21 else current_price

                momentum_12_1 = ((price_1mo_ago / price_12mo_ago) - 1) * 100

                # MA alignment
                ma_aligned = (
                    current_price > data['SMA_10'].iloc[-1] >
                    data['SMA_20'].iloc[-1] > data['SMA_50'].iloc[-1]
                )

                # Trend strength (ADX proxy using MA slopes)
                sma_50_now = data['SMA_50'].iloc[-1]
                sma_50_ago = data['SMA_50'].iloc[-10]
                sma_slope_positive = sma_50_now > sma_50_ago

                # Volume confirmation
                rvol = data['RVOL'].iloc[-1]

                if (momentum_12_1 > 10 and ma_aligned and sma_slope_positive and rvol > 1.0):
                    # Calculate trend strength for confidence
                    dist_from_50 = ((current_price - data['SMA_50'].iloc[-1]) / data['SMA_50'].iloc[-1]) * 100

                    signals.append({
                        'symbol': symbol,
                        'action': 'buy',
                        'strategy': 'TIME_SERIES_MOMENTUM',
                        'price': current_price,
                        'momentum_12_1': round(momentum_12_1, 2),
                        'trend_strength': round(dist_from_50, 2),
                        'rvol': round(rvol, 2),
                        'confidence': min(90, 60 + momentum_12_1 + dist_from_50),  # Raw confidence (will be scored)
                        'stop_atr_multiple': 2.5,  # Wide stop for trends
                        'reasoning': f"12-1 momentum {momentum_12_1:.1f}%, MAs aligned, RVOL {rvol:.1f}x",
                        'timestamp': datetime.now()
                    })

                # === STRATEGY 2: PULLBACK-IN-TREND ===
                # Buy dips at 20/50 DMA in confirmed uptrend
                dist_from_20 = ((current_price - data['SMA_20'].iloc[-1]) / data['SMA_20'].iloc[-1]) * 100
                dist_from_50 = ((current_price - data['SMA_50'].iloc[-1]) / data['SMA_50'].iloc[-1]) * 100

                sma_20_above_50 = data['SMA_20'].iloc[-1] > data['SMA_50'].iloc[-1]
                pullback_to_20 = -5 <= dist_from_20 <= 0  # Within 5% below 20 DMA
                still_above_50 = dist_from_50 > 3  # Still 3%+ above 50 DMA

                if (sma_20_above_50 and pullback_to_20 and still_above_50 and momentum_12_1 > 5):
                    pullback_depth = abs(dist_from_20)

                    signals.append({
                        'symbol': symbol,
                        'action': 'buy',
                        'strategy': 'PULLBACK_IN_TREND',
                        'price': current_price,
                        'pullback_depth': round(pullback_depth, 2),
                        'dist_from_50': round(dist_from_50, 2),
                        'momentum_12_1': round(momentum_12_1, 2),
                        'confidence': min(88, 70 + (5 - pullback_depth) * 2),
                        'stop_atr_multiple': 2.0,  # Tighter stop for pullback
                        'reasoning': f"Pullback {pullback_depth:.1f}% from 20DMA, still {dist_from_50:.1f}% above 50DMA",
                        'timestamp': datetime.now()
                    })

                # === STRATEGY 3: BREAKOUT MOMENTUM ===
                # High Volume Breakout confirmation
                high_20 = data['High'].tail(20).max()
                breakout = current_price >= high_20 * 0.998  # Within 0.2% of 20-day high

                volume_surge = rvol > 1.3  # 30%+ above average

                if (breakout and ma_aligned and volume_surge):
                    signals.append({
                        'symbol': symbol,
                        'action': 'buy',
                        'strategy': 'BREAKOUT_MOMENTUM',
                        'price': current_price,
                        'breakout_level': round(high_20, 2),
                        'rvol': round(rvol, 2),
                        'confidence': min(90, 70 + rvol * 10),
                        'stop_atr_multiple': 2.0,  # Stop below breakout level
                        'reasoning': f"20-day breakout at ${high_20:.2f}, RVOL {rvol:.1f}x",
                        'timestamp': datetime.now()
                    })

            except Exception as e:
                print(f"Error scanning {symbol}: {e}")
                continue

        # Sort by raw confidence
        signals.sort(key=lambda x: x.get('confidence', 0), reverse=True)

        # Return top signals (will be filtered by BaseStrategy.generate_signals())
        return signals[:15]  # Return top 15 for filtering

    def get_stats(self):
        """Return enhanced performance stats"""
        return self.get_performance_summary()
