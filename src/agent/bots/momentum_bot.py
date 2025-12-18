"""
Momentum Trading Bot

Trades based on price momentum using rate of change and moving averages.
"""

from typing import Any, Dict, List

from config.logging_config import get_logger

from .base_bot import BaseBot

logger = get_logger(__name__)


class MomentumBot(BaseBot):
    """
    Momentum trading bot that buys when price is trending up strongly
    and sells when momentum weakens.

    Strategy:
    - Buy when price is above moving average and ROC is positive
    - Sell when price crosses below moving average or ROC turns negative
    """

    def __init__(
        self,
        symbols: List[str],
        lookback_period: int = 20,
        roc_threshold: float = 2.0,
        ma_period: int = 50,
        **kwargs
    ):
        """
        Initialize momentum bot

        Args:
            symbols: List of symbols to trade
            lookback_period: Period for momentum calculation
            roc_threshold: Minimum rate of change % to enter
            ma_period: Moving average period
        """
        super().__init__(
            name="MomentumBot",
            symbols=symbols,
            **kwargs
        )

        self.lookback_period = lookback_period
        self.roc_threshold = roc_threshold
        self.ma_period = ma_period

        logger.info(f"MomentumBot configured: lookback={lookback_period}, "
                   f"ROC threshold={roc_threshold}%, MA={ma_period}")

    def generate_signals(self, symbol: str) -> Dict[str, Any]:
        """Generate momentum-based trading signals"""
        try:
            # Get historical data
            data = self.data_fetcher.get_stock_data(
                symbol=symbol,
                period="3mo",
                interval="1d"
            )

            if data is None or len(data) < self.ma_period:
                logger.debug(f"Insufficient data for {symbol}")
                return None

            # Calculate indicators
            current_price = data['Close'].iloc[-1]

            # Moving average
            ma = data['Close'].rolling(window=self.ma_period).mean()
            current_ma = ma.iloc[-1]

            # Rate of change
            roc = ((data['Close'] - data['Close'].shift(self.lookback_period)) /
                   data['Close'].shift(self.lookback_period) * 100)
            current_roc = roc.iloc[-1]

            # Volume confirmation
            avg_volume = data['Volume'].rolling(window=20).mean().iloc[-1]
            current_volume = data['Volume'].iloc[-1]
            volume_surge = current_volume > avg_volume * 1.2

            # Generate signal
            reasons = []
            action = 'HOLD'
            confidence = 0.0

            # Buy signal
            if (current_price > current_ma and
                current_roc > self.roc_threshold):
                action = 'BUY'
                confidence = min(current_roc / 10, 1.0)

                reasons.append(f"Price ${current_price:.2f} > MA ${current_ma:.2f}")
                reasons.append(f"ROC {current_roc:.2f}% > threshold {self.roc_threshold}%")

                if volume_surge:
                    reasons.append("Volume surge detected")
                    confidence += 0.1

            # Sell signal
            elif (current_price < current_ma or
                  current_roc < -self.roc_threshold):
                action = 'SELL'
                confidence = 0.8

                if current_price < current_ma:
                    reasons.append(f"Price ${current_price:.2f} < MA ${current_ma:.2f}")
                if current_roc < -self.roc_threshold:
                    reasons.append(f"Negative ROC {current_roc:.2f}%")

            return {
                'action': action,
                'confidence': min(confidence, 1.0),
                'price': current_price,
                'reasons': reasons,
                'indicators': {
                    'ma': current_ma,
                    'roc': current_roc,
                    'volume_ratio': current_volume / avg_volume if avg_volume > 0 else 0
                }
            }

        except Exception as e:
            logger.error(f"Error generating signals for {symbol}: {e}")
            return None

    def should_enter_position(self, symbol: str, signal: Dict[str, Any]) -> bool:
        """Determine if should enter position"""
        # Check confidence threshold
        if signal['confidence'] < 0.5:
            logger.debug(f"Confidence too low for {symbol}: {signal['confidence']:.2f}")
            return False

        # Check if we have enough buying power
        account = self.broker.get_account()
        if account and float(account.get('cash', 0)) < self.max_position_size:
            logger.warning(f"Insufficient buying power for {symbol}")
            return False

        # Risk management check
        if len(self.positions) >= 5:  # Max 5 concurrent positions
            logger.debug("Max positions reached")
            return False

        return True

    def should_exit_position(self, symbol: str, position: Dict[str, Any]) -> bool:
        """Determine if should exit position"""
        # Always exit if signal says sell
        return True


if __name__ == "__main__":
    # Example usage
    bot = MomentumBot(
        symbols=["AAPL", "MSFT", "GOOGL", "TSLA", "NVDA"],
        lookback_period=20,
        roc_threshold=2.0,
        ma_period=50,
        max_position_size=1000.0,
        stop_loss_pct=0.03,
        take_profit_pct=0.06,
        update_interval=300  # 5 minutes
    )

    bot.start()
