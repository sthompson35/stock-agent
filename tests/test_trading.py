#!/usr/bin/env python3
"""
Unit tests for trading components
"""

import sys
import unittest
from pathlib import Path
from unittest.mock import Mock, patch

import numpy as np
import pandas as pd

# Add src to path
sys.path.insert(0, str(Path(__file__).parent / 'src'))

from trading import BrokerInterface, OrderManager, PortfolioManager, RiskManager


class TestBrokerInterface(unittest.TestCase):
    """Test cases for BrokerInterface class"""

    def setUp(self):
        """Set up test fixtures"""
        pass

    def test_initialization(self):
        """Test broker interface initialization"""
        with patch('trading.broker_interface.TradingClient') as mock_client:
            mock_client_instance = Mock()
            mock_client.return_value = mock_client_instance
            broker = BrokerInterface()
            self.assertIsNotNone(broker.api)

    def test_get_account_info(self):
        """Test getting account information"""
        mock_client_instance = Mock()

        # Mock account data
        mock_account = Mock()
        mock_account.id = 'test_account'
        mock_account.cash = 10000.0
        mock_account.portfolio_value = 50000.0
        mock_account.buying_power = 15000.0
        mock_account.equity = 50000.0
        mock_account.multiplier = '1'
        mock_account.daytrade_count = 0
        mock_account.status = 'ACTIVE'
        mock_client_instance.get_account.return_value = mock_account

        broker = BrokerInterface(trading_client=mock_client_instance)
        account_info = broker.get_account_info()

        self.assertIsInstance(account_info, dict)
        self.assertIn('cash', account_info)
        self.assertIn('portfolio_value', account_info)
        self.assertIn('buying_power', account_info)

    def test_place_market_order(self):
        """Test placing market order"""
        mock_client_instance = Mock()

        # Mock order response
        mock_order = Mock()
        mock_order.id = 'test_order_id'
        mock_order.symbol = 'AAPL'
        mock_order.qty = 10
        mock_order.side = 'buy'
        mock_order.type = 'market'
        mock_order.status = 'filled'
        mock_order.submitted_at = '2023-01-01T00:00:00Z'
        mock_client_instance.submit_order.return_value = mock_order

        broker = BrokerInterface(trading_client=mock_client_instance)
        order = broker.place_market_order('AAPL', 10, 'buy')

        self.assertIsInstance(order, dict)
        self.assertEqual(order['order_id'], 'test_order_id')
        self.assertEqual(order['status'], 'filled')
        mock_client_instance.submit_order.assert_called_once()

    def test_place_limit_order(self):
        """Test placing limit order"""
        mock_client_instance = Mock()

        mock_order = Mock()
        mock_order.id = 'limit_order_id'
        mock_order.symbol = 'AAPL'
        mock_order.qty = 10
        mock_order.side = 'buy'
        mock_order.type = 'limit'
        mock_order.status = 'accepted'
        mock_order.submitted_at = '2023-01-01T00:00:00Z'
        mock_client_instance.submit_order.return_value = mock_order

        broker = BrokerInterface(trading_client=mock_client_instance)
        order = broker.place_limit_order('AAPL', 10, 150.0, 'buy')

        self.assertIsInstance(order, dict)
        self.assertEqual(order['order_id'], 'limit_order_id')
        self.assertEqual(order['status'], 'accepted')

    def test_place_stop_order(self):
        """Test placing stop order"""
        mock_client_instance = Mock()

        mock_order = Mock()
        mock_order.id = 'stop_order_id'
        mock_order.symbol = 'AAPL'
        mock_order.qty = 10
        mock_order.side = 'sell'
        mock_order.type = 'stop'
        mock_order.status = 'accepted'
        mock_order.submitted_at = '2023-01-01T00:00:00Z'
        mock_client_instance.submit_order.return_value = mock_order

        broker = BrokerInterface(trading_client=mock_client_instance)
        order = broker.place_stop_order('AAPL', 10, 140.0, 'sell')

        self.assertIsInstance(order, dict)
        self.assertEqual(order['order_id'], 'stop_order_id')
        self.assertEqual(order['status'], 'accepted')

    def test_get_positions(self):
        """Test getting positions"""
        mock_client_instance = Mock()

        # Mock positions
        mock_position = Mock()
        mock_position.symbol = 'AAPL'
        mock_position.qty = 100
        mock_position.avg_entry_price = 145.0
        mock_position.current_price = 150.0
        mock_position.market_value = 15000.0
        mock_position.unrealized_pl = 500.0
        mock_position.unrealized_plpc = 0.0345
        mock_client_instance.get_all_positions.return_value = [mock_position]

        broker = BrokerInterface(trading_client=mock_client_instance)
        positions = broker.get_positions()

        self.assertIsInstance(positions, list)
        self.assertEqual(len(positions), 1)
        self.assertEqual(positions[0]['symbol'], 'AAPL')
        self.assertEqual(positions[0]['quantity'], 100)

    def test_get_current_price(self):
        """Test getting current price"""
        mock_client_instance = Mock()

        # Mock quote
        mock_quote = Mock()
        mock_quote.ask_price = 151.0
        mock_quote.bid_price = 150.0
        mock_client_instance.get_last_quote.return_value = mock_quote

        broker = BrokerInterface(trading_client=mock_client_instance)
        price = broker.get_current_price('AAPL')

        self.assertIsInstance(price, dict)
        self.assertEqual(price['ask'], 151.0)
        self.assertEqual(price['bid'], 150.0)
        self.assertEqual(price['ask'], 151.0)
        self.assertEqual(price['bid'], 150.0)

