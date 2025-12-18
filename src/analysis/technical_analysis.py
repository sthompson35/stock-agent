from typing import Any, Dict, List, Tuple

import numpy as np
import pandas as pd
import talib

from config.logging_config import get_logger

logger = get_logger(__name__)


class TechnicalAnalysis:
    """Technical analysis indicators and tools"""

    def __init__(self):
        pass

    def calculate_sma(self, prices: pd.Series, period: int = 20) -> pd.Series:
        """Simple Moving Average"""
        return prices.rolling(window=period).mean()

    def calculate_ema(self, prices: pd.Series, period: int = 20) -> pd.Series:
        """Exponential Moving Average"""
        return prices.ewm(span=period, adjust=False).mean()

    def calculate_rsi(self, prices: pd.Series, period: int = 14) -> pd.Series:
        """Relative Strength Index"""
        try:
            rsi = talib.RSI(prices.values, timeperiod=period)
            return pd.Series(rsi, index=prices.index)
        except:
            # Fallback implementation
            delta = prices.diff()
            gain = (delta.where(delta > 0, 0)).rolling(window=period).mean()
            loss = (-delta.where(delta < 0, 0)).rolling(window=period).mean()
            rs = gain / loss
            rsi = 100 - (100 / (1 + rs))
            return rsi

    def calculate_macd(
        self,
        prices: pd.Series,
        fast_period: int = 12,
        slow_period: int = 26,
        signal_period: int = 9,
    ) -> Tuple[pd.Series, pd.Series, pd.Series]:
        """MACD (Moving Average Convergence Divergence)"""
        try:
            macd, macdsignal, macdhist = talib.MACD(
                prices.values,
                fastperiod=fast_period,
                slowperiod=slow_period,
                signalperiod=signal_period,
            )
            return (
                pd.Series(macd, index=prices.index),
                pd.Series(macdsignal, index=prices.index),
                pd.Series(macdhist, index=prices.index),
            )
        except:
            # Fallback implementation
            ema_fast = self.calculate_ema(prices, fast_period)
            ema_slow = self.calculate_ema(prices, slow_period)
            macd = ema_fast - ema_slow
            signal = self.calculate_ema(macd, signal_period)
            hist = macd - signal
            return macd, signal, hist

    def calculate_bollinger_bands(
        self, prices: pd.Series, period: int = 20, std_dev: float = 2.0
    ) -> Tuple[pd.Series, pd.Series, pd.Series]:
        """Bollinger Bands"""
        sma = self.calculate_sma(prices, period)
        std = prices.rolling(window=period).std()
        upper_band = sma + (std * std_dev)
        lower_band = sma - (std * std_dev)
        return upper_band, sma, lower_band

    def calculate_stochastic(
        self,
        high: pd.Series,
        low: pd.Series,
        close: pd.Series,
        k_period: int = 14,
        d_period: int = 3,
    ) -> Tuple[pd.Series, pd.Series]:
        """Stochastic Oscillator"""
        try:
            slowk, slowd = talib.STOCH(
                high.values,
                low.values,
                close.values,
                fastk_period=k_period,
                slowk_period=3,
                slowd_period=d_period,
            )
            return pd.Series(slowk, index=close.index), pd.Series(
                slowd, index=close.index
            )
        except:
            # Fallback implementation
            lowest_low = low.rolling(window=k_period).min()
            highest_high = high.rolling(window=k_period).max()
            k_percent = 100 * ((close - lowest_low) / (highest_high - lowest_low))
            d_percent = k_percent.rolling(window=d_period).mean()
            return k_percent, d_percent

    def calculate_adx(
        self, high: pd.Series, low: pd.Series, close: pd.Series, period: int = 14
    ) -> pd.Series:
        """Average Directional Index"""
        try:
            adx = talib.ADX(high.values, low.values, close.values, timeperiod=period)
            return pd.Series(adx, index=close.index)
        except:
            # Simplified ADX calculation
            plus_dm = high.diff()
            minus_dm = low.diff()

            plus_dm = plus_dm.where((plus_dm > minus_dm) & (plus_dm > 0), 0)
            minus_dm = minus_dm.where((minus_dm > plus_dm) & (minus_dm > 0), 0)

            tr = self._calculate_true_range(high, low, close)
            atr = tr.rolling(window=period).mean()

            plus_di = 100 * (plus_dm.rolling(window=period).mean() / atr)
            minus_di = 100 * (minus_dm.rolling(window=period).mean() / atr)

            dx = 100 * abs(plus_di - minus_di) / (plus_di + minus_di)
            adx = dx.rolling(window=period).mean()

            return adx

    def _calculate_true_range(
        self, high: pd.Series, low: pd.Series, close: pd.Series
    ) -> pd.Series:
        """Calculate True Range"""
        hl = high - low
        hc = abs(high - close.shift(1))
        lc = abs(low - close.shift(1))
        tr = pd.concat([hl, hc, lc], axis=1).max(axis=1)
        return tr

    def calculate_volume_indicators(
        self, volume: pd.Series, close: pd.Series
    ) -> Dict[str, pd.Series]:
        """Volume-based indicators"""
        indicators = {}

        # Volume Moving Average
        indicators["volume_sma"] = self.calculate_sma(volume, 20)

        # On-Balance Volume (OBV)
        obv = pd.Series(index=close.index, dtype=float)
        obv.iloc[0] = volume.iloc[0]

        for i in range(1, len(close)):
            if close.iloc[i] > close.iloc[i - 1]:
                obv.iloc[i] = obv.iloc[i - 1] + volume.iloc[i]
            elif close.iloc[i] < close.iloc[i - 1]:
                obv.iloc[i] = obv.iloc[i - 1] - volume.iloc[i]
            else:
                obv.iloc[i] = obv.iloc[i - 1]

        indicators["obv"] = obv

        # Volume Rate of Change
        indicators["volume_roc"] = volume.pct_change(periods=12) * 100

        return indicators

    def detect_support_resistance(
        self, prices: pd.Series, window: int = 20, threshold: float = 0.02
    ) -> Tuple[List[float], List[float]]:
        """Detect support and resistance levels"""
        supports = []
        resistances = []

        for i in range(window, len(prices) - window):
            window_prices = prices.iloc[i - window : i + window]

            current_price = prices.iloc[i]
            window_max = window_prices.max()
            window_min = window_prices.min()

            # Check for resistance (local maximum)
            if abs(current_price - window_max) / window_max < threshold:
                if current_price not in resistances:
                    resistances.append(current_price)

            # Check for support (local minimum)
            if abs(current_price - window_min) / window_min < threshold:
                if current_price not in supports:
                    supports.append(current_price)

        return supports, resistances

    def calculate_fibonacci_levels(self, high: float, low: float) -> Dict[str, float]:
        """Calculate Fibonacci retracement levels"""
        diff = high - low

        levels = {
            "0.0%": low,
            "23.6%": low + diff * 0.236,
            "38.2%": low + diff * 0.382,
            "50.0%": low + diff * 0.5,
            "61.8%": low + diff * 0.618,
            "78.6%": low + diff * 0.786,
            "100.0%": high,
        }

        return levels

    def analyze_trend(
        self, prices: pd.Series, short_period: int = 20, long_period: int = 50
    ) -> Dict[str, Any]:
        """Analyze price trend"""
        short_ma = self.calculate_sma(prices, short_period)
        long_ma = self.calculate_sma(prices, long_period)

        current_short = short_ma.iloc[-1]
        current_long = long_ma.iloc[-1]
        prev_short = short_ma.iloc[-2] if len(short_ma) > 1 else current_short
        prev_long = long_ma.iloc[-2] if len(long_ma) > 1 else current_long

        # Trend determination
        if current_short > current_long and prev_short <= prev_long:
            trend = "bullish"
        elif current_short < current_long and prev_short >= prev_long:
            trend = "bearish"
        elif current_short > current_long:
            trend = "strong_bullish"
        elif current_short < current_long:
            trend = "strong_bearish"
        else:
            trend = "sideways"

        # Trend strength
        ma_diff = abs(current_short - current_long) / current_long
        strength = (
            "weak" if ma_diff < 0.02 else "moderate" if ma_diff < 0.05 else "strong"
        )

        return {
            "trend": trend,
            "strength": strength,
            "short_ma": current_short,
            "long_ma": current_long,
            "ma_diff_percent": ma_diff * 100,
        }

    def generate_signals(self, df: pd.DataFrame) -> pd.DataFrame:
        """Generate trading signals based on technical indicators"""
        signals = pd.DataFrame(index=df.index)

        # RSI signals
        rsi = self.calculate_rsi(df["close"])
        signals["rsi_overbought"] = rsi > 70
        signals["rsi_oversold"] = rsi < 30
        signals["rsi_signal"] = signals["rsi_oversold"].astype(int) - signals[
            "rsi_overbought"
        ].astype(int)

        # MACD signals
        macd, signal, hist = self.calculate_macd(df["close"])
        signals["macd_crossover"] = (macd > signal) & (macd.shift(1) <= signal.shift(1))
        signals["macd_crossunder"] = (macd < signal) & (
            macd.shift(1) >= signal.shift(1)
        )
        signals["macd_signal"] = signals["macd_crossover"].astype(int) - signals[
            "macd_crossunder"
        ].astype(int)

        # Bollinger Band signals
        upper, middle, lower = self.calculate_bollinger_bands(df["close"])
        signals["bb_upper_touch"] = df["close"] >= upper * 0.995
        signals["bb_lower_touch"] = df["close"] <= lower * 1.005
        signals["bb_signal"] = signals["bb_lower_touch"].astype(int) - signals[
            "bb_upper_touch"
        ].astype(int)

        # Stochastic signals
        if "high" in df.columns and "low" in df.columns:
            stoch_k, stoch_d = self.calculate_stochastic(
                df["high"], df["low"], df["close"]
            )
            signals["stoch_overbought"] = stoch_k > 80
            signals["stoch_oversold"] = stoch_k < 20
            signals["stoch_signal"] = signals["stoch_oversold"].astype(int) - signals[
                "stoch_overbought"
            ].astype(int)

        # Moving average signals
        sma_20 = self.calculate_sma(df["close"], 20)
        sma_50 = self.calculate_sma(df["close"], 50)
        signals["ma_crossover"] = (sma_20 > sma_50) & (
            sma_20.shift(1) <= sma_50.shift(1)
        )
        signals["ma_crossunder"] = (sma_20 < sma_50) & (
            sma_20.shift(1) >= sma_50.shift(1)
        )
        signals["sma_signal"] = signals["ma_crossover"].astype(int) - signals[
            "ma_crossunder"
        ].astype(int)

        # Volume signals
        volume_sma = self.calculate_sma(df["volume"], 20)
        signals["high_volume"] = df["volume"] > volume_sma * 1.5

        return signals

    def calculate_technical_score(self, df: pd.DataFrame) -> float:
        """Calculate overall technical score (-1 to 1)"""
        if len(df) < 50:
            return 0.0

        scores = []

        # RSI score
        rsi = self.calculate_rsi(df["close"])
        rsi_score = (50 - rsi.iloc[-1]) / 50  # Positive when oversold
        scores.append(rsi_score)

        # MACD score
        macd, signal, hist = self.calculate_macd(df["close"])
        macd_score = 1 if hist.iloc[-1] > 0 else -1
        scores.append(macd_score)

        # Trend score
        trend_analysis = self.analyze_trend(df["close"])
        trend_score = 1 if "bullish" in trend_analysis["trend"] else -1
        scores.append(trend_score)

        # Bollinger Band position
        upper, middle, lower = self.calculate_bollinger_bands(df["close"])
        bb_position = (df["close"].iloc[-1] - lower.iloc[-1]) / (
            upper.iloc[-1] - lower.iloc[-1]
        )
        bb_score = 2 * (bb_position - 0.5)  # -1 at lower band, +1 at upper band
        scores.append(bb_score)

        # Average score
        final_score = np.mean(scores)
        return np.clip(final_score, -1, 1)

    def calculate_all_indicators(self, df: pd.DataFrame) -> Dict[str, Any]:
        """Calculate all technical indicators for the given data"""
        try:
            if df.empty or "close" not in df.columns:
                return {}

            close_prices = df["close"]

            indicators = {}

            # Basic price indicators
            indicators["sma_20"] = (
                self.calculate_sma(close_prices, 20).iloc[-1]
                if len(close_prices) >= 20
                else None
            )
            indicators["sma_50"] = (
                self.calculate_sma(close_prices, 50).iloc[-1]
                if len(close_prices) >= 50
                else None
            )
            indicators["ema_12"] = (
                self.calculate_ema(close_prices, 12).iloc[-1]
                if len(close_prices) >= 12
                else None
            )
            indicators["ema_26"] = (
                self.calculate_ema(close_prices, 26).iloc[-1]
                if len(close_prices) >= 26
                else None
            )

            # RSI
            indicators["rsi"] = (
                self.calculate_rsi(close_prices, 14).iloc[-1]
                if len(close_prices) >= 14
                else None
            )

            # MACD
            if len(close_prices) >= 26:
                macd, signal, hist = self.calculate_macd(close_prices)
                indicators["macd"] = {
                    "macd": macd.iloc[-1],
                    "signal": signal.iloc[-1],
                    "histogram": hist.iloc[-1],
                }
            else:
                indicators["macd"] = None

            # Bollinger Bands
            if len(close_prices) >= 20:
                upper, middle, lower = self.calculate_bollinger_bands(close_prices)
                indicators["bollinger_bands"] = {
                    "upper": upper.iloc[-1],
                    "middle": middle.iloc[-1],
                    "lower": lower.iloc[-1],
                }
            else:
                indicators["bollinger_bands"] = None

            # Volume indicators (if volume data exists)
            if "volume" in df.columns and len(df["volume"]) >= 20:
                indicators["volume_sma"] = self.calculate_sma(df["volume"], 20).iloc[-1]
            else:
                indicators["volume_sma"] = None

            return indicators

        except Exception as e:
            logger.error(f"Error calculating all indicators: {str(e)}")
            return {}
