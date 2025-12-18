"""
Mean Reversion Trading Bot

Trades based on mean reversion using Bollinger Bands and RSI.
"""

from typing import Any, Dict, List

import pandas as pd

from config.logging_config import get_logger

from .base_bot import BaseBot

logger = get_logger(__name__)


class MeanReversionBot(BaseBot):
    """
    Mean reversion bot that buys oversold stocks and sells overbought stocks.

    Strategy:
    - Buy when price touches lower Bollinger Band and RSI < 30
    - Sell when price reaches upper Bollinger Band or RSI > 70
    """

    def __init__(
        self,
        symbols: List[str],
        bb_period: int = 20,
        bb_std: float = 2.0,
        rsi_period: int = 14,
        rsi_oversold: float = 30,
        rsi_overbought: float = 70,
        **kwargs
    ):
        """
        Initialize mean reversion bot

        Args:
            symbols: List of symbols to trade
            bb_period: Bollinger Bands period
            bb_std: Bollinger Bands standard deviation
            rsi_period: RSI period
            rsi_oversold: RSI oversold threshold
            rsi_overbought: RSI overbought threshold
        """
        super().__init__(
            name="MeanReversionBot",
            symbols=symbols,
            **kwargs
        )

        self.bb_period = bb_period
        self.bb_std = bb_std
        self.rsi_period = rsi_period
        self.rsi_oversold = rsi_oversold
        self.rsi_overbought = rsi_overbought

        logger.info(f"MeanReversionBot configured: BB period={bb_period}, "
                   f"RSI oversold={rsi_oversold}, overbought={rsi_overbought}")

    def _calculate_rsi(self, data: pd.Series, period: int = 14) -> pd.Series:
        """Calculate Relative Strength Index"""
        delta = data.diff()
        gain = (delta.where(delta > 0, 0)).rolling(window=period).mean()
        loss = (-delta.where(delta < 0, 0)).rolling(window=period).mean()

        rs = gain / loss
        rsi = 100 - (100 / (1 + rs))
        return rsi

    def generate_signals(self, symbol: str) -> Dict[str, Any]:
        """Generate mean reversion signals"""
        try:
            # Get historical data
            data = self.data_fetcher.get_stock_data(
                symbol=symbol,
                period="3mo",
                interval="1d"
            )

            if data is None or len(data) < max(self.bb_period, self.rsi_period):
                logger.debug(f"Insufficient data for {symbol}")
                return None

            # Calculate indicators
            current_price = data['Close'].iloc[-1]

            # Bollinger Bands
            sma = data['Close'].rolling(window=self.bb_period).mean()
            std = data['Close'].rolling(window=self.bb_period).std()
            upper_band = sma + (std * self.bb_std)
            lower_band = sma - (std * self.bb_std)

            current_sma = sma.iloc[-1]
            current_upper = upper_band.iloc[-1]
            current_lower = lower_band.iloc[-1]

            # RSI
            rsi = self._calculate_rsi(data['Close'], self.rsi_period)
            current_rsi = rsi.iloc[-1]

            # Distance from bands (percentage)
            lower_distance = ((current_price - current_lower) / current_price) * 100

            # Generate signal
            reasons = []
            action = 'HOLD'
            confidence = 0.0

            # Buy signal (oversold)
            if current_price <= current_lower and current_rsi < self.rsi_oversold:
                action = 'BUY'

                # Higher confidence when more oversold
                confidence = (self.rsi_oversold - current_rsi) / self.rsi_oversold
                confidence = min(confidence + 0.3, 1.0)

                reasons.append(f"Price ${current_price:.2f} at lower BB ${current_lower:.2f}")
                reasons.append(f"RSI {current_rsi:.1f} < {self.rsi_oversold} (oversold)")

                if lower_distance > 2:
                    reasons.append(f"Significantly below lower band ({lower_distance:.1f}%)")
                    confidence += 0.1

            # Sell signal (overbought or reached target)
            elif current_price >= current_upper or current_rsi > self.rsi_overbought:
                action = 'SELL'
                confidence = 0.8

                if current_price >= current_upper:
                    reasons.append(f"Price ${current_price:.2f} at upper BB ${current_upper:.2f}")
                if current_rsi > self.rsi_overbought:
                    reasons.append(f"RSI {current_rsi:.1f} > {self.rsi_overbought} (overbought)")

            # Also sell if price returns to mean with profit
            elif (symbol in self.positions and
                  current_price > self.positions[symbol]['entry_price'] and
                  abs(current_price - current_sma) < std.iloc[-1] * 0.5):
                action = 'SELL'
                confidence = 0.6
                reasons.append(f"Price returned to mean (${current_sma:.2f})")

            return {
                'action': action,
                'confidence': min(confidence, 1.0),
                'price': current_price,
                'reasons': reasons,
                'indicators': {
                    'rsi': current_rsi,
                    'sma': current_sma,
                    'upper_band': current_upper,
                    'lower_band': current_lower,
                    'bb_width': (current_upper - current_lower) / current_sma * 100
                }
            }

        except Exception as e:
            logger.error(f"Error generating signals for {symbol}: {e}")
            return None

    def should_enter_position(self, symbol: str, signal: Dict[str, Any]) -> bool:
        """Determine if should enter position"""
        # Check confidence threshold (mean reversion needs high confidence)
        if signal['confidence'] < 0.6:
            logger.debug(f"Confidence too low for {symbol}: {signal['confidence']:.2f}")
            return False

        # Check buying power
        account = self.broker.get_account()
        if account and float(account.get('cash', 0)) < self.max_position_size:
            logger.warning(f"Insufficient buying power for {symbol}")
            return False

        # Limit concurrent positions
        if len(self.positions) >= 3:  # Conservative for mean reversion
            logger.debug("Max positions reached")
            return False

        # Check Bollinger Band width (avoid low volatility)
        bb_width = signal['indicators'].get('bb_width', 0)
        if bb_width < 3:  # Less than 3% band width
            logger.debug(f"Bollinger Bands too narrow for {symbol}: {bb_width:.2f}%")
            return False

        return True

    def should_exit_position(self, symbol: str, position: Dict[str, Any]) -> bool:
        """Determine if should exit position"""
        # Exit on any sell signal
        return True


if __name__ == "__main__":
    # Example usage
    bot = MeanReversionBot(
        symbols=["SPY", "QQQ", "DIA", "IWM"],  # ETFs work well with mean reversion
        bb_period=20,
        bb_std=2.0,
        rsi_period=14,
        rsi_oversold=30,
        rsi_overbought=70,
        max_position_size=2000.0,
        stop_loss_pct=0.04,
        take_profit_pct=0.05,
        update_interval=300
    )

    bot.start()
