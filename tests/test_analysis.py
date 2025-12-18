#!/usr/bin/env python3
"""
Unit tests for analysis modules
"""

import sys
import unittest
from pathlib import Path

import numpy as np
import pandas as pd

# Add src to path
sys.path.insert(0, str(Path(__file__).parent / 'src'))

from analysis import (
    FundamentalAnalysis,
    PatternRecognition,
    TechnicalAnalysis,
    TechnicalIndicators,
)


class TestTechnicalAnalysis(unittest.TestCase):
    """Test cases for TechnicalAnalysis class"""

    def setUp(self):
        """Set up test fixtures"""
        self.ta = TechnicalAnalysis()

        # Create sample data
        dates = pd.date_range('2023-01-01', periods=100)
        np.random.seed(42)
        self.sample_data = pd.DataFrame({
            'open': 100 + np.random.randn(100).cumsum(),
            'high': 105 + np.random.randn(100).cumsum(),
            'low': 95 + np.random.randn(100).cumsum(),
            'close': 100 + np.random.randn(100).cumsum(),
            'volume': np.random.randint(100000, 1000000, 100)
        }, index=dates)

    def test_calculate_sma(self):
        """Test Simple Moving Average calculation"""
        sma = self.ta.calculate_sma(self.sample_data['close'], 20)

        self.assertEqual(len(sma), len(self.sample_data))
        self.assertTrue(pd.isna(sma.iloc[0:19]).all())  # First 19 should be NaN
        self.assertFalse(pd.isna(sma.iloc[19]))  # 20th should not be NaN

    def test_calculate_rsi(self):
        """Test RSI calculation"""
        rsi = self.ta.calculate_rsi(self.sample_data['close'])

        self.assertEqual(len(rsi), len(self.sample_data))
        # RSI should be between 0 and 100
        valid_rsi = rsi.dropna()
        self.assertTrue((valid_rsi >= 0).all() and (valid_rsi <= 100).all())

    def test_calculate_macd(self):
        """Test MACD calculation"""
        macd, signal, histogram = self.ta.calculate_macd(self.sample_data['close'])

        self.assertEqual(len(macd), len(self.sample_data))
        self.assertEqual(len(signal), len(self.sample_data))
        self.assertEqual(len(histogram), len(self.sample_data))

    def test_calculate_bollinger_bands(self):
        """Test Bollinger Bands calculation"""
        upper, middle, lower = self.ta.calculate_bollinger_bands(self.sample_data['close'])

        self.assertEqual(len(upper), len(self.sample_data))
        self.assertEqual(len(middle), len(self.sample_data))
        self.assertEqual(len(lower), len(self.sample_data))

        # Upper should be above middle, middle above lower
        upper.dropna()
        self.assertTrue((upper.dropna() >= middle.dropna()).all())
        self.assertTrue((middle.dropna() >= lower.dropna()).all())

    def test_generate_signals(self):
        """Test signal generation"""
        signals = self.ta.generate_signals(self.sample_data)

        expected_columns = ['sma_signal', 'rsi_signal', 'macd_signal', 'bb_signal', 'stoch_signal']
        for col in expected_columns:
            self.assertIn(col, signals.columns)

        self.assertEqual(len(signals), len(self.sample_data))

