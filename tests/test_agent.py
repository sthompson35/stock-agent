#!/usr/bin/env python3
"""
Unit tests for the Stock Agent core components
"""

import sys
import unittest
from pathlib import Path
from unittest.mock import Mock, patch

import pandas as pd

# Add src to path
sys.path.insert(0, str(Path(__file__).parent / 'src'))

from agent import DecisionEngine, StockAgent, StrategyManager
from agent.decision_engine import DecisionContext
from utils import DataValidator


class TestStockAgent(unittest.TestCase):
    """Test cases for StockAgent class"""

    def setUp(self):
        """Set up test fixtures"""
        self.agent = StockAgent()

    def test_initialization(self):
        """Test agent initialization"""
        self.assertIsNotNone(self.agent.decision_engine)
        self.assertIsNotNone(self.agent.strategy_manager)
        self.assertIsNotNone(self.agent.portfolio_manager)
        self.assertIsNotNone(self.agent.risk_manager)
        self.assertFalse(self.agent.is_running)

    @patch('agent.stock_agent.DatabaseManager')
    def test_start_agent(self, mock_db):
        """Test starting the agent"""
        mock_db_instance = Mock()
        mock_db.return_value = mock_db_instance

        with patch.object(self.agent, '_perform_trading_cycle') as mock_cycle:
            self.agent.start()
            self.assertTrue(self.agent.is_running)
            mock_cycle.assert_called_once()

    def test_stop_agent(self):
        """Test stopping the agent"""
        self.agent.is_running = True
        self.agent.stop()
        self.assertFalse(self.agent.is_running)

    def test_get_status(self):
        """Test getting agent status"""
        status = self.agent.get_status()
        self.assertIn('is_running', status)
        self.assertIn('last_update', status)
        self.assertIn('portfolio_value', status)

class TestDecisionEngine(unittest.TestCase):
    """Test cases for DecisionEngine class"""

    def setUp(self):
        """Set up test fixtures"""
        self.engine = DecisionEngine()

    def test_initialization(self):
        """Test decision engine initialization"""
        self.assertIsNotNone(self.engine.technical_analysis)
        self.assertIsNotNone(self.engine.fundamental_analysis)
        self.assertIsNotNone(self.engine.sentiment_analyzer)
        self.assertIsNotNone(self.engine.prediction_engine)

    def test_make_decision_buy_signal(self):
        """Test making buy decision"""
        # Mock context gathering
        with patch.object(self.engine, '_gather_decision_context') as mock_context:
            # Create mock context
            mock_context.return_value = DecisionContext(
                symbol='AAPL',
                current_price=150.0,
                market_data=pd.DataFrame({'close': [100, 110, 120, 130, 140, 150]}),
                technical_indicators={},
                fundamental_data={},
                sentiment_data={},
                ml_prediction={},
                risk_assessment={},
                market_conditions={"trend": "bullish", "volatility": "medium"}
            )

            # Mock analysis results
            with patch.object(self.engine, '_analyze_technical_signals') as mock_tech:
                with patch.object(self.engine, '_analyze_fundamental_signals') as mock_fund:
                    with patch.object(self.engine, '_analyze_sentiment_signals') as mock_sent:
                        with patch.object(self.engine, '_analyze_ml_signals') as mock_ml:
                            with patch.object(self.engine, '_analyze_risk') as mock_risk:
                                mock_tech.return_value = {'signal': 'BUY', 'confidence': 0.8}
                                mock_fund.return_value = {'signal': 'BUY', 'confidence': 0.7}
                                mock_sent.return_value = {'signal': 'BUY', 'confidence': 0.6}
                                mock_ml.return_value = {'signal': 'BUY', 'confidence': 0.9}
                                mock_risk.return_value = {'signal': 'BUY', 'confidence': 0.5}

                                decision = self.engine.make_decision('AAPL')

                                self.assertEqual(decision['action'], 'BUY')
                                self.assertGreater(decision['confidence'], 0.7)

    def test_make_decision_sell_signal(self):
        """Test making sell decision"""
        # Mock context gathering
        with patch.object(self.engine, '_gather_decision_context') as mock_context:
            # Create mock context
            mock_context.return_value = DecisionContext(
                symbol='AAPL',
                current_price=150.0,
                market_data=pd.DataFrame({'close': [100, 110, 120, 130, 140, 150]}),
                technical_indicators={},
                fundamental_data={},
                sentiment_data={},
                ml_prediction={},
                risk_assessment={},
                market_conditions={"trend": "bullish", "volatility": "medium"}
            )

            # Mock analysis results
            with patch.object(self.engine, '_analyze_technical_signals') as mock_tech:
                with patch.object(self.engine, '_analyze_fundamental_signals') as mock_fund:
                    with patch.object(self.engine, '_analyze_sentiment_signals') as mock_sent:
                        with patch.object(self.engine, '_analyze_ml_signals') as mock_ml:
                            with patch.object(self.engine, '_analyze_risk') as mock_risk:
                                mock_tech.return_value = {'signal': 'SELL', 'confidence': 0.8}
                                mock_fund.return_value = {'signal': 'SELL', 'confidence': 0.7}
                                mock_sent.return_value = {'signal': 'SELL', 'confidence': 0.6}
                                mock_ml.return_value = {'signal': 'SELL', 'confidence': 0.9}
                                mock_risk.return_value = {'signal': 'SELL', 'confidence': 0.5}

                                decision = self.engine.make_decision('AAPL')

                                self.assertEqual(decision['action'], 'SELL')
                                self.assertGreater(decision['confidence'], 0.7)

    def test_signal_weighting(self):
        """Test signal weighting calculation"""
        signals = [
            {'signal': 'BUY', 'confidence': 0.8},
            {'signal': 'BUY', 'confidence': 0.6},
            {'signal': 'SELL', 'confidence': 0.4}
        ]

        weights = {'technical': 0.4, 'fundamental': 0.3, 'sentiment': 0.2, 'ml': 0.1}

        result = self.engine._combine_signals(signals, weights)

        self.assertEqual(result['action'], 'BUY')
        self.assertAlmostEqual(result['confidence'], 0.62, places=2)