class TestOrderManager(unittest.TestCase):
    """Test cases for OrderManager class"""

    def setUp(self):
        """Set up test fixtures"""
        self.mock_broker = Mock()
        self.mock_risk_manager = Mock()
        self.order_manager = OrderManager(broker=self.mock_broker, risk_manager=self.mock_risk_manager)

    def test_initialization(self):
        """Test order manager initialization"""
        self.assertIsNotNone(self.order_manager.broker)
        self.assertIsNotNone(self.order_manager.risk_manager)

    def test_place_order_with_risk_check(self):
        """Test placing order with risk validation"""
        # Mock risk check
        self.mock_risk_manager.validate_order.return_value = (True, None)

        # Mock broker methods
        mock_order = {'order_id': 'test_order', 'status': 'filled'}
        mock_stop_order = {'order_id': 'stop_order', 'status': 'accepted'}
        self.mock_broker.submit_market_order.return_value = mock_order
        self.mock_broker.submit_stop_order.return_value = mock_stop_order
        self.mock_broker.get_latest_quote.return_value = {'ask_price': 150.0, 'bid_price': 149.0}
        self.mock_broker.is_market_open.return_value = True
        self.mock_broker.get_account_info.return_value = {'portfolio_value': 50000, 'buying_power': 10000}

        order = self.order_manager.place_order('AAPL', 10, 'buy', 'market')

        self.assertIsInstance(order, dict)
        self.assertEqual(order['order_id'], 'test_order')
        self.mock_risk_manager.validate_order.assert_called_once()
        self.mock_broker.submit_market_order.assert_called_once_with('AAPL', 10, 'buy')

    def test_place_order_risk_rejection(self):
        """Test placing order that gets rejected by risk manager"""
        # Mock risk rejection
        self.mock_risk_manager.validate_order.return_value = (False, "Risk limit exceeded")

        with self.assertRaises(ValueError) as context:
            self.order_manager.place_order('AAPL', 1000, 'buy', 'market')

        self.assertIn("Risk limit exceeded", str(context.exception))
        self.mock_broker.place_market_order.assert_not_called()

    def test_calculate_position_size(self):
        """Test position size calculation"""
        portfolio_value = 50000

        position_size = self.order_manager.calculate_position_size(
            'AAPL', 150.0, portfolio_value  # symbol, entry_price, account_value
        )

        expected_size = 33  # Limited by MAX_POSITION_SIZE (10% of 50000 / 150 = 33.33)
        self.assertAlmostEqual(position_size, expected_size, places=0)

    def test_add_stop_loss(self):
        """Test adding stop loss to order"""
        order_id = 'test_order_123'

        # Mock order placement
        self.mock_broker.place_stop_order.return_value = {'order_id': 'stop_order_123', 'status': 'accepted'}

        result = self.order_manager.add_stop_loss(order_id, 140.0, 'AAPL', 10)

        self.assertTrue(result)
        self.mock_broker.place_stop_order.assert_called_once_with('AAPL', 10, 140.0, 'sell')

