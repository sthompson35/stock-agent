#!/usr/bin/env python3
"""
Unit tests for ML models and prediction components
"""

import sys
import unittest
from pathlib import Path
from unittest.mock import Mock, patch

import numpy as np
import pandas as pd

# Add src to path
sys.path.insert(0, str(Path(__file__).parent / 'src'))

from models import (
    BacktestingEngine,
    PredictionEngine,
    PricePredictionModel,
    RiskAssessmentModel,
)
from models.backtesting import BacktestResult


class TestPricePredictionModel(unittest.TestCase):
    """Test cases for PricePredictionModel class"""

    def setUp(self):
        """Set up test fixtures"""
        self.model = PricePredictionModel()

        # Create sample training data
        np.random.seed(42)
        self.sample_data = pd.DataFrame({
            'close': 100 + np.random.randn(100).cumsum(),
            'volume': np.random.randint(100000, 1000000, 100),
            'returns': np.random.randn(100) * 0.02,
            'sma_20': 100 + np.random.randn(100),
            'rsi': np.random.uniform(0, 100, 100),
            'macd': np.random.randn(100),
            'bb_upper': 105 + np.random.randn(100),
            'bb_lower': 95 + np.random.randn(100)
        })

        self.target = (self.sample_data['close'].shift(-1) > self.sample_data['close']).astype(int)

    def test_initialization(self):
        """Test model initialization"""
        self.assertIsNotNone(self.model.scaler)
        self.assertFalse(self.model.is_trained)
        # Model is lazy loaded, so initially None
        self.assertIsNone(self.model.model)

    def test_prepare_features(self):
        """Test feature preparation"""
        features = self.model.prepare_features(self.sample_data)

        self.assertIsInstance(features, pd.DataFrame)
        self.assertIn('close', features.columns)
        self.assertIn('volume', features.columns)
        self.assertIn('returns', features.columns)

    def test_train_model(self):
        """Test model training"""
        # Train model
        self.model.train(self.sample_data.dropna())

        self.assertTrue(self.model.is_trained)
        self.assertIsNotNone(self.model.feature_columns)

    def test_predict(self):
        """Test prediction"""
        # First train the model
        self.model.train(self.sample_data.dropna())

        # Test prediction
        predictions = self.model.predict(self.sample_data)

        self.assertIsInstance(predictions, np.ndarray)
        self.assertGreater(len(predictions), 0)
        self.assertTrue(all(0 <= p <= 1 for p in predictions))

    def test_evaluate_model(self):
        """Test model evaluation"""
        # Train model first
        self.model.train(self.sample_data.dropna())

        # Evaluate
        metrics = self.model.evaluate(self.sample_data.dropna())

        self.assertIsInstance(metrics, dict)
        self.assertIn('accuracy', metrics)
        self.assertIn('precision', metrics)
        self.assertIn('recall', metrics)
        self.assertIn('f1_score', metrics)

    def test_save_load_model(self):
        """Test saving and loading model"""
        # Train model first
        self.model.train(self.sample_data.dropna())

        # Save model
        model_path = 'test_model.pkl'
        scaler_path = 'test_scaler.pkl'
        self.model.save_model(model_path, scaler_path)

        # Create new model and load
        new_model = PricePredictionModel()
        new_model.load_model(model_path, scaler_path)

        self.assertTrue(new_model.is_trained)
        self.assertEqual(self.model.feature_columns, new_model.feature_columns)

        # Clean up
        Path(model_path).unlink(missing_ok=True)
        Path(scaler_path).unlink(missing_ok=True)

