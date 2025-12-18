from datetime import datetime, timedelta
from typing import TYPE_CHECKING, Any, Dict, List, Optional

import pandas as pd

from config.logging_config import get_logger
from config.settings import MAX_POSITION_SIZE, RISK_PER_TRADE

from .broker_interface import BrokerInterface

if TYPE_CHECKING:
    from .order_manager import OrderManager

logger = get_logger(__name__)


class PortfolioManager:
    """Manages portfolio composition and rebalancing"""

    def __init__(
        self,
        broker: Optional[BrokerInterface] = None,
        order_manager: Optional["OrderManager"] = None,
    ):
        self.broker = broker
        self.order_manager = order_manager
        self.target_allocations = {}
        self.risk_limits = {}

    def initialize_portfolio(self) -> None:
        """Initialize portfolio with default settings"""
        try:
            # Set default risk limits
            self.risk_limits = {
                "max_position_size": MAX_POSITION_SIZE,
                "risk_per_trade": RISK_PER_TRADE,
                "max_total_risk": 0.1,  # 10% max total risk
            }

            # Initialize target allocations as empty
            self.target_allocations = {}

            logger.info("Portfolio initialized successfully")

        except Exception as e:
            logger.error(f"Error initializing portfolio: {str(e)}")
            raise

    def set_target_allocation(self, symbol: str, target_weight: float) -> None:
        """Set target allocation for a symbol"""
        self.target_allocations[symbol] = target_weight
        logger.info(f"Set target allocation for {symbol}: {target_weight:.2%}")

    def set_target_allocations(self, allocations: Dict[str, float]) -> None:
        """Set target allocations for multiple symbols"""
        # Normalize allocations to ensure they sum to 1
        total_allocation = sum(allocations.values())
        if total_allocation > 0:
            self.target_allocations = {
                symbol: weight / total_allocation
                for symbol, weight in allocations.items()
            }
        else:
            self.target_allocations = allocations

        logger.info(f"Set target allocations: {self.target_allocations}")

    def get_current_allocations(self) -> Dict[str, float]:
        """Get current portfolio allocations"""
        positions = self.broker.get_positions()
        account_info = self.broker.get_account_info()

        if not account_info:
            return {}

        total_value = account_info["portfolio_value"]

        allocations = {}
        for position in positions:
            symbol = position["symbol"]
            market_value = position["market_value"]
            allocation = market_value / total_value if total_value > 0 else 0
            allocations[symbol] = allocation

        # Cash allocation
        cash_allocation = account_info["cash"] / total_value if total_value > 0 else 0
        allocations["CASH"] = cash_allocation

        return allocations

    def get_portfolio_allocation(self) -> Dict[str, Any]:
        """Get detailed portfolio allocation breakdown"""
        current_allocations = self.get_current_allocations()

        # Get sector breakdown (simplified - in practice would use actual sector data)
        sector_allocation = {}
        for symbol, allocation in current_allocations.items():
            if symbol != "CASH":
                # Mock sector assignment for testing
                sector = (
                    "Technology" if symbol in ["AAPL", "MSFT", "GOOGL"] else "Other"
                )
                sector_allocation[sector] = (
                    sector_allocation.get(sector, 0) + allocation
                )

        return {
            "by_symbol": current_allocations,
            "by_sector": sector_allocation,
            "total_positions": len(
                [s for s in current_allocations.keys() if s != "CASH"]
            ),
            "cash_weight": current_allocations.get("CASH", 0),
        }

    def rebalance_portfolio(
        self, target_allocation: Dict[str, float], portfolio_value: float
    ) -> Dict[str, Any]:
        """Rebalance portfolio to target allocation"""
        # Set target allocations
        self.set_target_allocations(target_allocation)

        # Calculate and execute rebalancing trades
        trades = self.execute_rebalancing()

        return {
            "orders_placed": len(trades),
            "target_allocation": target_allocation,
            "portfolio_value": portfolio_value,
            "trades": trades,
        }

    def get_portfolio_value(self) -> float:
        """Get total portfolio value"""
        account_info = self.broker.get_account_info()
        if account_info:
            return account_info.get("portfolio_value", 0.0)
        return 0.0

    def get_portfolio_summary(self) -> Dict[str, Any]:
        """Get comprehensive portfolio summary"""
        try:
            account_info = self.broker.get_account_info()
            positions = self.broker.get_positions()

            if not account_info:
                return {
                    "total_value": 0,
                    "cash": 0,
                    "positions_count": 0,
                    "positions": [],
                    "error": "Unable to fetch account info"
                }

            return {
                "total_value": account_info.get("portfolio_value", 0),
                "cash": account_info.get("cash", 0),
                "buying_power": account_info.get("buying_power", 0),
                "equity": account_info.get("equity", 0),
                "positions_count": len(positions),
                "positions": positions,
                "allocations": self.get_current_allocations(),
            }
        except Exception as e:
            logger.error(f"Error getting portfolio summary: {e}")
            return {
                "total_value": 0,
                "cash": 0,
                "positions_count": 0,
                "positions": [],
                "error": str(e)
            }

    def calculate_rebalancing_trades(self) -> List[Dict[str, Any]]:
        """Calculate trades needed to rebalance to target allocations"""
        current_allocations = self.get_current_allocations()
        account_info = self.broker.get_account_info()

        if not account_info or not self.target_allocations:
            return []

        total_value = account_info["portfolio_value"]
        trades = []

        for symbol, target_weight in self.target_allocations.items():
            current_weight = current_allocations.get(symbol, 0)
            target_value = total_value * target_weight
            current_value = total_value * current_weight

            value_difference = target_value - current_value

            # Skip small differences (less than 1% of portfolio)
            if abs(value_difference) < total_value * 0.01:
                continue

            # Get current price
            quote = self.broker.get_latest_quote(symbol)
            if not quote:
                logger.warning(f"Could not get quote for {symbol}, skipping")
                continue

            current_price = (
                quote["ask_price"] if value_difference > 0 else quote["bid_price"]
            )
            quantity = int(abs(value_difference) / current_price)

            if quantity > 0:
                side = "buy" if value_difference > 0 else "sell"
                trades.append(
                    {
                        "symbol": symbol,
                        "side": side,
                        "quantity": quantity,
                        "estimated_value": quantity * current_price,
                        "reason": "rebalancing",
                    }
                )

        logger.info(f"Calculated {len(trades)} rebalancing trades")
        return trades

    def execute_rebalancing(self) -> List[Dict[str, Any]]:
        """Execute portfolio rebalancing"""
        trades = self.calculate_rebalancing_trades()
        executed_trades = []

        for trade in trades:
            order_result = self.order_manager.place_market_order(
                symbol=trade["symbol"],
                quantity=trade["quantity"],
                side=trade["side"],
                strategy="rebalancing",
            )

            if order_result:
                executed_trades.append(
                    {
                        **trade,
                        "order_id": order_result["order_id"],
                        "status": "executed",
                    }
                )
            else:
                executed_trades.append({**trade, "status": "failed"})

        logger.info(f"Executed {len(executed_trades)} rebalancing trades")
        return executed_trades

    def calculate_portfolio_risk(self) -> Dict[str, Any]:
        """Calculate portfolio risk metrics"""
        positions = self.broker.get_positions()

        if not positions:
            return {"total_risk": 0, "concentration": 0, "diversification_score": 0}

        # Calculate position concentrations
        position_weights = []
        for pos in positions:
            weight = pos["market_value"] / sum(p["market_value"] for p in positions)
            position_weights.append(weight)

        # Herfindahl-Hirschman Index for concentration
        concentration = sum(w**2 for w in position_weights)

        # Diversification score (inverse of concentration, scaled 0-1)
        diversification_score = 1 - concentration

        # Risk based on position sizes and volatility (simplified)
        # In a real implementation, you'd use covariance matrix
        total_risk = sum(abs(w) for w in position_weights) / len(position_weights)

        return {
            "total_risk": total_risk,
            "concentration": concentration,
            "diversification_score": diversification_score,
            "largest_position": max(position_weights) if position_weights else 0,
            "position_count": len(positions),
        }

    def check_risk_limits(self) -> List[str]:
        """Check if portfolio violates risk limits"""
        violations = []
        risk_metrics = self.calculate_portfolio_risk()
        positions = self.broker.get_positions()

        # Check concentration limits
        if risk_metrics["concentration"] > 0.3:  # More than 30% in one position
            violations.append("High concentration risk")

        # Check position size limits
        account_info = self.broker.get_account_info()
        if account_info:
            total_value = account_info["portfolio_value"]
            for pos in positions:
                weight = pos["market_value"] / total_value
                if weight > MAX_POSITION_SIZE:
                    violations.append(
                        f"Position {pos['symbol']} exceeds size limit ({weight:.1%} > {MAX_POSITION_SIZE:.1%})"
                    )

        # Check total risk
        if risk_metrics["total_risk"] > RISK_PER_TRADE * 5:  # 5x normal risk
            violations.append("Portfolio risk exceeds threshold")

        return violations

    def optimize_portfolio(
        self, expected_returns: Dict[str, float], covariance_matrix: pd.DataFrame
    ) -> Dict[str, float]:
        """Optimize portfolio using Modern Portfolio Theory"""
        # Simplified Markowitz optimization
        symbols = list(expected_returns.keys())

        if len(symbols) < 2:
            return {symbols[0]: 1.0} if symbols else {}

        # Minimize portfolio variance for given return (simplified)
        # In practice, you'd use scipy.optimize or similar

        # Equal weight as fallback
        equal_weight = 1.0 / len(symbols)
        optimal_weights = dict.fromkeys(symbols, equal_weight)

        logger.info(f"Optimized portfolio weights: {optimal_weights}")
        return optimal_weights

    def get_portfolio_performance(
        self, start_date: datetime = None, end_date: datetime = None
    ) -> Dict[str, Any]:
        """Calculate portfolio performance metrics"""
        if not start_date:
            start_date = datetime.utcnow() - timedelta(days=365)
        if not end_date:
            end_date = datetime.utcnow()

        # Get historical portfolio values (simplified)
        # In a real implementation, you'd track daily portfolio values

        account_info = self.broker.get_account_info()
        if not account_info:
            return {}

        current_value = account_info["portfolio_value"]

        # Calculate returns (simplified - assumes starting value)
        # This is a placeholder; real implementation would use historical data
        total_return = 0.0  # Placeholder
        annualized_return = 0.0  # Placeholder

        # Calculate Sharpe ratio (simplified)
        sharpe_ratio = 0.0  # Placeholder

        # Calculate maximum drawdown (simplified)
        max_drawdown = 0.0  # Placeholder

        return {
            "current_value": current_value,
            "total_return": total_return,
            "annualized_return": annualized_return,
            "sharpe_ratio": sharpe_ratio,
            "max_drawdown": max_drawdown,
            "period_start": start_date,
            "period_end": end_date,
        }

    def generate_portfolio_report(self) -> Dict[str, Any]:
        """Generate comprehensive portfolio report"""
        account_info = self.broker.get_account_info()
        positions = self.broker.get_positions()
        allocations = self.get_current_allocations()
        risk_metrics = self.calculate_portfolio_risk()
        performance = self.get_portfolio_performance()
        risk_violations = self.check_risk_limits()

        report = {
            "account_info": account_info,
            "positions": positions,
            "allocations": allocations,
            "risk_metrics": risk_metrics,
            "performance": performance,
            "risk_violations": risk_violations,
            "target_allocations": self.target_allocations,
            "generated_at": datetime.utcnow(),
        }

        logger.info("Generated portfolio report")
        return report

    def set_risk_limits(self, limits: Dict[str, Any]) -> None:
        """Set risk management limits"""
        self.risk_limits.update(limits)
        logger.info(f"Set risk limits: {limits}")

    def get_sector_allocation(self) -> Dict[str, Any]:
        """Get portfolio allocation by sector"""
        positions = self.broker.get_positions()
        sector_allocation = {}

        for pos in positions:
            # In a real implementation, you'd look up sector from a database
            # For now, use placeholder sectors
            sector = self._get_sector_for_symbol(pos["symbol"])
            weight = pos["market_value"]

            if sector in sector_allocation:
                sector_allocation[sector] += weight
            else:
                sector_allocation[sector] = weight

        # Convert to percentages
        total_value = sum(sector_allocation.values())
        if total_value > 0:
            sector_allocation = {
                sector: weight / total_value
                for sector, weight in sector_allocation.items()
            }

        return sector_allocation

    def _calculate_sector_weights(
        self, holdings: List[Dict[str, Any]]
    ) -> Dict[str, float]:
        """Calculate sector weights from holdings data"""
        sector_weights = {}
        total_value = sum(holding["market_value"] for holding in holdings)

        for holding in holdings:
            sector = holding.get("sector", "Unknown")
            weight = holding["market_value"] / total_value if total_value > 0 else 0

            if sector in sector_weights:
                sector_weights[sector] += weight
            else:
                sector_weights[sector] = weight

        return sector_weights

    def _get_sector_for_symbol(self, symbol: str) -> str:
        """Get sector for a symbol (simplified implementation)"""
        # This would typically query a database or API
        # For demo purposes, return placeholder sectors
        sector_map = {
            "AAPL": "Technology",
            "MSFT": "Technology",
            "GOOGL": "Technology",
            "AMZN": "Consumer Discretionary",
            "TSLA": "Consumer Discretionary",
            "NVDA": "Technology",
            "META": "Technology",
            "NFLX": "Communication Services",
            "BABA": "Consumer Discretionary",
            "ORCL": "Technology",
        }

        return sector_map.get(symbol, "Unknown")

    def calculate_beta_portfolio(self, market_symbol: str = "SPY") -> float:
        """Calculate portfolio beta"""
        positions = self.broker.get_positions()

        if not positions:
            return 1.0

        # Simplified beta calculation
        # In practice, you'd calculate weighted average of individual betas
        sum(pos["market_value"] for pos in positions)

        # Placeholder - assume average beta of 1.1
        portfolio_beta = 1.1

        return portfolio_beta

    def update_portfolio_value(self) -> None:
        """Update cached portfolio value"""
        try:
            if self.broker:
                account = self.broker.get_account()
                self._cached_portfolio_value = float(account.get("portfolio_value", 0))
                logger.debug(f"Portfolio value updated: ${self._cached_portfolio_value:,.2f}")
        except Exception as e:
            logger.error(f"Error updating portfolio value: {str(e)}")
            # Keep previous value if update fails

    def get_portfolio_value(self) -> float:
        """Get current portfolio value"""
        if not hasattr(self, '_cached_portfolio_value'):
            self.update_portfolio_value()
        return getattr(self, '_cached_portfolio_value', 0.0)

    def needs_rebalance(self, threshold: float = 0.05) -> bool:
        """Check if portfolio needs rebalancing

        Args:
            threshold: Deviation threshold (default 5%)

        Returns:
            True if rebalancing is needed
        """
        try:
            if not self.target_allocations or not self.broker:
                return False

            positions = self.broker.get_positions()
            if not positions:
                return len(self.target_allocations) > 0  # Need to establish positions

            portfolio_value = self.get_portfolio_value()
            if portfolio_value == 0:
                return False

            # Calculate current allocations
            current_allocations = {}
            for pos in positions:
                symbol = pos.get("symbol")
                market_value = abs(float(pos.get("market_value", 0)))
                current_allocations[symbol] = market_value / portfolio_value

            # Check deviations
            for symbol, target_weight in self.target_allocations.items():
                current_weight = current_allocations.get(symbol, 0.0)
                deviation = abs(current_weight - target_weight)

                if deviation > threshold:
                    logger.info(f"{symbol} deviation {deviation:.2%} exceeds threshold {threshold:.2%}")
                    return True

            return False

        except Exception as e:
            logger.error(f"Error checking rebalance need: {str(e)}")
            return False