class TestPortfolioManager(unittest.TestCase):
    """Test cases for PortfolioManager class"""

    def setUp(self):
        """Set up test fixtures"""
        self.mock_broker = Mock()
        self.mock_order_manager = Mock()
        self.mock_db = Mock()

        # Mock broker methods
        self.mock_broker.get_positions.return_value = []
        self.mock_broker.get_account_info.return_value = {'portfolio_value': 100000, 'buying_power': 50000, 'cash': 20000}

        self.portfolio_manager = PortfolioManager(broker=self.mock_broker, order_manager=self.mock_order_manager)

    def test_initialization(self):
        """Test portfolio manager initialization"""
        self.assertIsNotNone(self.portfolio_manager.broker)
        self.assertIsNotNone(self.portfolio_manager.order_manager)

    def test_get_portfolio_allocation(self):
        """Test getting portfolio allocation"""
        # Mock positions
        positions = [
            {'symbol': 'AAPL', 'market_value': 30000, 'sector': 'Technology'},
            {'symbol': 'MSFT', 'market_value': 40000, 'sector': 'Technology'},
            {'symbol': 'JPM', 'market_value': 30000, 'sector': 'Financial'}
        ]
        self.mock_broker.get_positions.return_value = positions

        allocation = self.portfolio_manager.get_portfolio_allocation()

        self.assertIsInstance(allocation, dict)
        self.assertIn('by_symbol', allocation)
        self.assertIn('by_sector', allocation)
        self.assertAlmostEqual(allocation['by_symbol']['AAPL'], 0.3, places=2)
        self.assertAlmostEqual(allocation['by_sector']['Technology'], 0.7, places=2)

    def test_optimize_portfolio(self):
        """Test portfolio optimization"""
        # Mock returns data
        returns_data = pd.DataFrame({
            'AAPL': np.random.randn(100) * 0.02,
            'MSFT': np.random.randn(100) * 0.025,
            'GOOGL': np.random.randn(100) * 0.018
        })

        # Calculate expected returns and covariance matrix
        expected_returns = returns_data.mean().to_dict()
        covariance_matrix = returns_data.cov()

        weights = self.portfolio_manager.optimize_portfolio(expected_returns, covariance_matrix)

        self.assertIsInstance(weights, dict)
        self.assertIn('AAPL', weights)
        self.assertIn('MSFT', weights)
        self.assertIn('GOOGL', weights)

        # Weights should sum to approximately 1
        total_weight = sum(weights.values())
        self.assertAlmostEqual(total_weight, 1.0, places=2)

    def test_rebalance_portfolio(self):
        """Test portfolio rebalancing"""
        current_allocation = {'AAPL': 0.4, 'MSFT': 0.3, 'GOOGL': 0.3}
        target_allocation = {'AAPL': 0.5, 'MSFT': 0.3, 'GOOGL': 0.2}

        with patch.object(self.portfolio_manager, 'get_portfolio_allocation') as mock_get:
            with patch.object(self.portfolio_manager.order_manager, 'place_market_order') as mock_order:
                mock_get.return_value = {'by_symbol': current_allocation}
                mock_order.return_value = {'order_id': 'test_order_123', 'status': 'filled'}

                # Mock broker methods for rebalancing
                self.mock_broker.get_latest_quote.return_value = {'ask_price': 150.0, 'bid_price': 149.0}

                result = self.portfolio_manager.rebalance_portfolio(target_allocation, 100000)

        self.assertIsInstance(result, dict)
        self.assertIn('trades', result)
        self.assertIn('target_allocation', result)

    def test_calculate_sector_weights(self):
        """Test sector weight calculation"""
        holdings = [
            {'symbol': 'AAPL', 'market_value': 50000, 'sector': 'Technology'},
            {'symbol': 'MSFT', 'market_value': 30000, 'sector': 'Technology'},
            {'symbol': 'JPM', 'market_value': 20000, 'sector': 'Financial'}
        ]

        sector_weights = self.portfolio_manager._calculate_sector_weights(holdings)

        self.assertIsInstance(sector_weights, dict)
        self.assertIn('Technology', sector_weights)
        self.assertIn('Financial', sector_weights)
        self.assertAlmostEqual(sector_weights['Technology'], 0.8, places=2)  # 80000/100000
        self.assertAlmostEqual(sector_weights['Financial'], 0.2, places=2)  # 20000/100000