class TestRiskAssessmentModel(unittest.TestCase):
    """Test cases for RiskAssessmentModel class"""

    def setUp(self):
        """Set up test fixtures"""
        self.model = RiskAssessmentModel()

        # Create sample data
        np.random.seed(42)
        self.sample_data = pd.DataFrame({
            'close': 100 + np.random.randn(100).cumsum(),
            'high': 105 + np.random.randn(100).cumsum(),
            'low': 95 + np.random.randn(100).cumsum(),
            'volume': np.random.randint(100000, 1000000, 100),
            'returns': np.random.randn(100) * 0.02,
            'volatility': np.random.uniform(0.1, 0.5, 100),
            'sharpe_ratio': np.random.uniform(-2, 3, 100),
            'max_drawdown': np.random.uniform(0, 0.3, 100),
            'beta': np.random.uniform(0.5, 1.5, 100),
            'var_95': np.random.uniform(0.02, 0.1, 100),
            'position_size': np.random.uniform(0.01, 0.1, 100)
        })

        self.target = (self.sample_data['max_drawdown'] > 0.15).astype(int)

    def test_initialization(self):
        """Test model initialization"""
        self.assertIsNotNone(self.model.model)
        self.assertIsNotNone(self.model.scaler)
        self.assertFalse(self.model.is_trained)

    def test_train_model(self):
        """Test model training"""
        self.model.train(self.sample_data.dropna())

        self.assertTrue(self.model.is_trained)

    def test_predict_risk(self):
        """Test risk prediction"""
        # Train first
        self.model.train(self.sample_data.dropna())

        # Test prediction
        risk_score = self.model.assess_risk(self.sample_data)
        self.assertIsInstance(risk_score, float)
        self.assertGreaterEqual(risk_score, 0.0)
        self.assertLessEqual(risk_score, 1.0)

