"""
MACD Trading Bot

Trades based on MACD crossovers with trend confirmation.
"""

from typing import Any, Dict, List

import pandas as pd

from config.logging_config import get_logger

from .base_bot import BaseBot

logger = get_logger(__name__)


class MACDBot(BaseBot):
    """
    MACD crossover trading bot with signal line and histogram analysis.

    Strategy:
    - Buy on bullish MACD crossover with positive histogram momentum
    - Sell on bearish MACD crossover or histogram turns negative
    """

    def __init__(
        self,
        symbols: List[str],
        fast_period: int = 12,
        slow_period: int = 26,
        signal_period: int = 9,
        use_histogram: bool = True,
        trend_filter: bool = True,
        **kwargs
    ):
        """
        Initialize MACD bot

        Args:
            symbols: List of symbols to trade
            fast_period: Fast EMA period
            slow_period: Slow EMA period
            signal_period: Signal line period
            use_histogram: Use histogram for confirmation
            trend_filter: Filter trades by overall trend
        """
        super().__init__(
            name="MACDBot",
            symbols=symbols,
            **kwargs
        )

        self.fast_period = fast_period
        self.slow_period = slow_period
        self.signal_period = signal_period
        self.use_histogram = use_histogram
        self.trend_filter = trend_filter

        logger.info(f"MACDBot configured: fast={fast_period}, slow={slow_period}, "
                   f"signal={signal_period}, histogram={use_histogram}")

    def _calculate_macd(self, data: pd.Series) -> Dict[str, pd.Series]:
        """Calculate MACD, Signal, and Histogram"""
        # Calculate EMAs
        ema_fast = data.ewm(span=self.fast_period, adjust=False).mean()
        ema_slow = data.ewm(span=self.slow_period, adjust=False).mean()

        # MACD line
        macd = ema_fast - ema_slow

        # Signal line
        signal = macd.ewm(span=self.signal_period, adjust=False).mean()

        # Histogram
        histogram = macd - signal

        return {
            'macd': macd,
            'signal': signal,
            'histogram': histogram
        }

    def generate_signals(self, symbol: str) -> Dict[str, Any]:
        """Generate MACD-based trading signals"""
        try:
            # Get historical data
            data = self.data_fetcher.get_stock_data(
                symbol=symbol,
                period="6mo",
                interval="1d"
            )

            required_length = self.slow_period + self.signal_period + 10
            if data is None or len(data) < required_length:
                logger.debug(f"Insufficient data for {symbol}")
                return None

            current_price = data['Close'].iloc[-1]

            # Calculate MACD
            macd_data = self._calculate_macd(data['Close'])

            current_macd = macd_data['macd'].iloc[-1]
            current_signal = macd_data['signal'].iloc[-1]
            current_histogram = macd_data['histogram'].iloc[-1]

            previous_macd = macd_data['macd'].iloc[-2]
            previous_signal = macd_data['signal'].iloc[-2]
            previous_histogram = macd_data['histogram'].iloc[-2]

            # Calculate trend (200-day MA)
            trend_ma = None
            above_trend = None
            if self.trend_filter and len(data) >= 200:
                trend_ma = data['Close'].rolling(window=200).mean().iloc[-1]
                above_trend = current_price > trend_ma

            # Detect crossovers
            bullish_crossover = (current_macd > current_signal and
                               previous_macd <= previous_signal)
            bearish_crossover = (current_macd < current_signal and
                               previous_macd >= previous_signal)

            # Histogram momentum
            histogram_increasing = current_histogram > previous_histogram
            histogram_decreasing = current_histogram < previous_histogram
            histogram_positive = current_histogram > 0

            # Generate signal
            reasons = []
            action = 'HOLD'
            confidence = 0.0

            # BUY signal
            if bullish_crossover:
                action = 'BUY'
                confidence = 0.7

                reasons.append("Bullish MACD crossover")
                reasons.append(f"MACD {current_macd:.4f} > Signal {current_signal:.4f}")

                # Histogram confirmation
                if self.use_histogram and histogram_positive and histogram_increasing:
                    reasons.append("Histogram positive and increasing")
                    confidence += 0.15

                # Trend confirmation
                if self.trend_filter and above_trend:
                    reasons.append(f"Price above 200-day MA (${trend_ma:.2f})")
                    confidence += 0.1
                elif self.trend_filter and not above_trend:
                    reasons.append("Warning: Below long-term trend")
                    confidence -= 0.2

            # Additional BUY on strong histogram momentum (even without crossover)
            elif (not bullish_crossover and
                  current_macd > current_signal and
                  histogram_increasing and
                  current_histogram > 0.1):
                action = 'BUY'
                confidence = 0.5
                reasons.append("Strong MACD histogram momentum")
                reasons.append(f"Histogram: {current_histogram:.4f}")

            # SELL signal
            elif bearish_crossover:
                action = 'SELL'
                confidence = 0.8

                reasons.append("Bearish MACD crossover")
                reasons.append(f"MACD {current_macd:.4f} < Signal {current_signal:.4f}")

                if histogram_decreasing:
                    reasons.append("Histogram turning negative")

            # Exit on histogram weakness
            elif (symbol in self.positions and
                  histogram_decreasing and
                  current_histogram < 0):
                action = 'SELL'
                confidence = 0.6
                reasons.append("MACD histogram weakening")
                reasons.append("Taking profit on momentum loss")

            # Exit on MACD divergence from price
            elif (symbol in self.positions and
                  current_macd < previous_macd and
                  current_price < data['Close'].iloc[-2]):
                action = 'SELL'
                confidence = 0.55
                reasons.append("MACD and price both weakening")

            return {
                'action': action,
                'confidence': min(confidence, 1.0),
                'price': current_price,
                'reasons': reasons,
                'indicators': {
                    'macd': current_macd,
                    'signal': current_signal,
                    'histogram': current_histogram,
                    'histogram_momentum': 'increasing' if histogram_increasing else 'decreasing',
                    'trend_ma': trend_ma,
                    'above_trend': above_trend
                }
            }

        except Exception as e:
            logger.error(f"Error generating signals for {symbol}: {e}")
            return None

    def should_enter_position(self, symbol: str, signal: Dict[str, Any]) -> bool:
        """Determine if should enter position"""
        # Require good confidence
        if signal['confidence'] < 0.55:
            logger.debug(f"Confidence too low for {symbol}: {signal['confidence']:.2f}")
            return False

        # Check buying power
        account = self.broker.get_account()
        if account and float(account.get('cash', 0)) < self.max_position_size:
            logger.warning(f"Insufficient buying power for {symbol}")
            return False

        # Limit concurrent positions
        if len(self.positions) >= 5:
            logger.debug("Max positions reached")
            return False

        # If using trend filter, avoid counter-trend trades
        if self.trend_filter:
            above_trend = signal['indicators'].get('above_trend')
            if above_trend is False:
                logger.debug(f"Skipping {symbol}: below long-term trend")
                return False

        return True

    def should_exit_position(self, symbol: str, position: Dict[str, Any]) -> bool:
        """Determine if should exit position"""
        # Exit on any sell signal
        return True


if __name__ == "__main__":
    # Example usage
    bot = MACDBot(
        symbols=["AAPL", "MSFT", "GOOGL", "AMZN", "META"],
        fast_period=12,
        slow_period=26,
        signal_period=9,
        use_histogram=True,
        trend_filter=True,
        max_position_size=2000.0,
        stop_loss_pct=0.04,
        take_profit_pct=0.08,
        update_interval=300
    )

    bot.start()
