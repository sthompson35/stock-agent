from typing import Any, Dict, List, Tuple

import numpy as np
import pandas as pd
from scipy.signal import find_peaks

from config.logging_config import get_logger

logger = get_logger(__name__)


class PatternRecognition:
    """Chart pattern recognition and analysis"""

    def __init__(self):
        pass

    def find_double_top(
        self, prices: pd.Series, window: int = 20, tolerance: float = 0.02
    ) -> List[Dict[str, Any]]:
        """Find double top patterns"""
        patterns = []

        peaks, _ = find_peaks(prices.values, distance=window)

        for i in range(len(peaks) - 1):
            peak1_idx = peaks[i]
            peak2_idx = peaks[i + 1]

            peak1_price = prices.iloc[peak1_idx]
            peak2_price = prices.iloc[peak2_idx]

            # Check if peaks are at similar levels
            if abs(peak1_price - peak2_price) / peak1_price <= tolerance:
                # Find valley between peaks
                valley_prices = prices.iloc[peak1_idx:peak2_idx]
                valley_prices.idxmin()
                valley_price = valley_prices.min()

                # Calculate pattern metrics
                neckline = valley_price
                target = neckline - (peak1_price - neckline)

                pattern = {
                    "pattern": "double_top",
                    "start_idx": peak1_idx,
                    "end_idx": peak2_idx,
                    "peak1_price": peak1_price,
                    "peak2_price": peak2_price,
                    "neckline": neckline,
                    "target_price": target,
                    "confidence": self._calculate_pattern_confidence(
                        prices, peak1_idx, peak2_idx
                    ),
                    "volume": self._check_volume_confirmation(
                        prices, peak1_idx, peak2_idx
                    ),
                }

                patterns.append(pattern)

        return patterns

    def find_double_bottom(
        self, prices: pd.Series, window: int = 20, tolerance: float = 0.02
    ) -> List[Dict[str, Any]]:
        """Find double bottom patterns"""
        patterns = []

        # Find troughs (inverse peaks)
        troughs, _ = find_peaks(-prices.values, distance=window)

        for i in range(len(troughs) - 1):
            trough1_idx = troughs[i]
            trough2_idx = troughs[i + 1]

            trough1_price = prices.iloc[trough1_idx]
            trough2_price = prices.iloc[trough2_idx]

            # Check if troughs are at similar levels
            if abs(trough1_price - trough2_price) / trough1_price <= tolerance:
                # Find peak between troughs
                peak_prices = prices.iloc[trough1_idx:trough2_idx]
                peak_prices.idxmax()
                peak_price = peak_prices.max()

                # Calculate pattern metrics
                neckline = peak_price
                target = neckline + (neckline - trough1_price)

                pattern = {
                    "pattern": "double_bottom",
                    "start_idx": trough1_idx,
                    "end_idx": trough2_idx,
                    "trough1_price": trough1_price,
                    "trough2_price": trough2_price,
                    "neckline": neckline,
                    "target_price": target,
                    "confidence": self._calculate_pattern_confidence(
                        prices, trough1_idx, trough2_idx
                    ),
                    "volume": self._check_volume_confirmation(
                        prices, trough1_idx, trough2_idx
                    ),
                }

                patterns.append(pattern)

        return patterns

    def find_head_and_shoulders(
        self, prices: pd.Series, window: int = 30
    ) -> List[Dict[str, Any]]:
        """Find head and shoulders patterns"""
        patterns = []

        peaks, _ = find_peaks(prices.values, distance=window // 2)

        if len(peaks) < 3:
            return patterns

        for i in range(len(peaks) - 2):
            left_shoulder_idx = peaks[i]
            head_idx = peaks[i + 1]
            right_shoulder_idx = peaks[i + 2]

            left_shoulder = prices.iloc[left_shoulder_idx]
            head = prices.iloc[head_idx]
            right_shoulder = prices.iloc[right_shoulder_idx]

            # Check head and shoulders structure
            if (
                head > left_shoulder
                and head > right_shoulder
                and abs(left_shoulder - right_shoulder) / left_shoulder <= 0.05
            ):  # Shoulders similar

                # Find neckline (troughs between shoulders and head)
                left_trough = prices.iloc[left_shoulder_idx:head_idx].min()
                right_trough = prices.iloc[head_idx:right_shoulder_idx].min()
                neckline = (left_trough + right_trough) / 2

                target = neckline - (head - neckline)

                pattern = {
                    "pattern": "head_and_shoulders",
                    "left_shoulder_idx": left_shoulder_idx,
                    "head_idx": head_idx,
                    "right_shoulder_idx": right_shoulder_idx,
                    "left_shoulder_price": left_shoulder,
                    "head_price": head,
                    "right_shoulder_price": right_shoulder,
                    "neckline": neckline,
                    "target_price": target,
                    "confidence": self._calculate_hns_confidence(
                        prices, left_shoulder_idx, right_shoulder_idx
                    ),
                    "volume": self._check_volume_confirmation(
                        prices, left_shoulder_idx, right_shoulder_idx
                    ),
                }

                patterns.append(pattern)

        return patterns

    def find_triangles(
        self, high: pd.Series, low: pd.Series, window: int = 30
    ) -> List[Dict[str, Any]]:
        """Find triangle patterns (ascending, descending, symmetrical)"""
        patterns = []

        for i in range(window, len(high) - window):
            # Get price data for the window
            highs = high.iloc[i - window : i + window]
            lows = low.iloc[i - window : i + window]

            # Calculate trend lines
            upper_trend = self._calculate_trend_line(highs.index, highs.values)
            lower_trend = self._calculate_trend_line(lows.index, lows.values)

            # Check for triangle patterns
            if self._is_ascending_triangle(upper_trend, lower_trend):
                pattern_type = "ascending_triangle"
            elif self._is_descending_triangle(upper_trend, lower_trend):
                pattern_type = "descending_triangle"
            elif self._is_symmetrical_triangle(upper_trend, lower_trend):
                pattern_type = "symmetrical_triangle"
            else:
                continue

            # Calculate breakout target
            height = highs.max() - lows.min()
            target = (
                highs.iloc[-1] + height
                if pattern_type == "ascending_triangle"
                else highs.iloc[-1] - height
            )

            pattern = {
                "pattern": pattern_type,
                "start_idx": i - window,
                "end_idx": i + window,
                "upper_trend": upper_trend,
                "lower_trend": lower_trend,
                "target_price": target,
                "confidence": self._calculate_triangle_confidence(highs, lows),
                "volume": "unknown",  # Would need volume data
            }

            patterns.append(pattern)

        return patterns

    def find_flags_pennants(
        self, prices: pd.Series, window: int = 20
    ) -> List[Dict[str, Any]]:
        """Find flag and pennant patterns"""
        patterns = []

        for i in range(window, len(prices) - window):
            # Look for strong move followed by consolidation
            prior_move = prices.iloc[i - window : i]
            consolidation = prices.iloc[i : i + window]

            # Check for flagpole (strong move)
            flagpole_move = (
                abs(prior_move.iloc[-1] - prior_move.iloc[0]) / prior_move.iloc[0]
            )

            if flagpole_move < 0.05:  # Less than 5% move
                continue

            # Check consolidation characteristics
            consolidation_high = consolidation.max()
            consolidation_low = consolidation.min()
            consolidation_range = (
                consolidation_high - consolidation_low
            ) / consolidation_low

            if consolidation_range > 0.10:  # Too volatile for consolidation
                continue

            # Determine pattern type
            trend_direction = (
                "bullish" if prior_move.iloc[-1] > prior_move.iloc[0] else "bearish"
            )

            # Calculate trend lines for consolidation
            cons_high_trend = self._calculate_trend_line(
                consolidation.index, consolidation.values
            )
            cons_low_trend = self._calculate_trend_line(
                consolidation.index, consolidation.values[::-1]
            )

            if self._is_parallel_channels(cons_high_trend, cons_low_trend):
                pattern_type = "flag"
            else:
                pattern_type = "pennant"

            # Calculate target
            flagpole_height = abs(prior_move.iloc[-1] - prior_move.iloc[0])
            target = (
                consolidation.iloc[-1] + flagpole_height
                if trend_direction == "bullish"
                else consolidation.iloc[-1] - flagpole_height
            )

            pattern = {
                "pattern": pattern_type,
                "trend_direction": trend_direction,
                "start_idx": i - window,
                "end_idx": i + window,
                "flagpole_height": flagpole_height,
                "target_price": target,
                "confidence": self._calculate_flag_confidence(consolidation),
                "volume": "unknown",
            }

            patterns.append(pattern)

        return patterns

    def find_candlestick_patterns(
        self, open_prices: pd.Series, high: pd.Series, low: pd.Series, close: pd.Series
    ) -> List[Dict[str, Any]]:
        """Find Japanese candlestick patterns"""
        patterns = []

        for i in range(1, len(close)):
            o = open_prices.iloc[i]
            h = high.iloc[i]
            l = low.iloc[i]
            c = close.iloc[i]

            body = abs(o - c)
            upper_shadow = h - max(o, c)
            lower_shadow = min(o, c) - l
            total_range = h - l

            # Doji
            if body / total_range < 0.1:
                patterns.append(
                    {
                        "pattern": "doji",
                        "index": i,
                        "confidence": 0.8,
                        "signal": "indecision",
                    }
                )

            # Hammer
            elif lower_shadow > 2 * body and upper_shadow < body:
                patterns.append(
                    {
                        "pattern": "hammer",
                        "index": i,
                        "confidence": 0.7,
                        "signal": "bullish_reversal" if c > o else "bearish_reversal",
                    }
                )

            # Shooting Star
            elif upper_shadow > 2 * body and lower_shadow < body:
                patterns.append(
                    {
                        "pattern": "shooting_star",
                        "index": i,
                        "confidence": 0.7,
                        "signal": "bearish_reversal",
                    }
                )

            # Engulfing patterns
            if i > 0:
                prev_o = open_prices.iloc[i - 1]
                prev_c = close.iloc[i - 1]

                # Bullish engulfing
                if c > o and prev_c < prev_o and c > prev_o and o < prev_c:
                    patterns.append(
                        {
                            "pattern": "bullish_engulfing",
                            "index": i,
                            "confidence": 0.8,
                            "signal": "bullish_reversal",
                        }
                    )

                # Bearish engulfing
                elif c < o and prev_c > prev_o and c < prev_o and o > prev_c:
                    patterns.append(
                        {
                            "pattern": "bearish_engulfing",
                            "index": i,
                            "confidence": 0.8,
                            "signal": "bearish_reversal",
                        }
                    )

        return patterns

    def _calculate_pattern_confidence(
        self, prices: pd.Series, start_idx: int, end_idx: int
    ) -> float:
        """Calculate confidence score for a pattern"""
        pattern_prices = prices.iloc[start_idx : end_idx + 1]

        # Volume of price movement
        pattern_prices.max() - pattern_prices.min()
        avg_price = pattern_prices.mean()

        # Pattern clarity (lower volatility is better)
        volatility = pattern_prices.std() / avg_price

        # Pattern duration (longer patterns are more significant)
        duration = end_idx - start_idx

        # Combine factors
        confidence = 1.0 / (1.0 + volatility)  # Lower volatility = higher confidence
        confidence *= min(duration / 20, 1.0)  # Longer duration = higher confidence

        return min(confidence, 1.0)

    def _calculate_hns_confidence(
        self, prices: pd.Series, start_idx: int, end_idx: int
    ) -> float:
        """Calculate confidence for head and shoulders pattern"""
        pattern_prices = prices.iloc[start_idx : end_idx + 1]

        # Check symmetry of shoulders
        peaks = []
        for i in range(1, len(pattern_prices) - 1):
            if (
                pattern_prices.iloc[i] > pattern_prices.iloc[i - 1]
                and pattern_prices.iloc[i] > pattern_prices.iloc[i + 1]
            ):
                peaks.append((i, pattern_prices.iloc[i]))

        if len(peaks) >= 3:
            shoulder_diff = abs(peaks[0][1] - peaks[2][1]) / peaks[0][1]
            symmetry_score = 1.0 / (1.0 + shoulder_diff)
            return symmetry_score

        return 0.5

    def _calculate_triangle_confidence(
        self, highs: pd.Series, lows: pd.Series
    ) -> float:
        """Calculate confidence for triangle patterns"""
        # Check how well prices fit the trend lines
        # This is a simplified implementation
        return 0.7

    def _calculate_flag_confidence(self, consolidation: pd.Series) -> float:
        """Calculate confidence for flag patterns"""
        # Check consolidation characteristics
        consolidation_range = (
            consolidation.max() - consolidation.min()
        ) / consolidation.mean()
        return 1.0 / (1.0 + consolidation_range)

    def _calculate_trend_line(
        self, x_values: pd.Series, y_values: np.ndarray
    ) -> Tuple[float, float]:
        """Calculate trend line slope and intercept"""
        x = np.arange(len(x_values))
        slope, intercept = np.polyfit(x, y_values, 1)
        return slope, intercept

    def _is_ascending_triangle(
        self, upper_trend: Tuple[float, float], lower_trend: Tuple[float, float]
    ) -> bool:
        """Check if trend lines form an ascending triangle"""
        upper_slope, _ = upper_trend
        lower_slope, _ = lower_trend
        return abs(upper_slope) < 0.001 and lower_slope > 0.001

    def _is_descending_triangle(
        self, upper_trend: Tuple[float, float], lower_trend: Tuple[float, float]
    ) -> bool:
        """Check if trend lines form a descending triangle"""
        upper_slope, _ = upper_trend
        lower_slope, _ = lower_trend
        return upper_slope < -0.001 and abs(lower_slope) < 0.001

    def _is_symmetrical_triangle(
        self, upper_trend: Tuple[float, float], lower_trend: Tuple[float, float]
    ) -> bool:
        """Check if trend lines form a symmetrical triangle"""
        upper_slope, _ = upper_trend
        lower_slope, _ = lower_trend
        return (
            upper_slope < 0
            and lower_slope > 0
            and abs(upper_slope + lower_slope) < 0.01
        )

    def _is_parallel_channels(
        self, trend1: Tuple[float, float], trend2: Tuple[float, float]
    ) -> bool:
        """Check if two trend lines are parallel"""
        slope1, _ = trend1
        slope2, _ = trend2
        return abs(slope1 - slope2) < 0.01

    def _check_volume_confirmation(
        self, prices: pd.Series, start_idx: int, end_idx: int
    ) -> str:
        """Check volume confirmation for patterns"""
        # This would require volume data
        # For now, return unknown
        return "unknown"

    def analyze_all_patterns(self, df: pd.DataFrame) -> Dict[str, List[Dict[str, Any]]]:
        """Analyze all patterns in the data"""
        patterns = {}

        # Price patterns
        patterns["double_tops"] = self.find_double_top(df["close"])
        patterns["double_bottoms"] = self.find_double_bottom(df["close"])
        patterns["head_shoulders"] = self.find_head_and_shoulders(df["close"])
        patterns["triangles"] = self.find_triangles(df["high"], df["low"])
        patterns["flags_pennants"] = self.find_flags_pennants(df["close"])

        # Candlestick patterns
        patterns["candlesticks"] = self.find_candlestick_patterns(
            df["open"], df["high"], df["low"], df["close"]
        )

        return patterns

    # Alias methods for backward compatibility with tests
    def detect_double_top(self, data, **kwargs):
        """Alias for find_double_top"""
        if isinstance(data, pd.DataFrame):
            prices = data["close"] if "close" in data.columns else data.iloc[:, 0]
        else:
            prices = data
        patterns = self.find_double_top(prices, **kwargs)
        return {
            "detected": len(patterns) > 0,
            "confidence": patterns[0]["confidence"] if patterns else 0.0,
        }

    def detect_head_and_shoulders(self, data, **kwargs):
        """Alias for find_head_and_shoulders"""
        if isinstance(data, pd.DataFrame):
            prices = data["close"] if "close" in data.columns else data.iloc[:, 0]
        else:
            prices = data
        patterns = self.find_head_and_shoulders(prices, **kwargs)
        return {
            "detected": len(patterns) > 0,
            "confidence": patterns[0]["confidence"] if patterns else 0.0,
        }

    def detect_triangle(self, data, **kwargs):
        """Alias for find_triangles"""
        if isinstance(data, pd.DataFrame):
            highs = data["high"] if "high" in data.columns else data.iloc[:, 1]
            lows = data["low"] if "low" in data.columns else data.iloc[:, 2]
        else:
            highs = data[1]  # Assume OHLC order
            lows = data[2]
        patterns = self.find_triangles(highs, lows, **kwargs)
        return {
            "detected": len(patterns) > 0,
            "confidence": patterns[0]["confidence"] if patterns else 0.0,
        }

    def detect_flags_pennants(self, data, **kwargs):
        """Alias for find_flags_pennants"""
        if isinstance(data, pd.DataFrame):
            prices = data["close"] if "close" in data.columns else data.iloc[:, 0]
        else:
            prices = data
        patterns = self.find_flags_pennants(prices, **kwargs)
        return {
            "detected": len(patterns) > 0,
            "confidence": patterns[0]["confidence"] if patterns else 0.0,
        }

    def detect_candlestick_patterns(self, data, **kwargs):
        """Alias for find_candlestick_patterns"""
        if isinstance(data, pd.DataFrame):
            patterns_list = self.find_candlestick_patterns(
                data["open"], data["high"], data["low"], data["close"], **kwargs
            )
        else:
            # Assume separate series
            patterns_list = self.find_candlestick_patterns(
                data[0], data[1], data[2], data[3], **kwargs
            )

        # Convert list to dict format expected by tests
        patterns_dict = {"doji": [], "hammer": [], "shooting_star": []}
        for pattern in patterns_list:
            pattern_name = pattern.get("pattern", "unknown")
            if pattern_name in patterns_dict:
                patterns_dict[pattern_name].append(pattern)

        return patterns_dict

    def get_pattern_signals(self, df: pd.DataFrame) -> Dict[str, Any]:
        """Alias for analyze_all_patterns with test-compatible output"""
        patterns = self.analyze_all_patterns(df)

        # Convert to test-expected format
        bullish_patterns = []
        bearish_patterns = []

        # Categorize patterns
        for pattern_list in patterns.values():
            for pattern in pattern_list:
                if isinstance(pattern, dict) and "pattern" in pattern:
                    pattern_name = pattern["pattern"]
                    if any(
                        word in pattern_name.lower()
                        for word in ["double_bottom", "hammer", "bullish"]
                    ):
                        bullish_patterns.append(pattern)
                    elif any(
                        word in pattern_name.lower()
                        for word in ["double_top", "shooting_star", "bearish"]
                    ):
                        bearish_patterns.append(pattern)

        # Determine overall signal
        if len(bullish_patterns) > len(bearish_patterns):
            overall_signal = "bullish"
        elif len(bearish_patterns) > len(bullish_patterns):
            overall_signal = "bearish"
        else:
            overall_signal = "neutral"

        return {
            "bullish_patterns": bullish_patterns,
            "bearish_patterns": bearish_patterns,
            "overall_signal": overall_signal,
        }