class TestPredictionEngine(unittest.TestCase):
    """Test cases for PredictionEngine class"""

    def setUp(self):
        """Set up test fixtures"""
        self.engine = PredictionEngine()

    def test_initialization(self):
        """Test prediction engine initialization"""
        self.assertIsNotNone(self.engine.price_model)
        self.assertIsNotNone(self.engine.risk_model)
        self.assertIsNotNone(self.engine.db_manager)

    @patch('models.prediction_engine.DatabaseManager')
    def test_predict_price(self, mock_db):
        """Test price prediction"""
        mock_db_instance = Mock()
        mock_db.return_value = mock_db_instance

        # Mock data
        mock_data = pd.DataFrame({
            'close': [100, 101, 102, 103, 104, 105, 106, 107, 108, 109],
            'volume': [1000000, 1100000, 1200000, 1300000, 1400000, 1500000, 1600000, 1700000, 1800000, 1900000],
            'returns': [0.01, 0.02, 0.03, 0.04, 0.05, 0.06, 0.07, 0.08, 0.09, 0.10],
            'sma_20': [98, 99, 100, 101, 102, 103, 104, 105, 106, 107],
            'rsi': [50, 55, 60, 65, 70, 75, 80, 85, 90, 95],
            'macd': [0.1, 0.2, 0.3, 0.4, 0.5, 0.6, 0.7, 0.8, 0.9, 1.0],
            'bb_upper': [105, 106, 107, 108, 109, 110, 111, 112, 113, 114],
            'bb_lower': [95, 96, 97, 98, 99, 100, 101, 102, 103, 104]
        })
        mock_db_instance.get_stock_prices.return_value = mock_data

        # Mock model prediction
        with patch.object(self.engine.price_model, 'predict') as mock_predict:
            # Ensure model is marked as trained
            self.engine.price_model.is_trained = True
            mock_predict.return_value = np.array([0.6])

            result = self.engine.predict_price('AAPL')

            self.assertIsInstance(result, dict)
            self.assertIn('predicted_price', result)
            self.assertIn('confidence', result)
            self.assertIn('current_price', result)

    @patch('models.prediction_engine.DatabaseManager')
    @patch('models.prediction_engine.DataFetcher')
    def test_assess_risk(self, mock_data_fetcher, mock_db):
        """Test risk assessment"""
        mock_db_instance = Mock()
        mock_db.return_value = mock_db_instance

        mock_data_fetcher_instance = Mock()
        mock_data_fetcher.return_value = mock_data_fetcher_instance

        # Mock historical data (realistic data with variation for risk calculations)
        import numpy as np
        np.random.seed(42)  # For reproducible results
        base_price = 100
        dates = pd.date_range('2023-01-01', periods=600, freq='D')
        price_changes = np.random.normal(0, 0.02, 600)  # 2% daily volatility
        prices = base_price * np.cumprod(1 + price_changes)
        
        mock_historical_data = pd.DataFrame({
            'close': prices,
            'volume': np.random.randint(1000000, 5000000, 600),
            'open': prices * (1 + np.random.normal(0, 0.005, 600)),  # Small gap from previous close
            'high': prices * (1 + np.random.uniform(0, 0.02, 600)),  # Higher than close
            'low': prices * (1 - np.random.uniform(0, 0.02, 600))   # Lower than close
        }, index=dates)
        mock_data_fetcher_instance.get_historical_data.return_value = mock_historical_data

        # Mock portfolio data
        mock_portfolio = {
            'total_value': 100000,
            'positions': [
                {'symbol': 'AAPL', 'quantity': 100, 'current_price': 150},
                {'symbol': 'MSFT', 'quantity': 50, 'current_price': 300}
            ]
        }
        mock_db_instance.get_portfolio.return_value = mock_portfolio

        # Mock the risk model training
        with patch.object(self.engine.risk_model, 'train') as mock_train:
            mock_train.return_value = {'r2_score': 0.8, 'mse': 0.01}
            self.engine.risk_model.is_trained = True

            result = self.engine.assess_risk('AAPL')

        self.assertIsInstance(result, dict)
        self.assertIn('risk_score', result)
        self.assertIn('risk_level', result)
        self.assertIn('model_metrics', result)

    @patch('models.prediction_engine.DatabaseManager')
    @patch('models.prediction_engine.DataFetcher')
    def test_generate_trading_signal(self, mock_data_fetcher, mock_db):
        """Test trading signal generation"""
        mock_db_instance = Mock()
        mock_db.return_value = mock_db_instance

        mock_data_fetcher_instance = Mock()
        mock_data_fetcher.return_value = mock_data_fetcher_instance

        # Mock historical data (realistic data with variation for risk calculations)
        import numpy as np
        np.random.seed(42)  # For reproducible results
        base_price = 100
        dates = pd.date_range('2023-01-01', periods=600, freq='D')
        price_changes = np.random.normal(0, 0.02, 600)  # 2% daily volatility
        prices = base_price * np.cumprod(1 + price_changes)
        
        mock_historical_data = pd.DataFrame({
            'close': prices,
            'volume': np.random.randint(1000000, 5000000, 600),
            'open': prices * (1 + np.random.normal(0, 0.005, 600)),  # Small gap from previous close
            'high': prices * (1 + np.random.uniform(0, 0.02, 600)),  # Higher than close
            'low': prices * (1 - np.random.uniform(0, 0.02, 600))   # Lower than close
        }, index=dates)
        mock_data_fetcher_instance.get_historical_data.return_value = mock_historical_data

        # Mock portfolio data
        mock_portfolio = {
            'total_value': 100000,
            'positions': [
                {'symbol': 'AAPL', 'quantity': 100, 'current_price': 150},
                {'symbol': 'MSFT', 'quantity': 50, 'current_price': 300}
            ]
        }
        mock_db_instance.get_portfolio.return_value = mock_portfolio

        # Ensure models are marked as trained and mock training
        self.engine.price_model.is_trained = True
        with patch.object(self.engine.risk_model, 'train') as mock_train:
            mock_train.return_value = {'r2_score': 0.8, 'mse': 0.01}
            self.engine.risk_model.is_trained = True

            # Mock predict_price to return a valid result
            with patch.object(self.engine, 'predict_price') as mock_predict:
                mock_predict.return_value = {
                    'predicted_price': 155.0,
                    'confidence': 0.8,
                    'current_price': 150.0,
                    'price_change_pct': 0.033  # 3.3% increase
                }

                signal = self.engine.generate_trading_signal('AAPL')

        self.assertIsInstance(signal, dict)
        self.assertIn('signal', signal)
        self.assertIn('strength', signal)
        self.assertIn('position_size', signal)

