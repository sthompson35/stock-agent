from typing import Any, Dict, Tuple

import numpy as np
import pandas as pd

from config.logging_config import get_logger

logger = get_logger(__name__)


class TechnicalIndicators:
    """Custom technical indicators"""

    def __init__(self):
        pass

    def calculate_ichimoku_cloud(
        self,
        data_or_high,
        low=None,
        close=None,
        tenkan_period: int = 9,
        kijun_period: int = 26,
        senkou_span_b_period: int = 52,
        displacement: int = 26,
    ):
        """Calculate Ichimoku Cloud indicators"""
        # Handle DataFrame input
        if isinstance(data_or_high, pd.DataFrame) and low is None:
            df = data_or_high
            high = df["high"] if "high" in df.columns else df.iloc[:, 1]
            low = df["low"] if "low" in df.columns else df.iloc[:, 2]
            close = df["close"] if "close" in df.columns else df.iloc[:, 3]
        else:
            high = data_or_high
            # low and close should be provided

        indicators = {}

        # Tenkan-sen (Conversion Line)
        tenkan_high = high.rolling(window=tenkan_period).max()
        tenkan_low = low.rolling(window=tenkan_period).min()
        indicators["tenkan_sen"] = (tenkan_high + tenkan_low) / 2

        # Kijun-sen (Base Line)
        kijun_high = high.rolling(window=kijun_period).max()
        kijun_low = low.rolling(window=kijun_period).min()
        indicators["kijun_sen"] = (kijun_high + kijun_low) / 2

        # Senkou Span A (Leading Span A)
        indicators["senkou_span_a"] = (
            (indicators["tenkan_sen"] + indicators["kijun_sen"]) / 2
        ).shift(displacement)

        # Senkou Span B (Leading Span B)
        senkou_high = high.rolling(window=senkou_span_b_period).max()
        senkou_low = low.rolling(window=senkou_span_b_period).min()
        indicators["senkou_span_b"] = ((senkou_high + senkou_low) / 2).shift(
            displacement
        )

        # Chikou Span (Lagging Span)
        indicators["chikou_span"] = close.shift(-displacement)

        # Return as tuple for backward compatibility
        return (
            indicators["tenkan_sen"],
            indicators["kijun_sen"],
            indicators["senkou_span_a"],
            indicators["senkou_span_b"],
            indicators["chikou_span"],
        )

    def calculate_keltner_channels(
        self,
        data_or_high,
        low=None,
        close=None,
        period: int = 20,
        multiplier: float = 2.0,
    ):
        """Calculate Keltner Channels"""
        # Handle DataFrame input
        if isinstance(data_or_high, pd.DataFrame) and low is None:
            df = data_or_high
            high = df["high"] if "high" in df.columns else df.iloc[:, 1]
            low = df["low"] if "low" in df.columns else df.iloc[:, 2]
            close = df["close"] if "close" in df.columns else df.iloc[:, 3]
        else:
            high = data_or_high
            # low and close should be provided

        indicators = {}

        # Typical Price
        typical_price = (high + low + close) / 3

        # Center line (EMA of Typical Price)
        indicators["keltner_middle"] = typical_price.ewm(
            span=period, adjust=False
        ).mean()

        # ATR calculation for bands
        tr = self._calculate_true_range(high, low, close)
        atr = tr.ewm(span=period, adjust=False).mean()

        indicators["keltner_upper"] = indicators["keltner_middle"] + (atr * multiplier)
        indicators["keltner_lower"] = indicators["keltner_middle"] - (atr * multiplier)

        # Return as tuple for backward compatibility
        return (
            indicators["keltner_upper"],
            indicators["keltner_middle"],
            indicators["keltner_lower"],
        )

    def calculate_vortex_indicator(
        self, high: pd.Series, low: pd.Series, close: pd.Series, period: int = 14
    ) -> Dict[str, pd.Series]:
        """Calculate Vortex Indicator"""
        indicators = {}

        # True Range
        tr = self._calculate_true_range(high, low, close)

        # VM+ and VM-
        vm_plus = abs(high - low.shift(1))
        vm_minus = abs(low - high.shift(1))

        # Sum over period
        tr_sum = tr.rolling(window=period).sum()
        vm_plus_sum = vm_plus.rolling(window=period).sum()
        vm_minus_sum = vm_minus.rolling(window=period).sum()

        # Vortex lines
        indicators["vi_plus"] = vm_plus_sum / tr_sum
        indicators["vi_minus"] = vm_minus_sum / tr_sum

        return indicators

    def calculate_chande_momentum_oscillator(
        self, close: pd.Series, period: int = 20
    ) -> pd.Series:
        """Calculate Chande Momentum Oscillator"""
        # Calculate momentum
        momentum = close.diff()

        # Separate positive and negative momentum
        positive_momentum = momentum.where(momentum > 0, 0)
        negative_momentum = -momentum.where(momentum < 0, 0)

        # Sum over period
        sum_positive = positive_momentum.rolling(window=period).sum()
        sum_negative = negative_momentum.rolling(window=period).sum()

        # CMO calculation
        cmo = 100 * (sum_positive - sum_negative) / (sum_positive + sum_negative)

        return cmo

    def calculate_ultimate_oscillator(
        self,
        data_or_high,
        low=None,
        close=None,
        short_period: int = 7,
        medium_period: int = 14,
        long_period: int = 28,
    ):
        """Calculate Ultimate Oscillator"""
        # Handle DataFrame input
        if isinstance(data_or_high, pd.DataFrame) and low is None:
            df = data_or_high
            high = df["high"] if "high" in df.columns else df.iloc[:, 1]
            low = df["low"] if "low" in df.columns else df.iloc[:, 2]
            close = df["close"] if "close" in df.columns else df.iloc[:, 3]
        else:
            high = data_or_high
            # low and close should be provided

        # Buying Pressure (BP)
        bp = close - pd.concat([low, close.shift(1)], axis=1).min(axis=1)

        # True Range
        tr = self._calculate_true_range(high, low, close)

        # Average over different periods (avoid division by zero)
        tr_short_sum = tr.rolling(window=short_period).sum()
        tr_medium_sum = tr.rolling(window=medium_period).sum()
        tr_long_sum = tr.rolling(window=long_period).sum()

        avg_bp_short = bp.rolling(window=short_period).sum() / tr_short_sum.replace(
            0, 1
        )
        avg_bp_medium = bp.rolling(window=medium_period).sum() / tr_medium_sum.replace(
            0, 1
        )
        avg_bp_long = bp.rolling(window=long_period).sum() / tr_long_sum.replace(0, 1)

        # Ultimate Oscillator (clip to 0-100 range)
        uo = 100 * (4 * avg_bp_short + 2 * avg_bp_medium + avg_bp_long) / 7
        uo = uo.clip(0, 100)

        return uo

    def calculate_money_flow_index(
        self,
        high: pd.Series,
        low: pd.Series,
        close: pd.Series,
        volume: pd.Series,
        period: int = 14,
    ) -> pd.Series:
        """Calculate Money Flow Index"""
        # Typical Price
        typical_price = (high + low + close) / 3

        # Raw Money Flow
        raw_money_flow = typical_price * volume

        # Money Flow Ratio
        positive_flow = raw_money_flow.where(typical_price > typical_price.shift(1), 0)
        negative_flow = raw_money_flow.where(typical_price < typical_price.shift(1), 0)

        positive_mf = positive_flow.rolling(window=period).sum()
        negative_mf = negative_flow.rolling(window=period).sum()

        money_flow_ratio = positive_mf / negative_mf

        # Money Flow Index
        mfi = 100 - (100 / (1 + money_flow_ratio))

        return mfi

    def calculate_force_index(
        self, close: pd.Series, volume: pd.Series, period: int = 13
    ) -> pd.Series:
        """Calculate Force Index"""
        # Force Index = (Close - Close_prev) * Volume
        force_index = (close - close.shift(1)) * volume

        # Exponential moving average
        force_index_ema = force_index.ewm(span=period, adjust=False).mean()

        return force_index_ema

    def calculate_elder_ray_index(
        self, high: pd.Series, low: pd.Series, close: pd.Series, period: int = 13
    ) -> Dict[str, pd.Series]:
        """Calculate Elder Ray Index (Bull Power and Bear Power)"""
        indicators = {}

        # EMA of close
        ema = close.ewm(span=period, adjust=False).mean()

        # Bull Power
        indicators["bull_power"] = high - ema

        # Bear Power
        indicators["bear_power"] = low - ema

        return indicators

    def calculate_trix(
        self, close: pd.Series, period: int = 15
    ) -> Tuple[pd.Series, pd.Series]:
        """Calculate TRIX (Triple Exponential Average)"""
        # Triple exponential smoothing
        ema1 = close.ewm(span=period, adjust=False).mean()
        ema2 = ema1.ewm(span=period, adjust=False).mean()
        ema3 = ema2.ewm(span=period, adjust=False).mean()

        # TRIX
        trix = (ema3 - ema3.shift(1)) / ema3.shift(1) * 100

        # TRIX signal (EMA of TRIX)
        trix_signal = trix.ewm(span=period, adjust=False).mean()

        return trix, trix_signal

    def calculate_kst_oscillator(
        self,
        close: pd.Series,
        r1: int = 10,
        r2: int = 15,
        r3: int = 20,
        r4: int = 30,
        n1: int = 10,
        n2: int = 10,
        n3: int = 10,
        n4: int = 15,
    ) -> pd.Series:
        """Calculate Know Sure Thing (KST) Oscillator"""
        # Rate of change for different periods
        roc1 = close.pct_change(periods=r1) * 100
        roc2 = close.pct_change(periods=r2) * 100
        roc3 = close.pct_change(periods=r3) * 100
        roc4 = close.pct_change(periods=r4) * 100

        # Smooth with simple moving averages
        kst1 = roc1.rolling(window=n1).mean()
        kst2 = roc2.rolling(window=n2).mean()
        kst3 = roc3.rolling(window=n3).mean()
        kst4 = roc4.rolling(window=n4).mean()

        # KST formula
        kst = kst1 + 2 * kst2 + 3 * kst3 + 4 * kst4

        return kst

    def calculate_detrended_price_oscillator(
        self, close: pd.Series, period: int = 20
    ) -> pd.Series:
        """Calculate Detrended Price Oscillator"""
        # Long-term moving average
        ma = close.rolling(window=period).mean()

        # DPO
        dpo = close - ma.shift(period // 2 + 1)

        return dpo

    def calculate_schaff_trend_cycle(
        self,
        close: pd.Series,
        cycle: int = 10,
        short_cycle: int = 23,
        long_cycle: int = 50,
    ) -> pd.Series:
        """Calculate Schaff Trend Cycle"""
        # MACD of close
        ema_short = close.ewm(span=short_cycle, adjust=False).mean()
        ema_long = close.ewm(span=long_cycle, adjust=False).mean()
        macd = ema_short - ema_long

        # Cycle values
        cycle_max = macd.rolling(window=cycle).max()
        cycle_min = macd.rolling(window=cycle).min()

        # Stochastic of MACD
        stoch_macd = 100 * (macd - cycle_min) / (cycle_max - cycle_min)

        # Smooth the stochastic
        stc = stoch_macd.ewm(span=short_cycle, adjust=False).mean()

        return stc

    def calculate_fractal_dimension(
        self, close: pd.Series, window: int = 20
    ) -> pd.Series:
        """Calculate Fractal Dimension Index"""
        fd_values = []

        for i in range(window, len(close)):
            # Get window of prices
            window_prices = close.iloc[i - window : i]

            # Calculate ratio of total length to straight line distance
            total_length = sum(
                abs(window_prices.iloc[j + 1] - window_prices.iloc[j])
                for j in range(len(window_prices) - 1)
            )
            straight_distance = abs(window_prices.iloc[-1] - window_prices.iloc[0])

            if straight_distance > 0:
                # Fractal dimension (simplified)
                fd = 1 + np.log(total_length / straight_distance) / np.log(window)
            else:
                fd = 1.0

            fd_values.append(fd)

        # Pad with NaN for initial values
        fd_series = pd.Series([np.nan] * window + fd_values, index=close.index)

        return fd_series

    def _calculate_true_range(
        self, high: pd.Series, low: pd.Series, close: pd.Series
    ) -> pd.Series:
        """Calculate True Range"""
        tr1 = high - low
        tr2 = abs(high - close.shift(1))
        tr3 = abs(low - close.shift(1))

        tr = pd.concat([tr1, tr2, tr3], axis=1).max(axis=1)
        return tr

    def calculate_composite_indicator(self, df: pd.DataFrame) -> pd.Series:
        """Calculate a composite indicator combining multiple signals"""
        indicators = []

        # RSI (normalized to 0-1 scale)
        if "rsi" in df.columns:
            rsi_norm = (df["rsi"] - 30) / 40  # 30-70 range normalized
            indicators.append(rsi_norm)

        # MACD histogram
        if "macd_hist" in df.columns:
            macd_norm = df["macd_hist"] / df["macd_hist"].rolling(20).std()
            indicators.append(macd_norm)

        # Bollinger Band position
        if all(col in df.columns for col in ["bb_upper", "bb_lower", "close"]):
            bb_position = (df["close"] - df["bb_lower"]) / (
                df["bb_upper"] - df["bb_lower"]
            )
            bb_norm = 2 * (bb_position - 0.5)  # -1 to 1 scale
            indicators.append(bb_norm)

        # Volume ratio
        if "volume" in df.columns:
            volume_sma = df["volume"].rolling(20).mean()
            volume_ratio = df["volume"] / volume_sma
            volume_norm = (volume_ratio - 1) / 2  # Normalize around 1
            indicators.append(volume_norm)

        if indicators:
            # Average all indicators
            composite = pd.concat(indicators, axis=1).mean(axis=1)
            return composite

        return pd.Series(index=df.index, dtype=float)

    # Alias methods for backward compatibility with tests
    def calculate_cmo(self, close: pd.Series, period: int = 20) -> pd.Series:
        """Alias for calculate_chande_momentum_oscillator"""
        return self.calculate_chande_momentum_oscillator(close, period)

    def calculate_vortex(self, data, period: int = 14):
        """Alias for calculate_vortex_indicator that handles DataFrame input"""
        if isinstance(data, pd.DataFrame):
            high = data["high"] if "high" in data.columns else data.iloc[:, 1]
            low = data["low"] if "low" in data.columns else data.iloc[:, 2]
            close = data["close"] if "close" in data.columns else data.iloc[:, 3]
        else:
            # Assume separate series passed as tuple
            high, low, close = data
        result = self.calculate_vortex_indicator(high, low, close, period)
        return result["vi_plus"], result["vi_minus"]

    def get_composite_signals(self, df: pd.DataFrame) -> Dict[str, Any]:
        """Alias for calculate_composite_indicator with signal interpretation"""
        composite = self.calculate_composite_indicator(df)

        # Generate signals based on composite indicator
        signals = {}
        signals["composite_score"] = composite
        signals["bullish_signal"] = composite > 0.5
        signals["bearish_signal"] = composite < -0.5
        signals["neutral_signal"] = (composite >= -0.5) & (composite <= 0.5)
        signals["ichimoku_signal"] = pd.Series(
            [False] * len(df), index=df.index
        )  # Placeholder
        signals["keltner_signal"] = pd.Series(
            [False] * len(df), index=df.index
        )  # Placeholder
        signals["ultimate_signal"] = pd.Series(
            [False] * len(df), index=df.index
        )  # Placeholder
        signals["vortex_signal"] = pd.Series(
            [False] * len(df), index=df.index
        )  # Placeholder

        # Determine overall signal
        bullish_count = signals["bullish_signal"].sum()
        bearish_count = signals["bearish_signal"].sum()
        if bullish_count > bearish_count:
            signals["overall_signal"] = "bullish"
        elif bearish_count > bullish_count:
            signals["overall_signal"] = "bearish"
        else:
            signals["overall_signal"] = "neutral"

        return signals
