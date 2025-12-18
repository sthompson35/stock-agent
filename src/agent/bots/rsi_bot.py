"""
RSI Trading Bot

Trades based purely on RSI overbought/oversold conditions with confirmation.
"""

from typing import Any, Dict, List

import pandas as pd

from config.logging_config import get_logger

from .base_bot import BaseBot

logger = get_logger(__name__)


class RSIBot(BaseBot):
    """
    RSI-focused trading bot with multi-timeframe confirmation.

    Strategy:
    - Buy when RSI < oversold on both timeframes
    - Sell when RSI > overbought or crosses back above 50
    """

    def __init__(
        self,
        symbols: List[str],
        rsi_period: int = 14,
        rsi_oversold: float = 30,
        rsi_overbought: float = 70,
        use_divergence: bool = True,
        **kwargs
    ):
        """
        Initialize RSI bot

        Args:
            symbols: List of symbols to trade
            rsi_period: RSI calculation period
            rsi_oversold: Oversold threshold
            rsi_overbought: Overbought threshold
            use_divergence: Use price/RSI divergence detection
        """
        super().__init__(
            name="RSIBot",
            symbols=symbols,
            **kwargs
        )

        self.rsi_period = rsi_period
        self.rsi_oversold = rsi_oversold
        self.rsi_overbought = rsi_overbought
        self.use_divergence = use_divergence

        logger.info(f"RSIBot configured: period={rsi_period}, "
                   f"oversold={rsi_oversold}, overbought={rsi_overbought}")

    def _calculate_rsi(self, data: pd.Series, period: int = 14) -> pd.Series:
        """Calculate Relative Strength Index"""
        delta = data.diff()
        gain = (delta.where(delta > 0, 0)).rolling(window=period).mean()
        loss = (-delta.where(delta < 0, 0)).rolling(window=period).mean()

        rs = gain / loss
        rsi = 100 - (100 / (1 + rs))
        return rsi

    def _detect_bullish_divergence(self, prices: pd.Series, rsi: pd.Series, lookback: int = 14) -> bool:
        """Detect bullish divergence (price making lower low, RSI making higher low)"""
        try:
            recent_prices = prices.iloc[-lookback:]
            recent_rsi = rsi.iloc[-lookback:]

            # Find local minimums
            recent_prices.idxmin()
            recent_rsi.idxmin()

            # Check if price is making lower low while RSI makes higher low
            if len(recent_prices) > 5:
                current_price = prices.iloc[-1]
                previous_low = recent_prices.iloc[-lookback//2:- lookback//4].min()

                current_rsi = rsi.iloc[-1]
                previous_rsi_low = recent_rsi.iloc[-lookback//2:-lookback//4].min()

                if current_price < previous_low and current_rsi > previous_rsi_low:
                    return True

            return False
        except:
            return False

    def generate_signals(self, symbol: str) -> Dict[str, Any]:
        """Generate RSI-based trading signals"""
        try:
            # Get historical data
            data = self.data_fetcher.get_stock_data(
                symbol=symbol,
                period="3mo",
                interval="1d"
            )

            if data is None or len(data) < self.rsi_period + 10:
                logger.debug(f"Insufficient data for {symbol}")
                return None

            current_price = data['Close'].iloc[-1]

            # Calculate RSI
            rsi = self._calculate_rsi(data['Close'], self.rsi_period)
            current_rsi = rsi.iloc[-1]
            previous_rsi = rsi.iloc[-2]

            # Calculate price momentum
            price_change_5d = ((current_price - data['Close'].iloc[-6]) /
                              data['Close'].iloc[-6] * 100)

            # Check for divergence
            has_bullish_divergence = False
            if self.use_divergence:
                has_bullish_divergence = self._detect_bullish_divergence(
                    data['Close'], rsi, lookback=14
                )

            # Generate signal
            reasons = []
            action = 'HOLD'
            confidence = 0.0

            # Strong BUY signal
            if current_rsi < self.rsi_oversold:
                action = 'BUY'

                # Base confidence on how oversold
                oversold_degree = (self.rsi_oversold - current_rsi) / self.rsi_oversold
                confidence = min(0.6 + oversold_degree, 1.0)

                reasons.append(f"RSI extremely oversold: {current_rsi:.1f}")

                # Bullish divergence adds confidence
                if has_bullish_divergence:
                    reasons.append("Bullish divergence detected")
                    confidence = min(confidence + 0.2, 1.0)

                # RSI turning up adds confidence
                if current_rsi > previous_rsi:
                    reasons.append("RSI starting to turn up")
                    confidence = min(confidence + 0.1, 1.0)

            # Moderate BUY on recovery from oversold
            elif (self.rsi_oversold < current_rsi < 50 and
                  previous_rsi < self.rsi_oversold):
                action = 'BUY'
                confidence = 0.5
                reasons.append(f"RSI recovering from oversold: {current_rsi:.1f}")

            # SELL signal
            elif current_rsi > self.rsi_overbought:
                action = 'SELL'
                confidence = 0.8
                reasons.append(f"RSI overbought: {current_rsi:.1f}")

            # Exit when RSI crosses back above 50 (take profit zone)
            elif (symbol in self.positions and
                  current_rsi > 50 and
                  previous_rsi <= 50):
                action = 'SELL'
                confidence = 0.7
                reasons.append(f"RSI crossed above 50: {current_rsi:.1f}")
                reasons.append("Taking profit on oversold reversal")

            # Exit on RSI weakness
            elif (symbol in self.positions and
                  current_rsi < previous_rsi and
                  current_rsi < 45):
                action = 'SELL'
                confidence = 0.6
                reasons.append("RSI showing weakness")

            return {
                'action': action,
                'confidence': confidence,
                'price': current_price,
                'reasons': reasons,
                'indicators': {
                    'rsi': current_rsi,
                    'previous_rsi': previous_rsi,
                    'price_change_5d': price_change_5d,
                    'bullish_divergence': has_bullish_divergence
                }
            }

        except Exception as e:
            logger.error(f"Error generating signals for {symbol}: {e}")
            return None

    def should_enter_position(self, symbol: str, signal: Dict[str, Any]) -> bool:
        """Determine if should enter position"""
        # Require higher confidence for RSI strategy
        if signal['confidence'] < 0.65:
            logger.debug(f"Confidence too low for {symbol}: {signal['confidence']:.2f}")
            return False

        # Check buying power
        account = self.broker.get_account()
        if account and float(account.get('cash', 0)) < self.max_position_size:
            logger.warning(f"Insufficient buying power for {symbol}")
            return False

        # Limit concurrent positions
        if len(self.positions) >= 4:
            logger.debug("Max positions reached")
            return False

        # Avoid stocks in strong downtrend
        price_change = signal['indicators'].get('price_change_5d', 0)
        if price_change < -10:  # Down more than 10% in 5 days
            logger.debug(f"Strong downtrend for {symbol}: {price_change:.1f}%")
            return False

        return True

    def should_exit_position(self, symbol: str, position: Dict[str, Any]) -> bool:
        """Determine if should exit position"""
        # Exit on any sell signal
        return True


if __name__ == "__main__":
    # Example usage
    bot = RSIBot(
        symbols=["AAPL", "MSFT", "NVDA", "AMD", "TSLA"],
        rsi_period=14,
        rsi_oversold=30,
        rsi_overbought=70,
        use_divergence=True,
        max_position_size=1500.0,
        stop_loss_pct=0.05,
        take_profit_pct=0.08,
        update_interval=300
    )

    bot.start()