class TestBacktestingEngine(unittest.TestCase):
    """Test cases for BacktestingEngine class"""

    def setUp(self):
        """Set up test fixtures"""
        self.engine = BacktestingEngine()

        # Create sample data
        dates = pd.date_range('2023-01-01', periods=100)
        self.sample_data = pd.DataFrame({
            'close': 100 + np.sin(np.arange(100) * 0.1) * 10,
            'volume': np.random.randint(100000, 1000000, 100)
        }, index=dates)

    def test_initialization(self):
        """Test backtesting engine initialization"""
        self.assertIsNotNone(self.engine.prediction_engine)

    @patch('data.data_fetcher.DataFetcher')
    def test_run_backtest_momentum_strategy(self, mock_data_fetcher):
        """Test running backtest with momentum strategy"""
        from datetime import datetime

        # Mock data
        dates = pd.date_range('2023-01-01', periods=100)
        mock_data = pd.DataFrame({
            'close': 100 + np.sin(np.arange(100) * 0.1) * 10,
            'volume': np.random.randint(100000, 1000000, 100)
        }, index=dates)
        
        # Mock the data fetcher instance and its method
        mock_instance = Mock()
        mock_instance.get_historical_data.return_value = mock_data
        mock_data_fetcher.return_value = mock_instance
        
        # Also patch the method on the engine's data_fetcher
        self.engine.data_fetcher = mock_instance

        start_date = datetime(2023, 1, 1)
        end_date = datetime(2023, 4, 1)

        results = self.engine.run_backtest('AAPL', 'momentum', start_date, end_date)

        self.assertIsInstance(results, BacktestResult)
        self.assertEqual(results.symbol, 'AAPL')
        self.assertEqual(results.strategy_name, 'momentum')
        self.assertIsInstance(results.total_return, (int, float))
        self.assertIsInstance(results.sharpe_ratio, (int, float))
        self.assertIsInstance(results.max_drawdown, (int, float))
        self.assertIsInstance(results.win_rate, (int, float))

    @patch('data.data_fetcher.DataFetcher')
    def test_run_backtest_mean_reversion_strategy(self, mock_data_fetcher):
        """Test running backtest with mean reversion strategy"""
        from datetime import datetime

        # Mock data
        dates = pd.date_range('2023-01-01', periods=100)
        mock_data = pd.DataFrame({
            'close': 100 + np.sin(np.arange(100) * 0.1) * 10,
            'volume': np.random.randint(100000, 1000000, 100)
        }, index=dates)
        
        # Mock the data fetcher instance and its method
        mock_instance = Mock()
        mock_instance.get_historical_data.return_value = mock_data
        mock_data_fetcher.return_value = mock_instance
        
        # Also patch the method on the engine's data_fetcher
        self.engine.data_fetcher = mock_instance

        start_date = datetime(2023, 1, 1)
        end_date = datetime(2023, 4, 1)

        results = self.engine.run_backtest('AAPL', 'mean_reversion', start_date, end_date)

        self.assertIsInstance(results, BacktestResult)
        self.assertEqual(results.symbol, 'AAPL')
        self.assertEqual(results.strategy_name, 'mean_reversion')
        self.assertIsInstance(results.total_return, (int, float))
        self.assertIsInstance(results.sharpe_ratio, (int, float))
        self.assertIsInstance(results.max_drawdown, (int, float))
        self.assertIsInstance(results.win_rate, (int, float))

if __name__ == '__main__':
    # Setup logging for tests
    import logging
    logging.basicConfig(level=logging.WARNING)

    # Run tests
    unittest.main()
