from datetime import datetime, timedelta
from typing import TYPE_CHECKING, Any, Dict, List, Optional, Tuple, Union

import numpy as np
import pandas as pd

from config.logging_config import get_logger
from config.settings import MAX_POSITION_SIZE, RISK_PER_TRADE, STOP_LOSS_PERCENTAGE

from .broker_interface import BrokerInterface

if TYPE_CHECKING:
    from .portfolio_manager import PortfolioManager

logger = get_logger(__name__)


class RiskManager:
    """Manages trading risk and implements risk controls"""

    def __init__(
        self,
        broker: Optional[BrokerInterface] = None,
        portfolio_manager: Optional["PortfolioManager"] = None,
    ):
        self.broker = broker
        self.portfolio_manager = portfolio_manager
        self.daily_loss_limit = 0.05  # 5% daily loss limit
        self.max_drawdown_limit = 0.10  # 10% maximum drawdown
        self.var_limit = 0.02  # 2% Value at Risk limit
        self.position_limits = {}
        self.sector_limits = {}

    def assess_trade_risk(self, symbol: str, quantity: int, side: str,
                         entry_price: float) -> Dict[str, Any]:
        """Assess risk of a potential trade"""
        risk_assessment = {
            'approved': True,
            'risk_score': 0.0,
            'warnings': [],
            'stop_loss_price': 0.0,
            'position_size_check': True,
            'portfolio_impact': 0.0
        }

        # Calculate position size risk
        account_info = self.broker.get_account_info()
        if account_info:
            portfolio_value = account_info['portfolio_value']
            trade_value = quantity * entry_price
            position_size_pct = trade_value / portfolio_value

            if position_size_pct > MAX_POSITION_SIZE:
                risk_assessment['warnings'].append(
                    f"Position size {position_size_pct:.1%} exceeds limit {MAX_POSITION_SIZE:.1%}"
                )
                risk_assessment['position_size_check'] = False

            # Calculate portfolio impact
            risk_assessment['portfolio_impact'] = position_size_pct

        # Calculate stop loss
        if side == 'buy':
            stop_loss_price = entry_price * (1 - STOP_LOSS_PERCENTAGE)
        else:
            stop_loss_price = entry_price * (1 + STOP_LOSS_PERCENTAGE)

        risk_assessment['stop_loss_price'] = stop_loss_price

        # Calculate risk per share
        risk_per_share = abs(entry_price - stop_loss_price)
        total_risk = risk_per_share * quantity

        # Check against risk limits
        if account_info:
            max_risk = portfolio_value * RISK_PER_TRADE
            if total_risk > max_risk:
                risk_assessment['warnings'].append(
                    f"Trade risk ${total_risk:.2f} exceeds limit ${max_risk:.2f}"
                )
                risk_assessment['approved'] = False

        # Calculate risk score (0-1, higher = riskier)
        risk_score = min(total_risk / (portfolio_value * RISK_PER_TRADE), 1.0)
        risk_assessment['risk_score'] = risk_score

        # Check volatility
        volatility = self._calculate_volatility(symbol)
        if volatility > 0.05:  # 5% daily volatility
            risk_assessment['warnings'].append(f"High volatility: {volatility:.1%}")

        # Check correlation with existing positions
        correlation_risk = self._check_portfolio_correlation(symbol)
        if correlation_risk > 0.8:
            risk_assessment['warnings'].append("High correlation with existing positions")

        # Final approval decision
        if risk_assessment['warnings'] and not risk_assessment['position_size_check']:
            risk_assessment['approved'] = False

        logger.info(f"Risk assessment for {symbol}: approved={risk_assessment['approved']}, score={risk_score:.2f}")
        return risk_assessment

    def check_daily_loss_limit(self) -> Tuple[bool, float]:
        """Check if daily loss limit has been exceeded"""
        # Get today's orders
        today = datetime.utcnow().date()
        filled_orders = self.broker.get_orders(limit=500)

        # Calculate today's P&L
        daily_pnl = 0.0
        for order in filled_orders:
            if order['status'] in ['filled', 'partially_filled']:
                filled_date = pd.to_datetime(order['filled_at']).date()
                if filled_date == today:
                    # Simplified P&L calculation
                    # In practice, you'd track actual P&L
                    pass

        # For now, use unrealized P&L from positions
        positions = self.broker.get_positions()
        for pos in positions:
            daily_pnl += pos['unrealized_pl']

        account_info = self.broker.get_account_info()
        if account_info:
            portfolio_value = account_info['portfolio_value']
            loss_pct = abs(daily_pnl) / portfolio_value if portfolio_value > 0 else 0

            if loss_pct > self.daily_loss_limit:
                logger.warning(f"Daily loss limit exceeded: {loss_pct:.1%} > {self.daily_loss_limit:.1%}")
                return False, loss_pct

        return True, 0.0

    def calculate_drawdown(self) -> Dict[str, float]:
        """Calculate current and maximum drawdown"""
        account_info = self.broker.get_account_info()
        if not account_info:
            return {'current_drawdown': 0.0, 'max_drawdown': 0.0}

        portfolio_value = account_info['portfolio_value']
        equity = account_info['equity']

        # Simplified drawdown calculation
        # In production, you'd track historical peak values
        peak_value = max(portfolio_value, equity)
        current_drawdown = (peak_value - portfolio_value) / peak_value if peak_value > 0 else 0.0

        return {
            'current_drawdown': current_drawdown,
            'max_drawdown': current_drawdown,  # Would track historical max
            'portfolio_value': portfolio_value,
            'peak_value': peak_value
        }

    def calculate_portfolio_var(self, confidence_level: float = 0.95) -> float:
        """Calculate Value at Risk for the portfolio"""
        positions = self.broker.get_positions()

        if not positions:
            return 0.0

        # Simplified VaR calculation
        # In practice, you'd use historical simulation or parametric methods

        total_var = 0.0
        for pos in positions:
            # Assume 2% daily volatility per position
            position_var = abs(pos['market_value']) * 0.02 * (1 - confidence_level)
            total_var += position_var

        return total_var

    def calculate_max_drawdown(self, prices: pd.Series = None) -> Union[Tuple[float, datetime, datetime], float]:
        """Calculate maximum drawdown from portfolio history or price series"""
        if prices is not None:
            # Calculate max drawdown from price series
            if len(prices) == 0:
                return 0.0

            cumulative = prices / prices.iloc[0]  # Normalize to start at 1
            running_max = cumulative.expanding().max()
            drawdown = (cumulative - running_max) / running_max
            max_dd = drawdown.min()

            return abs(max_dd)  # Return as positive value

        # Original implementation for portfolio history
        # This is a simplified implementation
        # In a real system, you'd have historical portfolio values

        # Placeholder values
        max_dd = 0.05  # 5%
        peak_date = datetime.utcnow() - timedelta(days=30)
        trough_date = datetime.utcnow() - timedelta(days=15)

        return max_dd, peak_date, trough_date

    def calculate_sharpe_ratio(self, returns: pd.Series, risk_free_rate: float = 0.02) -> float:
        """Calculate Sharpe ratio"""
        if len(returns) == 0:
            return 0.0

        # Annualize the returns (assuming daily returns)
        avg_return = returns.mean() * 252  # 252 trading days
        volatility = returns.std() * np.sqrt(252)

        if volatility == 0:
            return 0.0

        sharpe_ratio = (avg_return - risk_free_rate) / volatility
        return sharpe_ratio

    def calculate_var(self, returns: pd.Series, confidence: float = 0.95) -> float:
        """Calculate Value at Risk"""
        if len(returns) == 0:
            return 0.0

        # Historical VaR
        sorted_returns = returns.sort_values()
        index = int((1 - confidence) * len(sorted_returns))
        var = sorted_returns.iloc[index]  # Keep as negative
        return var

    def implement_stop_loss(self, symbol: str, entry_price: float,
                           side: str) -> Optional[Dict[str, Any]]:
        """Implement stop loss order"""
        if side == 'buy':
            stop_price = entry_price * (1 - STOP_LOSS_PERCENTAGE)
            stop_side = 'sell'
        else:
            stop_price = entry_price * (1 + STOP_LOSS_PERCENTAGE)
            stop_side = 'buy'

        # Get current position
        position = self.broker.get_position(symbol)
        if not position:
            return None

        quantity = abs(position['quantity'])

        # Place stop order
        stop_order = self.broker.submit_stop_order(symbol, quantity, stop_side, stop_price)

        if stop_order:
            logger.info(f"Implemented stop loss for {symbol} at ${stop_price}")
            return stop_order

        return None

    def implement_trailing_stop(self, symbol: str, trail_percent: float = 0.05) -> Optional[Dict[str, Any]]:
        """Implement trailing stop loss"""
        position = self.broker.get_position(symbol)
        if not position:
            return None

        current_price = position['current_price']
        quantity = abs(position['quantity'])

        if position['quantity'] > 0:  # Long position
            trail_price = current_price * (1 - trail_percent)
            stop_side = 'sell'
        else:  # Short position
            trail_price = current_price * (1 + trail_percent)
            stop_side = 'buy'

        # Cancel existing trailing stop if any
        # (This would require tracking existing stops)

        # Place new trailing stop
        trail_order = self.broker.submit_stop_order(symbol, quantity, stop_side, trail_price)

        if trail_order:
            logger.info(f"Implemented trailing stop for {symbol} at ${trail_price}")
            return trail_order

        return None

    def check_position_limits(self, symbol: str, new_quantity: int) -> bool:
        """Check if adding to position violates limits"""
        account_info = self.broker.get_account_info()
        if not account_info:
            return False

        portfolio_value = account_info['portfolio_value']

        # Get current position
        position = self.broker.get_position(symbol)
        current_quantity = position['quantity'] if position else 0

        total_quantity = current_quantity + new_quantity
        current_price = position['current_price'] if position else 100  # fallback

        position_value = total_quantity * current_price
        position_weight = position_value / portfolio_value

        # Check position size limit
        if position_weight > MAX_POSITION_SIZE:
            logger.warning(f"Position limit exceeded for {symbol}: {position_weight:.1%} > {MAX_POSITION_SIZE:.1%}")
            return False

        # Check custom position limits
        if symbol in self.position_limits:
            max_quantity = self.position_limits[symbol]
            if total_quantity > max_quantity:
                logger.warning(f"Custom position limit exceeded for {symbol}: {total_quantity} > {max_quantity}")
                return False

        return True

    def check_sector_limits(self, symbol: str, new_quantity: int) -> bool:
        """Check if trade violates sector exposure limits"""
        sector = self._get_sector_for_symbol(symbol)

        if sector not in self.sector_limits:
            return True

        account_info = self.broker.get_account_info()
        if not account_info:
            return False

        portfolio_value = account_info['portfolio_value']
        current_sector_allocation = self.portfolio_manager.get_sector_allocation()

        current_sector_weight = current_sector_allocation.get(sector, 0)
        max_sector_weight = self.sector_limits[sector]

        # Estimate new sector weight
        current_price = 100  # fallback - should get real price
        new_value = new_quantity * current_price
        new_sector_weight = current_sector_weight + (new_value / portfolio_value)

        if new_sector_weight > max_sector_weight:
            logger.warning(f"Sector limit exceeded for {sector}: {new_sector_weight:.1%} > {max_sector_weight:.1%}")
            return False

        return True

    def set_position_limit(self, symbol: str, max_quantity: int) -> None:
        """Set maximum position size for a symbol"""
        self.position_limits[symbol] = max_quantity
        logger.info(f"Set position limit for {symbol}: {max_quantity} shares")

    def set_sector_limit(self, sector: str, max_weight: float) -> None:
        """Set maximum sector allocation"""
        self.sector_limits[sector] = max_weight
        logger.info(f"Set sector limit for {sector}: {max_weight:.1%}")

    def get_risk_report(self) -> Dict[str, Any]:
        """Generate comprehensive risk report"""
        account_info = self.broker.get_account_info()
        positions = self.broker.get_positions()

        report = {
            'portfolio_value': account_info['portfolio_value'] if account_info else 0,
            'positions': len(positions),
            'var_95': self.calculate_portfolio_var(0.95),
            'max_drawdown': self.calculate_max_drawdown()[0],
            'daily_loss_check': self.check_daily_loss_limit()[0],
            'risk_limits': {
                'daily_loss_limit': self.daily_loss_limit,
                'max_drawdown_limit': self.max_drawdown_limit,
                'var_limit': self.var_limit,
                'position_size_limit': MAX_POSITION_SIZE,
                'risk_per_trade': RISK_PER_TRADE
            },
            'position_limits': self.position_limits,
            'sector_limits': self.sector_limits,
            'generated_at': datetime.utcnow()
        }

        return report

    def monitor_portfolio_risk(self, returns: pd.Series) -> Dict[str, Any]:
        """Monitor portfolio risk metrics"""
        risk_metrics = {
            'sharpe_ratio': self.calculate_sharpe_ratio(returns),
            'max_drawdown': self.calculate_max_drawdown(returns),
            'var_95': self.calculate_var(returns, 0.95),
            'volatility': returns.std() * np.sqrt(252),  # Annualized
            'total_return': (1 + returns).prod() - 1,
            'win_rate': (returns > 0).mean(),
            'avg_win': returns[returns > 0].mean() if len(returns[returns > 0]) > 0 else 0,
            'avg_loss': returns[returns < 0].mean() if len(returns[returns < 0]) > 0 else 0
        }

        return risk_metrics

    def emergency_stop(self) -> List[Dict[str, Any]]:
        """Emergency stop - close all positions"""
        logger.warning("Emergency stop initiated")

        positions = self.broker.get_positions()
        results = []

        for pos in positions:
            symbol = pos['symbol']
            quantity = abs(pos['quantity'])

            # Close position at market
            order_result = self.broker.submit_market_order(
                symbol, quantity,
                'sell' if pos['quantity'] > 0 else 'buy'
            )

            if order_result:
                results.append({
                    'symbol': symbol,
                    'quantity': quantity,
                    'order_id': order_result['order_id']
                })

        logger.warning(f"Emergency stop: {len(results)} positions closed")
        return results

    def validate_order(self, symbol: str, quantity: int, side: str, price: float) -> Tuple[bool, Optional[str]]:
        """Validate an order against risk limits"""
        try:
            # Check position size limits
            account_info = self.broker.get_account_info()
            if account_info:
                portfolio_value = account_info['portfolio_value']
                trade_value = quantity * price
                position_size_pct = trade_value / portfolio_value

                if position_size_pct > MAX_POSITION_SIZE:
                    return False, f"Position size {position_size_pct:.1%} exceeds limit {MAX_POSITION_SIZE:.1%}"

                # Check buying power for buy orders
                if side == 'buy' and trade_value > account_info.get('buying_power', 0):
                    return False, f"Insufficient buying power. Required: ${trade_value}, Available: ${account_info['buying_power']}"

            # Check market hours
            if not self.broker.is_market_open():
                return False, "Market is closed"

            return True, None

        except Exception as e:
            logger.error(f"Error validating order: {e}")
            return False, f"Validation error: {e}"

    def _calculate_volatility(self, symbol: str, days: int = 30) -> float:
        """Calculate recent volatility for a symbol"""
        # Get historical data
        historical_data = self.broker.get_historical_data(symbol, '1D',
                                                         datetime.utcnow() - timedelta(days=days))

        if historical_data.empty or len(historical_data) < 2:
            return 0.0

        # Calculate daily returns
        returns = historical_data['close'].pct_change().dropna()

        # Calculate volatility (standard deviation of returns)
        volatility = returns.std()

        return volatility

    def _check_portfolio_correlation(self, symbol: str) -> float:
        """Check correlation of symbol with portfolio positions"""
        positions = self.broker.get_positions()

        if not positions:
            return 0.0

        # Simplified correlation check
        # In practice, you'd calculate actual correlations using historical data

        # Placeholder - assume average correlation of 0.3
        avg_correlation = 0.3

        return avg_correlation

    def _get_sector_for_symbol(self, symbol: str) -> str:
        """Get sector for a symbol"""
        # This would typically query a database or API
        sector_map = {
            'AAPL': 'Technology',
            'MSFT': 'Technology',
            'GOOGL': 'Technology',
            'AMZN': 'Consumer Discretionary',
            'TSLA': 'Consumer Discretionary',
            'NVDA': 'Technology',
            'META': 'Technology',
            'NFLX': 'Communication Services',
            'BABA': 'Consumer Discretionary',
            'ORCL': 'Technology'
        }

        return sector_map.get(symbol, 'Unknown')

    def check_portfolio_risk(self) -> Dict[str, Any]:
        """Perform comprehensive portfolio risk checks

        Returns:
            Dict with risk status and any issues found
        """
        try:
            risk_status = {
                "safe": True,
                "issues": [],
                "metrics": {},
                "timestamp": datetime.utcnow()
            }

            if not self.broker:
                risk_status["safe"] = False
                risk_status["issues"].append("Broker not initialized")
                return risk_status

            # Get account info
            account = self.broker.get_account()
            if not account:
                risk_status["safe"] = False
                risk_status["issues"].append("Could not retrieve account info")
                return risk_status

            portfolio_value = float(account.get("portfolio_value", 0))
            equity = float(account.get("equity", 0))

            # Check drawdown
            drawdown = self.calculate_drawdown()
            risk_status["metrics"]["drawdown"] = drawdown

            if drawdown > self.max_drawdown_limit:
                risk_status["safe"] = False
                risk_status["issues"].append(f"Drawdown {drawdown:.2%} exceeds limit {self.max_drawdown_limit:.2%}")

            # Check position concentration
            positions = self.broker.get_positions()
            if positions and portfolio_value > 0:
                for pos in positions:
                    position_value = abs(float(pos.get("market_value", 0)))
                    concentration = position_value / portfolio_value

                    if concentration > MAX_POSITION_SIZE:
                        risk_status["safe"] = False
                        risk_status["issues"].append(
                            f"Position {pos.get('symbol')} at {concentration:.2%} exceeds max {MAX_POSITION_SIZE:.2%}"
                        )

            # Check margin usage (if applicable)
            buying_power = float(account.get("buying_power", 0))
            if equity > 0:
                margin_usage = 1 - (buying_power / (equity * float(account.get("multiplier", 1))))
                risk_status["metrics"]["margin_usage"] = margin_usage

                if margin_usage > 0.8:  # 80% margin usage warning
                    risk_status["issues"].append(f"High margin usage: {margin_usage:.2%}")

            logger.debug(f"Portfolio risk check: {risk_status}")
            return risk_status

        except Exception as e:
            logger.error(f"Error in check_portfolio_risk: {str(e)}")
            return {
                "safe": False,
                "issues": [f"Error checking risk: {str(e)}"],
                "metrics": {},
                "timestamp": datetime.utcnow()
            }