class TestRiskManager(unittest.TestCase):
    """Test cases for RiskManager class"""

    def setUp(self):
        """Set up test fixtures"""
        self.mock_broker = Mock()
        self.mock_portfolio_manager = Mock()
        self.risk_manager = RiskManager(broker=self.mock_broker, portfolio_manager=self.mock_portfolio_manager)

    def test_initialization(self):
        """Test risk manager initialization"""
        self.assertIsNotNone(self.risk_manager.broker)
        self.assertIsNotNone(self.risk_manager.portfolio_manager)

    def test_calculate_var(self):
        """Test Value at Risk calculation"""
        returns = pd.Series(np.random.randn(100) * 0.02)

        var_95 = self.risk_manager.calculate_var(returns, confidence=0.95)

        self.assertIsInstance(var_95, float)
        self.assertLess(var_95, 0)  # VaR should be negative

    def test_calculate_sharpe_ratio(self):
        """Test Sharpe ratio calculation"""
        returns = pd.Series(np.random.randn(100) * 0.02 + 0.001)  # Add small positive return
        risk_free_rate = 0.02

        sharpe = self.risk_manager.calculate_sharpe_ratio(returns, risk_free_rate)

        self.assertIsInstance(sharpe, float)

    def test_calculate_max_drawdown(self):
        """Test maximum drawdown calculation"""
        # Create a series with a drawdown
        values = [100, 105, 103, 98, 102, 97, 105]  # Drawdown from 105 to 97
        returns = pd.Series(values)

        max_dd = self.risk_manager.calculate_max_drawdown(returns)

        self.assertIsInstance(max_dd, float)
        self.assertGreater(max_dd, 0)  # Should be positive
        expected_dd = (105 - 97) / 105  # 0.0762
        self.assertAlmostEqual(max_dd, expected_dd, places=3)

    def test_validate_order(self):
        """Test order validation"""
        # Mock broker methods
        self.mock_broker.get_account_info.return_value = {
            'portfolio_value': 50000,
            'buying_power': 10000
        }
        self.mock_broker.is_market_open.return_value = True

        # Test valid order
        is_valid, error = self.risk_manager.validate_order('GOOGL', 10, 'buy', 100.0)

        self.assertTrue(is_valid)
        self.assertIsNone(error)

        # Test order exceeding position limit
        is_valid, error = self.risk_manager.validate_order('GOOGL', 1000, 'buy', 100.0)

        self.assertFalse(is_valid)
        self.assertIsNotNone(error)

    def test_monitor_portfolio_risk(self):
        """Test portfolio risk monitoring"""
        # Mock portfolio returns
        returns = pd.Series(np.random.randn(100) * 0.02)

        risk_metrics = self.risk_manager.monitor_portfolio_risk(returns)

        self.assertIsInstance(risk_metrics, dict)
        self.assertIn('var_95', risk_metrics)
        self.assertIn('sharpe_ratio', risk_metrics)
        self.assertIn('max_drawdown', risk_metrics)
        self.assertIn('volatility', risk_metrics)

if __name__ == '__main__':
    # Setup logging for tests
    import logging
    logging.basicConfig(level=logging.WARNING)

    # Run tests
    unittest.main()