class TestFundamentalAnalysis(unittest.TestCase):
    """Test cases for FundamentalAnalysis class"""

    def setUp(self):
        """Set up test fixtures"""
        self.fa = FundamentalAnalysis()

        # Sample fundamental data
        self.sample_fundamentals = {
            'market_cap': 1000000000,
            'total_revenue': 500000000,
            'net_income': 100000000,
            'total_assets': 2000000000,
            'total_liabilities': 800000000,
            'cash_and_equivalents': 200000000,
            'total_debt': 300000000,
            'shareholders_equity': 1200000000,
            'free_cash_flow': 80000000,
            'earnings_per_share': 5.0,
            'book_value_per_share': 25.0,
            'dividends_per_share': 1.5
        }

    def test_calculate_pe_ratio(self):
        """Test P/E ratio calculation"""
        pe_ratio = self.fa.calculate_pe_ratio(50.0, self.sample_fundamentals['earnings_per_share'])

        expected_pe = 50.0 / 5.0  # 10.0
        self.assertEqual(pe_ratio, expected_pe)

    def test_calculate_pb_ratio(self):
        """Test P/B ratio calculation"""
        pb_ratio = self.fa.calculate_pb_ratio(30.0, self.sample_fundamentals['book_value_per_share'])

        expected_pb = 30.0 / 25.0  # 1.2
        self.assertEqual(pb_ratio, expected_pb)

    def test_calculate_debt_to_equity(self):
        """Test debt-to-equity ratio calculation"""
        dte = self.fa.calculate_debt_to_equity(
            self.sample_fundamentals['total_debt'],
            self.sample_fundamentals['shareholders_equity']
        )

        expected_dte = 300000000 / 1200000000  # 0.25
        self.assertAlmostEqual(dte, expected_dte, places=5)

    def test_calculate_roe(self):
        """Test ROE calculation"""
        roe = self.fa.calculate_roe(
            self.sample_fundamentals['net_income'],
            self.sample_fundamentals['shareholders_equity']
        )

        expected_roe = 100000000 / 1200000000  # 0.0833
        self.assertAlmostEqual(roe, expected_roe, places=5)

    def test_calculate_intrinsic_value_dcf(self):
        """Test DCF intrinsic value calculation"""
        intrinsic_value = self.fa.calculate_intrinsic_value_dcf(
            self.sample_fundamentals['free_cash_flow'],
            growth_rate=0.05,
            discount_rate=0.10,
            num_years=5
        )

        self.assertGreater(intrinsic_value, 0)

    def test_get_valuation_score(self):
        """Test valuation score calculation"""
        score = self.fa.get_valuation_score(self.sample_fundamentals)

        self.assertIsInstance(score, dict)
        self.assertIn('overall_score', score)
        self.assertIn('recommendation', score)

    def test_get_quality_score(self):
        """Test quality score calculation"""
        score = self.fa.get_quality_score(self.sample_fundamentals)

        self.assertIsInstance(score, dict)
        self.assertIn('overall_score', score)
        self.assertIn('recommendation', score)

class TestPatternRecognition(unittest.TestCase):
    """Test cases for PatternRecognition class"""

    def setUp(self):
        """Set up test fixtures"""
        self.pr = PatternRecognition()

        # Create sample data for pattern testing
        dates = pd.date_range('2023-01-01', periods=50)
        self.sample_data = pd.DataFrame({
            'open': 100 + np.sin(np.arange(50) * 0.2) * 5,
            'high': 105 + np.sin(np.arange(50) * 0.2) * 5 + 2,
            'low': 95 + np.sin(np.arange(50) * 0.2) * 5 - 2,
            'close': 100 + np.sin(np.arange(50) * 0.2) * 5,
            'volume': np.random.randint(100000, 1000000, 50)
        }, index=dates)

    def test_detect_double_top(self):
        """Test double top pattern detection"""
        pattern = self.pr.detect_double_top(self.sample_data)

        self.assertIsInstance(pattern, dict)
        self.assertIn('detected', pattern)
        self.assertIn('confidence', pattern)

    def test_detect_head_and_shoulders(self):
        """Test head and shoulders pattern detection"""
        pattern = self.pr.detect_head_and_shoulders(self.sample_data)

        self.assertIsInstance(pattern, dict)
        self.assertIn('detected', pattern)
        self.assertIn('confidence', pattern)

    def test_detect_triangle(self):
        """Test triangle pattern detection"""
        pattern = self.pr.detect_triangle(self.sample_data)

        self.assertIsInstance(pattern, dict)
        self.assertIn('detected', pattern)
        self.assertIn('confidence', pattern)

    def test_detect_flags_pennants(self):
        """Test flags and pennants pattern detection"""
        pattern = self.pr.detect_flags_pennants(self.sample_data)

        self.assertIsInstance(pattern, dict)
        self.assertIn('detected', pattern)
        self.assertIn('confidence', pattern)

    def test_detect_candlestick_patterns(self):
        """Test candlestick pattern detection"""
        patterns = self.pr.detect_candlestick_patterns(self.sample_data)

        self.assertIsInstance(patterns, dict)
        self.assertIn('doji', patterns)
        self.assertIn('hammer', patterns)
        self.assertIn('shooting_star', patterns)

    def test_get_pattern_signals(self):
        """Test getting pattern-based signals"""
        signals = self.pr.get_pattern_signals(self.sample_data)

        self.assertIsInstance(signals, dict)
        self.assertIn('bullish_patterns', signals)
        self.assertIn('bearish_patterns', signals)
        self.assertIn('overall_signal', signals)

