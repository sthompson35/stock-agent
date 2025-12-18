from datetime import datetime, timedelta
from typing import TYPE_CHECKING, Any, Dict, List, Optional, Tuple

import pandas as pd

from config.logging_config import get_logger
from config.settings import MAX_POSITION_SIZE, RISK_PER_TRADE, STOP_LOSS_PERCENTAGE

from .broker_interface import BrokerInterface

if TYPE_CHECKING:
    from .risk_manager import RiskManager

logger = get_logger(__name__)


class OrderManager:
    """Manages order placement and execution"""

    def __init__(
        self,
        broker: Optional[BrokerInterface] = None,
        risk_manager: Optional["RiskManager"] = None,
    ):
        self.broker = broker or BrokerInterface()
        if risk_manager is None:
            # Import here to avoid circular import
            from .risk_manager import RiskManager

            self.risk_manager = RiskManager()
        else:
            self.risk_manager = risk_manager
        self.pending_orders = {}
        self.active_positions = {}

    def calculate_position_size(
        self,
        symbol: str,
        entry_price: float,
        account_value: float,
        risk_amount: float = None,
    ) -> int:
        """Calculate position size based on risk management"""
        if not risk_amount:
            risk_amount = account_value * RISK_PER_TRADE

        # Calculate stop loss distance
        stop_loss_price = entry_price * (1 - STOP_LOSS_PERCENTAGE)
        risk_per_share = entry_price - stop_loss_price

        if risk_per_share <= 0:
            return 0

        # Maximum position size based on risk
        max_shares_risk = int(risk_amount / risk_per_share)

        # Maximum position size based on portfolio allocation
        max_value_allocation = account_value * MAX_POSITION_SIZE
        max_shares_allocation = int(max_value_allocation / entry_price)

        # Take the minimum of the two constraints
        position_size = min(max_shares_risk, max_shares_allocation)

        # Ensure minimum order size
        position_size = max(position_size, 1)

        logger.info(f"Calculated position size for {symbol}: {position_size} shares")
        return position_size

    def place_market_order(
        self, symbol: str, quantity: int, side: str, strategy: str = None
    ) -> Optional[Dict[str, Any]]:
        """Place a market order with validation"""
        if quantity <= 0:
            logger.error("Invalid quantity for order")
            return None

        # Check if market is open
        if not self.broker.is_market_open():
            logger.warning("Market is closed, cannot place market order")
            return None

        # Get current price for position sizing validation
        quote = self.broker.get_latest_quote(symbol)
        if not quote:
            logger.error(f"Could not get quote for {symbol}")
            return None

        current_price = quote["ask_price"] if side == "buy" else quote["bid_price"]

        # Validate position size
        account_info = self.broker.get_account_info()
        if account_info:
            account_value = account_info["portfolio_value"]
            max_quantity = self.calculate_position_size(
                symbol, current_price, account_value
            )

            if quantity > max_quantity:
                logger.warning(
                    f"Reducing order size from {quantity} to {max_quantity} for risk management"
                )
                quantity = max_quantity

        # Place the order
        order_result = self.broker.submit_market_order(symbol, quantity, side)

        if order_result:
            order_result["strategy"] = strategy
            order_result["entry_price"] = current_price
            self.pending_orders[order_result["order_id"]] = order_result

            logger.info(
                f"Placed {side} order for {quantity} shares of {symbol} at market price"
            )

            # Set up stop loss order
            self._place_stop_loss_order(symbol, quantity, side, current_price)

        return order_result

    def place_limit_order(
        self,
        symbol: str,
        quantity: int,
        side: str,
        limit_price: float,
        strategy: str = None,
    ) -> Optional[Dict[str, Any]]:
        """Place a limit order"""
        if quantity <= 0 or limit_price <= 0:
            logger.error("Invalid quantity or limit price")
            return None

        # Validate limit price is reasonable
        quote = self.broker.get_latest_quote(symbol)
        if quote:
            current_price = quote["ask_price"] if side == "buy" else quote["bid_price"]

            # Check if limit price is too far from current price
            price_diff = abs(limit_price - current_price) / current_price
            if price_diff > 0.1:  # 10% difference
                logger.warning(
                    f"Limit price {limit_price} is {price_diff:.1%} away from current price {current_price}"
                )

        order_result = self.broker.submit_limit_order(
            symbol, quantity, side, limit_price
        )

        if order_result:
            order_result["strategy"] = strategy
            self.pending_orders[order_result["order_id"]] = order_result

            logger.info(
                f"Placed {side} limit order for {quantity} shares of {symbol} at ${limit_price}"
            )

        return order_result

    def place_stop_order(
        self,
        symbol: str,
        quantity: int,
        side: str,
        stop_price: float,
        strategy: str = None,
    ) -> Optional[Dict[str, Any]]:
        """Place a stop order"""
        if quantity <= 0 or stop_price <= 0:
            logger.error("Invalid quantity or stop price")
            return None

        order_result = self.broker.submit_stop_order(symbol, quantity, side, stop_price)

        if order_result:
            order_result["strategy"] = strategy
            self.pending_orders[order_result["order_id"]] = order_result

            logger.info(
                f"Placed {side} stop order for {quantity} shares of {symbol} at ${stop_price}"
            )

        return order_result

    def _place_stop_loss_order(
        self, symbol: str, quantity: int, side: str, entry_price: float
    ) -> None:
        """Place a stop loss order for risk management"""
        if side == "buy":
            # For long positions, stop loss is below entry
            stop_price = entry_price * (1 - STOP_LOSS_PERCENTAGE)
            stop_side = "sell"
        else:
            # For short positions, stop loss is above entry
            stop_price = entry_price * (1 + STOP_LOSS_PERCENTAGE)
            stop_side = "buy"

        # Place stop order
        stop_order = self.broker.submit_stop_order(
            symbol, quantity, stop_side, stop_price
        )

        if stop_order:
            stop_order["type"] = "stop_loss"
            self.pending_orders[stop_order["order_id"]] = stop_order
            logger.info(f"Placed stop loss order for {symbol} at ${stop_price}")

    def cancel_order(self, order_id: str) -> bool:
        """Cancel an order"""
        success = self.broker.cancel_order(order_id)

        if success and order_id in self.pending_orders:
            del self.pending_orders[order_id]
            logger.info(f"Cancelled order {order_id}")

        return success

    def cancel_all_orders(self, symbol: str = None) -> int:
        """Cancel all orders, optionally for a specific symbol"""
        orders = self.broker.get_orders(status="open")

        cancelled_count = 0
        for order in orders:
            if not symbol or order["symbol"] == symbol:
                if self.cancel_order(order["order_id"]):
                    cancelled_count += 1

        logger.info(f"Cancelled {cancelled_count} orders")
        return cancelled_count

    def get_order_status(self, order_id: str) -> Optional[Dict[str, Any]]:
        """Get status of a specific order"""
        return self.broker.get_order(order_id)

    def get_pending_orders(self) -> List[Dict[str, Any]]:
        """Get all pending orders"""
        # Update status from broker
        current_orders = self.broker.get_orders(status="open")

        # Update our tracking
        current_order_ids = {order["order_id"] for order in current_orders}
        self.pending_orders = {
            oid: order
            for oid, order in self.pending_orders.items()
            if oid in current_order_ids
        }

        return list(self.pending_orders.values())

    def get_filled_orders(
        self, symbol: str = None, days_back: int = 7
    ) -> List[Dict[str, Any]]:
        """Get recently filled orders"""
        all_orders = self.broker.get_orders(limit=500)

        # Filter filled orders
        filled_orders = [
            order
            for order in all_orders
            if order["status"] in ["filled", "partially_filled"]
            and (not symbol or order["symbol"] == symbol)
        ]

        # Filter by date
        cutoff_date = datetime.utcnow() - timedelta(days=days_back)
        recent_orders = [
            order
            for order in filled_orders
            if pd.to_datetime(order["filled_at"]) > cutoff_date
        ]

        return recent_orders

    def update_positions(self) -> Dict[str, Dict[str, Any]]:
        """Update and return current positions"""
        positions = self.broker.get_positions()

        # Update our tracking
        self.active_positions = {pos["symbol"]: pos for pos in positions}

        return self.active_positions

    def get_position(self, symbol: str) -> Optional[Dict[str, Any]]:
        """Get position for a specific symbol"""
        return self.broker.get_position(symbol)

    def close_position(
        self, symbol: str, quantity: Optional[int] = None
    ) -> Optional[Dict[str, Any]]:
        """Close a position"""
        position = self.get_position(symbol)

        if not position:
            logger.warning(f"No position found for {symbol}")
            return None

        current_quantity = position["quantity"]

        if quantity is None:
            quantity = abs(current_quantity)
        elif quantity > abs(current_quantity):
            logger.warning(
                f"Requested quantity {quantity} exceeds position size {abs(current_quantity)}"
            )
            quantity = abs(current_quantity)

        # Determine side (opposite of current position)
        side = "sell" if current_quantity > 0 else "buy"

        # Place market order to close
        order_result = self.place_market_order(
            symbol, quantity, side, strategy="position_close"
        )

        if order_result:
            logger.info(f"Closed position for {quantity} shares of {symbol}")

        return order_result

    def get_portfolio_summary(self) -> Dict[str, Any]:
        """Get portfolio summary"""
        account_info = self.broker.get_account_info()
        positions = self.update_positions()

        if not account_info:
            return {}

        total_value = account_info["portfolio_value"]
        cash = account_info["cash"]

        # Calculate position values
        position_values = []
        for pos in positions.values():
            position_values.append(
                {
                    "symbol": pos["symbol"],
                    "value": pos["market_value"],
                    "unrealized_pl": pos["unrealized_pl"],
                    "weight": (
                        pos["market_value"] / total_value if total_value > 0 else 0
                    ),
                }
            )

        return {
            "total_value": total_value,
            "cash": cash,
            "positions": position_values,
            "position_count": len(positions),
            "timestamp": datetime.utcnow(),
        }

    def validate_order(
        self,
        symbol: str,
        quantity: int,
        side: str,
        order_type: str,
        price: float = None,
    ) -> Tuple[bool, str]:
        """Validate an order before placement"""
        # Check basic parameters
        if quantity <= 0:
            return False, "Quantity must be positive"

        if side not in ["buy", "sell"]:
            return False, "Side must be 'buy' or 'sell'"

        if order_type not in ["market", "limit", "stop"]:
            return False, "Invalid order type"

        # Check market status
        if not self.broker.is_market_open() and order_type == "market":
            return False, "Market is closed"

        # Check account balance for buy orders
        if side == "buy":
            account_info = self.broker.get_account_info()
            if account_info:
                estimated_cost = quantity * (price if price else 100)  # Rough estimate
                if estimated_cost > account_info["buying_power"]:
                    return (
                        False,
                        f"Insufficient buying power. Required: ${estimated_cost}, Available: ${account_info['buying_power']}",
                    )

        # Check position size limits
        if side == "buy":
            account_info = self.broker.get_account_info()
            if account_info:
                max_quantity = self.calculate_position_size(
                    symbol, price or 100, account_info["portfolio_value"]
                )
                if quantity > max_quantity:
                    return (
                        False,
                        f"Order size exceeds risk limits. Max allowed: {max_quantity}",
                    )

        return True, "Order is valid"

    def place_order(
        self,
        symbol: str,
        quantity: int,
        side: str,
        order_type: str = "market",
        price: Optional[float] = None,
        strategy: str = None,
    ) -> Optional[Dict[str, Any]]:
        """Generic method to place orders of different types"""
        # Risk validation
        is_valid, reason = self.risk_manager.validate_order(
            symbol, quantity, side, price or 100.0
        )
        if not is_valid:
            raise ValueError(f"Order rejected by risk manager: {reason}")

        if order_type == "market":
            return self.place_market_order(symbol, quantity, side, strategy)
        elif order_type == "limit":
            if price is None:
                raise ValueError("Price required for limit orders")
            return self.place_limit_order(symbol, quantity, side, price, strategy)
        elif order_type == "stop":
            if price is None:
                raise ValueError("Price required for stop orders")
            return self.place_stop_order(symbol, quantity, side, price, strategy)
        else:
            raise ValueError(f"Unsupported order type: {order_type}")

    def add_stop_loss(
        self, order_id: str, stop_price: float, symbol: str, quantity: int
    ) -> bool:
        """Add stop loss order to an existing position"""
        try:
            # Place stop order to sell at stop price
            stop_order = self.broker.place_stop_order(
                symbol, quantity, stop_price, "sell"
            )
            if stop_order and stop_order.get("status") == "accepted":
                logger.info(f"Stop loss order placed for {symbol} at ${stop_price}")
                return True
            else:
                logger.error(f"Failed to place stop loss order for {symbol}")
                return False
        except Exception as e:
            logger.error(f"Error placing stop loss order: {e}")
            return False