class TestStrategyManager(unittest.TestCase):
    """Test cases for StrategyManager class"""

    def setUp(self):
        """Set up test fixtures"""
        self.manager = StrategyManager()

    def test_initialization(self):
        """Test strategy manager initialization"""
        self.assertIsNotNone(self.manager.decision_engine)
        self.assertIsNotNone(self.manager.backtesting_engine)
        self.assertEqual(len(self.manager.strategies), 0)

    def test_add_strategy(self):
        """Test adding a strategy"""
        strategy_config = {
            'name': 'test_strategy',
            'type': 'momentum',
            'parameters': {'threshold': 0.05}
        }

        self.manager.add_strategy(strategy_config)
        self.assertIn('test_strategy', self.manager.strategies)

    def test_execute_strategy(self):
        """Test executing a strategy"""
        strategy_config = {
            'name': 'test_strategy',
            'type': 'momentum',
            'parameters': {'threshold': 0.05}
        }

        self.manager.add_strategy(strategy_config)

        with patch.object(self.manager.decision_engine, 'make_decision') as mock_decision:
            mock_decision.return_value = {'action': 'BUY', 'confidence': 0.8}

            result = self.manager.execute_strategy('test_strategy', 'AAPL')

            self.assertIsNotNone(result)
            mock_decision.assert_called_once_with('AAPL')

    def test_strategy_performance_tracking(self):
        """Test strategy performance tracking"""
        strategy_name = 'test_strategy'

        # Add some mock performance data
        self.manager.strategy_performance[strategy_name] = {
            'total_trades': 10,
            'winning_trades': 7,
            'total_return': 0.15
        }

        performance = self.manager.get_strategy_performance(strategy_name)

        self.assertEqual(performance['total_trades'], 10)
        self.assertEqual(performance['winning_trades'], 7)
        self.assertEqual(performance['win_rate'], 0.7)
        self.assertEqual(performance['total_return'], 0.15)

class TestDataValidation(unittest.TestCase):
    """Test cases for data validation"""

    def setUp(self):
        """Set up test fixtures"""
        self.validator = DataValidator()

    def test_validate_market_data_valid(self):
        """Test validating valid market data"""
        data = pd.DataFrame({
            'date': pd.date_range('2023-01-01', periods=5),
            'open': [100, 101, 102, 103, 104],
            'high': [105, 106, 107, 108, 109],
            'low': [95, 96, 97, 98, 99],
            'close': [102, 103, 104, 105, 106],
            'volume': [1000000, 1100000, 1200000, 1300000, 1400000]
        })

        is_valid, errors = self.validator.validate_market_data(data)

        self.assertTrue(is_valid)
        self.assertEqual(len(errors), 0)

    def test_validate_market_data_missing_columns(self):
        """Test validating market data with missing columns"""
        data = pd.DataFrame({
            'date': pd.date_range('2023-01-01', periods=5),
            'open': [100, 101, 102, 103, 104]
            # Missing required columns
        })

        is_valid, errors = self.validator.validate_market_data(data)

        self.assertFalse(is_valid)
        self.assertGreater(len(errors), 0)

    def test_validate_market_data_negative_prices(self):
        """Test validating market data with negative prices"""
        data = pd.DataFrame({
            'date': pd.date_range('2023-01-01', periods=5),
            'open': [100, 101, 102, 103, 104],
            'high': [105, 106, 107, 108, 109],
            'low': [-95, 96, 97, 98, 99],  # Negative low
            'close': [102, 103, 104, 105, 106],
            'volume': [1000000, 1100000, 1200000, 1300000, 1400000]
        })

        is_valid, errors = self.validator.validate_market_data(data)

        self.assertFalse(is_valid)
        self.assertIn('negative', str(errors).lower())

    def test_validate_fundamental_data(self):
        """Test validating fundamental data"""
        data = {
            'market_cap': 1000000000,
            'pe_ratio': 15.5,
            'pb_ratio': 2.1,
            'debt_to_equity': 0.5,
            'roe': 0.12
        }

        is_valid, errors = self.validator.validate_fundamental_data(data)

        self.assertTrue(is_valid)
        self.assertEqual(len(errors), 0)

    def test_validate_fundamental_data_invalid(self):
        """Test validating invalid fundamental data"""
        data = {
            'market_cap': -1000000000,  # Negative market cap
            'pe_ratio': 15.5,
            'pb_ratio': 2.1,
            'debt_to_equity': 0.5,
            'roe': 0.12
        }

        is_valid, errors = self.validator.validate_fundamental_data(data)

        self.assertFalse(is_valid)
        self.assertGreater(len(errors), 0)

if __name__ == '__main__':
    # Setup logging for tests
    import logging
    logging.basicConfig(level=logging.WARNING)

    # Run tests
    unittest.main()
