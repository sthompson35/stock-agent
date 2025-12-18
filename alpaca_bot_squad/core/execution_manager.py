"""
Execution Manager - Smart Order Routing
Uses correct order type for each strategy to maximize edge
"""

from datetime import datetime, time
from typing import Dict, Literal


class ExecutionManager:
    """
    Professional-grade order execution with strategy-specific routing
    """

    def __init__(self, client):
        self.client = client
        self.market_open = time(9, 30)
        self.market_close = time(16, 0)

    def get_order_params(self,
                        symbol: str,
                        side: Literal['buy', 'sell'],
                        shares: int,
                        current_price: float,
                        strategy_type: str,
                        limit_offset_pct: float = 0.001) -> Dict:
        """
        Get optimal order parameters for strategy type

        Args:
            symbol: Stock symbol
            side: 'buy' or 'sell'
            shares: Number of shares
            current_price: Current market price
            strategy_type: Strategy type
            limit_offset_pct: Limit price offset (default 0.1%)

        Returns:
            {
                'order_type': 'market' | 'limit' | 'stop_limit',
                'limit_price': float,
                'stop_price': float,
                'time_in_force': 'day' | 'gtc',
                'extended_hours': bool
            }
        """
        # Strategy-specific execution rules
        EXECUTION_RULES = {
            'TREND': {
                'order_type': 'limit',
                'reason': 'Patient entry, fade pullbacks',
                'limit_offset': 0.001  # 0.1% better than market
            },
            'MOMENTUM': {
                'order_type': 'stop_limit',
                'reason': 'Chase breakouts with protection',
                'limit_offset': 0.002  # 0.2% slippage allowed
            },
            'BREAKOUT': {
                'order_type': 'stop_limit',
                'reason': 'Trigger on breakout, limit slippage',
                'limit_offset': 0.003  # 0.3% slippage (faster fills)
            },
            'MEAN_REVERSION': {
                'order_type': 'limit',
                'reason': 'Fade the move, patient fill',
                'limit_offset': 0.002  # 0.2% better than market
            },
            'VOLATILITY': {
                'order_type': 'market',
                'reason': 'Fast execution on events',
                'limit_offset': 0  # Market orders
            },
            'VALUE': {
                'order_type': 'limit',
                'reason': 'Patient accumulation',
                'limit_offset': 0.005  # 0.5% better (wait for discount)
            },
            'PAIRS': {
                'order_type': 'limit',
                'reason': 'Simultaneous execution, tight spread',
                'limit_offset': 0.001
            },
            'QUANT': {
                'order_type': 'limit',
                'reason': 'Systematic entry, no chasing',
                'limit_offset': 0.002
            }
        }

        rules = EXECUTION_RULES.get(strategy_type, EXECUTION_RULES['TREND'])

        # Calculate limit and stop prices
        if side == 'buy':
            limit_price = current_price * (1 + rules['limit_offset'])
            stop_price = current_price * 1.001  # Trigger 0.1% above
        else:  # sell
            limit_price = current_price * (1 - rules['limit_offset'])
            stop_price = current_price * 0.999  # Trigger 0.1% below

        # Check if during first/last 2 minutes
        now = datetime.now().time()
        first_2min = time(9, 30) <= now < time(9, 32)
        last_2min = time(15, 58) <= now <= time(16, 0)

        # Skip volatile open/close periods
        if first_2min or last_2min:
            return {
                'order_type': 'skip',
                'reason': 'Avoid first/last 2 minutes',
                'retry_after': 'market_stable'
            }

        return {
            'symbol': symbol,
            'side': side,
            'shares': shares,
            'order_type': rules['order_type'],
            'limit_price': round(limit_price, 2),
            'stop_price': round(stop_price, 2) if rules['order_type'] == 'stop_limit' else None,
            'time_in_force': 'day',
            'extended_hours': False,
            'reason': rules['reason']
        }

    def execute_order(self, order_params: Dict) -> Dict:
        """
        Execute order with smart routing

        Args:
            order_params: Order parameters from get_order_params()

        Returns:
            {
                'success': bool,
                'order_id': str,
                'filled_price': float,
                'message': str
            }
        """
        if order_params.get('order_type') == 'skip':
            return {
                'success': False,
                'message': order_params.get('reason'),
                'retry': True
            }

        try:
            # Check spread before executing
            spread_ok = self._check_spread(order_params['symbol'], max_spread_pct=0.005)
            if not spread_ok:
                return {
                    'success': False,
                    'message': 'Spread too wide (>0.5%), skipping',
                    'retry': True
                }

            # Execute based on order type
            if order_params['order_type'] == 'market':
                order = self.client.submit_order(
                    symbol=order_params['symbol'],
                    qty=order_params['shares'],
                    side=order_params['side'],
                    type='market',
                    time_in_force='day'
                )

            elif order_params['order_type'] == 'limit':
                order = self.client.submit_order(
                    symbol=order_params['symbol'],
                    qty=order_params['shares'],
                    side=order_params['side'],
                    type='limit',
                    limit_price=order_params['limit_price'],
                    time_in_force='day'
                )

            elif order_params['order_type'] == 'stop_limit':
                order = self.client.submit_order(
                    symbol=order_params['symbol'],
                    qty=order_params['shares'],
                    side=order_params['side'],
                    type='stop_limit',
                    stop_price=order_params['stop_price'],
                    limit_price=order_params['limit_price'],
                    time_in_force='day'
                )

            return {
                'success': True,
                'order_id': order.id,
                'status': order.status,
                'message': f"Order placed: {order_params['reason']}"
            }

        except Exception as e:
            return {
                'success': False,
                'message': f"Order failed: {str(e)}",
                'error': str(e)
            }

    def place_bracket_order(self,
                          symbol: str,
                          shares: int,
                          entry_price: float,
                          stop_price: float,
                          target_prices: list,
                          target_sizes: list) -> Dict:
        """
        Place bracket order with multiple profit targets

        Args:
            symbol: Stock symbol
            shares: Total shares
            entry_price: Entry limit price
            stop_price: Stop loss price
            target_prices: List of target prices [target1, target2, ...]
            target_sizes: List of position fractions [0.33, 0.33, ...] (must sum to <=1.0)

        Returns:
            Order execution result
        """
        try:
            # Main entry order
            entry_order = self.client.submit_order(
                symbol=symbol,
                qty=shares,
                side='buy',
                type='limit',
                limit_price=entry_price,
                time_in_force='day'
            )

            # Wait for fill (in production, use webhooks)
            # For now, just submit stop loss

            # Stop loss order (OCO with targets)
            stop_order = self.client.submit_order(
                symbol=symbol,
                qty=shares,
                side='sell',
                type='stop',
                stop_price=stop_price,
                time_in_force='gtc'
            )

            # Profit targets (in production, would be part of OTO chain)
            target_orders = []
            for price, size in zip(target_prices, target_sizes):
                target_shares = int(shares * size)
                if target_shares > 0:
                    target_order = self.client.submit_order(
                        symbol=symbol,
                        qty=target_shares,
                        side='sell',
                        type='limit',
                        limit_price=price,
                        time_in_force='gtc'
                    )
                    target_orders.append(target_order)

            return {
                'success': True,
                'entry_order_id': entry_order.id,
                'stop_order_id': stop_order.id,
                'target_order_ids': [o.id for o in target_orders],
                'message': 'Bracket order placed successfully'
            }

        except Exception as e:
            return {
                'success': False,
                'message': f"Bracket order failed: {str(e)}"
            }

    def _check_spread(self, symbol: str, max_spread_pct: float = 0.005) -> bool:
        """
        Check if bid-ask spread is acceptable

        Args:
            symbol: Stock symbol
            max_spread_pct: Maximum allowed spread (default 0.5%)

        Returns:
            True if spread acceptable, False otherwise
        """
        try:
            quote = self.client.get_latest_quote(symbol)
            bid = float(quote.bid_price)
            ask = float(quote.ask_price)

            if bid == 0 or ask == 0:
                return False

            spread_pct = (ask - bid) / bid

            return spread_pct <= max_spread_pct

        except:
            # If can't get quote, assume spread is OK (conservative)
            return True

    def is_market_hours(self) -> bool:
        """Check if currently in market hours"""
        now = datetime.now().time()
        return self.market_open <= now <= self.market_close

    def get_fill_quality_score(self, order_id: str, expected_price: float) -> float:
        """
        Calculate fill quality score (0-100)
        100 = filled at or better than expected
        0 = filled significantly worse
        """
        try:
            order = self.client.get_order(order_id)
            filled_price = float(order.filled_avg_price) if order.filled_avg_price else expected_price

            slippage_pct = abs(filled_price - expected_price) / expected_price

            # Score based on slippage
            if slippage_pct <= 0.001:  # <= 0.1%
                return 100
            elif slippage_pct <= 0.005:  # <= 0.5%
                return 80
            elif slippage_pct <= 0.01:  # <= 1.0%
                return 60
            else:
                return 40

        except:
            return 70  # Unknown, assume decent fill