class TestTechnicalIndicators(unittest.TestCase):
    """Test cases for TechnicalIndicators class"""

    def setUp(self):
        """Set up test fixtures"""
        self.ti = TechnicalIndicators()

        # Create sample data
        dates = pd.date_range('2023-01-01', periods=100)
        np.random.seed(42)
        self.sample_data = pd.DataFrame({
            'open': 100 + np.random.randn(100).cumsum(),
            'high': 105 + np.random.randn(100).cumsum(),
            'low': 95 + np.random.randn(100).cumsum(),
            'close': 100 + np.random.randn(100).cumsum(),
            'volume': np.random.randint(100000, 1000000, 100)
        }, index=dates)

    def test_calculate_ichimoku_cloud(self):
        """Test Ichimoku Cloud calculation"""
        tenkan_sen, kijun_sen, senkou_span_a, senkou_span_b, chikou_span = \
            self.ti.calculate_ichimoku_cloud(self.sample_data)

        self.assertEqual(len(tenkan_sen), len(self.sample_data))
        self.assertEqual(len(kijun_sen), len(self.sample_data))
        self.assertEqual(len(senkou_span_a), len(self.sample_data))
        self.assertEqual(len(senkou_span_b), len(self.sample_data))
        self.assertEqual(len(chikou_span), len(self.sample_data))

    def test_calculate_keltner_channels(self):
        """Test Keltner Channels calculation"""
        upper, middle, lower = self.ti.calculate_keltner_channels(self.sample_data)

        self.assertEqual(len(upper), len(self.sample_data))
        self.assertEqual(len(middle), len(self.sample_data))
        self.assertEqual(len(lower), len(self.sample_data))

    def test_calculate_vortex(self):
        """Test Vortex indicator calculation"""
        vortex_pos, vortex_neg = self.ti.calculate_vortex(self.sample_data)

        self.assertEqual(len(vortex_pos), len(self.sample_data))
        self.assertEqual(len(vortex_neg), len(self.sample_data))

    def test_calculate_cmo(self):
        """Test Chande Momentum Oscillator calculation"""
        cmo = self.ti.calculate_cmo(self.sample_data['close'])

        self.assertEqual(len(cmo), len(self.sample_data))
        # CMO should be between -100 and 100
        valid_cmo = cmo.dropna()
        self.assertTrue((valid_cmo >= -100).all() and (valid_cmo <= 100).all())

    def test_calculate_ultimate_oscillator(self):
        """Test Ultimate Oscillator calculation"""
        uo = self.ti.calculate_ultimate_oscillator(self.sample_data)

        self.assertEqual(len(uo), len(self.sample_data))
        # UO should be between 0 and 100
        valid_uo = uo.dropna()
        self.assertTrue((valid_uo >= 0).all() and (valid_uo <= 100).all())

    def test_get_composite_signals(self):
        """Test composite signal generation"""
        signals = self.ti.get_composite_signals(self.sample_data)

        self.assertIsInstance(signals, dict)
        self.assertIn('ichimoku_signal', signals)
        self.assertIn('keltner_signal', signals)
        self.assertIn('vortex_signal', signals)
        self.assertIn('overall_signal', signals)

if __name__ == '__main__':
    # Setup logging for tests
    import logging
    logging.basicConfig(level=logging.WARNING)

    # Run tests
    unittest.main()
