from datetime import datetime, timedelta
from typing import Any, Dict, List, Optional
from unittest.mock import Mock

import pandas as pd
from alpaca.data import StockHistoricalDataClient, TimeFrame
from alpaca.trading import TradingClient

from config.logging_config import get_logger
from config.settings import settings

logger = get_logger(__name__)


class BrokerInterface:
    """Interface to Alpaca trading API"""

    def __init__(self, trading_client=None, data_client=None):
        self.api_key = settings.alpaca_paper_api_key or settings.alpaca_api_key
        self.secret_key = settings.alpaca_paper_secret_key or settings.alpaca_secret_key
        self.base_url = settings.alpaca_paper_base_url or settings.alpaca_base_url

        if trading_client is not None:
            self.trading_client = trading_client
            self.data_client = data_client or Mock()
        elif not all([self.api_key, self.secret_key]):
            logger.warning(
                "Alpaca API credentials not configured - using mock client for testing"
            )
            # Still try to create clients for testing purposes
            try:
                self.trading_client = TradingClient(
                    api_key=self.api_key or "test_key",
                    secret_key=self.secret_key or "test_secret",
                    paper=True if "paper" in self.base_url else False,
                )
                self.data_client = StockHistoricalDataClient(
                    api_key=self.api_key or "test_key",
                    secret_key=self.secret_key or "test_secret",
                )
            except Exception as e:
                logger.warning(f"Failed to create test clients: {str(e)}")
                self.trading_client = None
                self.data_client = None
        else:
            try:
                self.trading_client = TradingClient(
                    api_key=self.api_key,
                    secret_key=self.secret_key,
                    paper=True if "paper" in self.base_url else False,
                )
                self.data_client = StockHistoricalDataClient(
                    api_key=self.api_key, secret_key=self.secret_key
                )
                logger.info("Connected to Alpaca API")
            except Exception as e:
                logger.error(f"Failed to connect to Alpaca API: {str(e)}")
                self.trading_client = None
                self.data_client = None

    @property
    def api(self):
        """Backward compatibility property"""
        return self.trading_client

    def get_account(self) -> Optional[Dict[str, Any]]:
        """Get account information (returns dict for compatibility)"""
        return self.get_account_info()

    def get_account_info(self) -> Optional[Dict[str, Any]]:
        """Get account information"""
        if not self.trading_client:
            return None

        try:
            account = self.trading_client.get_account()
            return {
                "account_id": account.id,
                "cash": float(account.cash),
                "portfolio_value": float(account.portfolio_value),
                "buying_power": float(account.buying_power),
                "daytrade_count": account.daytrade_count,
                "status": str(account.status),
                "equity": float(account.equity),
                "multiplier": str(account.multiplier),
            }
        except Exception as e:
            logger.error(f"Error getting account info: {str(e)}")
            return None

    def get_positions(self) -> List[Dict[str, Any]]:
        """Get current positions"""
        if not self.trading_client:
            return []

        try:
            positions = self.trading_client.get_all_positions()
            return [
                {
                    "symbol": pos.symbol,
                    "quantity": float(pos.qty),
                    "avg_entry_price": float(pos.avg_entry_price),
                    "current_price": float(pos.current_price),
                    "market_value": float(pos.market_value),
                    "unrealized_pl": float(pos.unrealized_pl),
                    "unrealized_plpc": float(pos.unrealized_plpc),
                }
                for pos in positions
            ]
        except Exception as e:
            logger.error(f"Error getting positions: {str(e)}")
            return []

    def get_position(self, symbol: str) -> Optional[Dict[str, Any]]:
        """Get position for specific symbol"""
        if not self.api:
            return None

        try:
            position = self.api.get_position(symbol)
            return {
                "symbol": position.symbol,
                "quantity": float(position.qty),
                "avg_entry_price": float(position.avg_entry_price),
                "current_price": float(position.current_price),
                "market_value": float(position.market_value),
                "unrealized_pl": float(position.unrealized_pl),
                "unrealized_plpc": float(position.unrealized_plpc),
            }
        except Exception as e:
            logger.error(f"Error getting position for {symbol}: {str(e)}")
            return None

    def submit_market_order(
        self, symbol: str, quantity: int, side: str, time_in_force: str = "gtc"
    ) -> Optional[Dict[str, Any]]:
        """Submit a market order"""
        if not self.api:
            return None

        try:
            order = self.api.submit_order(
                symbol=symbol,
                qty=quantity,
                side=side,
                type="market",
                time_in_force=time_in_force,
            )

            return {
                "order_id": order.id,
                "symbol": order.symbol,
                "quantity": float(order.qty),
                "side": order.side,
                "type": order.type,
                "status": order.status,
                "submitted_at": order.submitted_at,
            }
        except Exception as e:
            logger.error(f"Error submitting market order for {symbol}: {str(e)}")
            return None

    def submit_limit_order(
        self,
        symbol: str,
        quantity: int,
        side: str,
        limit_price: float,
        time_in_force: str = "gtc",
    ) -> Optional[Dict[str, Any]]:
        """Submit a limit order"""
        if not self.api:
            return None

        try:
            order = self.api.submit_order(
                symbol=symbol,
                qty=quantity,
                side=side,
                type="limit",
                limit_price=limit_price,
                time_in_force=time_in_force,
            )

            return {
                "order_id": order.id,
                "symbol": order.symbol,
                "quantity": float(order.qty),
                "side": order.side,
                "type": order.type,
                "limit_price": limit_price,
                "status": order.status,
                "submitted_at": order.submitted_at,
            }
        except Exception as e:
            logger.error(f"Error submitting limit order for {symbol}: {str(e)}")
            return None

    def submit_stop_order(
        self,
        symbol: str,
        quantity: int,
        side: str,
        stop_price: float,
        time_in_force: str = "gtc",
    ) -> Optional[Dict[str, Any]]:
        """Submit a stop order"""
        if not self.api:
            return None

        try:
            order = self.api.submit_order(
                symbol=symbol,
                qty=quantity,
                side=side,
                type="stop",
                stop_price=stop_price,
                time_in_force=time_in_force,
            )

            return {
                "order_id": order.id,
                "symbol": order.symbol,
                "quantity": float(order.qty),
                "side": order.side,
                "type": order.type,
                "stop_price": stop_price,
                "status": order.status,
                "submitted_at": order.submitted_at,
            }
        except Exception as e:
            logger.error(f"Error submitting stop order for {symbol}: {str(e)}")
            return None

    def cancel_order(self, order_id: str) -> bool:
        """Cancel an order"""
        if not self.api:
            return False

        try:
            self.api.cancel_order(order_id)
            logger.info(f"Cancelled order: {order_id}")
            return True
        except Exception as e:
            logger.error(f"Error cancelling order {order_id}: {str(e)}")
            return False

    def get_orders(self, status: str = None, limit: int = 100) -> List[Dict[str, Any]]:
        """Get orders"""
        if not self.api:
            return []

        try:
            orders = self.api.list_orders(status=status, limit=limit)
            return [
                {
                    "order_id": order.id,
                    "symbol": order.symbol,
                    "quantity": float(order.qty),
                    "side": order.side,
                    "type": order.type,
                    "status": order.status,
                    "submitted_at": order.submitted_at,
                    "filled_at": order.filled_at,
                    "filled_qty": float(order.filled_qty) if order.filled_qty else 0,
                    "filled_avg_price": (
                        float(order.filled_avg_price) if order.filled_avg_price else 0
                    ),
                }
                for order in orders
            ]
        except Exception as e:
            logger.error(f"Error getting orders: {str(e)}")
            return []

    def get_order(self, order_id: str) -> Optional[Dict[str, Any]]:
        """Get specific order details"""
        if not self.api:
            return None

        try:
            order = self.api.get_order(order_id)
            return {
                "order_id": order.id,
                "symbol": order.symbol,
                "quantity": float(order.qty),
                "side": order.side,
                "type": order.type,
                "status": order.status,
                "submitted_at": order.submitted_at,
                "filled_at": order.filled_at,
                "filled_qty": float(order.filled_qty) if order.filled_qty else 0,
                "filled_avg_price": (
                    float(order.filled_avg_price) if order.filled_avg_price else 0
                ),
            }
        except Exception as e:
            logger.error(f"Error getting order {order_id}: {str(e)}")
            return None

    def get_historical_data(
        self,
        symbol: str,
        timeframe: str = "1D",
        start: datetime = None,
        end: datetime = None,
    ) -> pd.DataFrame:
        """Get historical market data"""
        if not self.api:
            return pd.DataFrame()

        try:
            # Convert timeframe string to TimeFrame enum
            timeframe_map = {
                "1Min": TimeFrame.Minute,
                "5Min": TimeFrame.Minute * 5,
                "15Min": TimeFrame.Minute * 15,
                "1H": TimeFrame.Hour,
                "1D": TimeFrame.Day,
            }

            tf = timeframe_map.get(timeframe, TimeFrame.Day)

            # Set default dates if not provided
            if not end:
                end = datetime.utcnow()
            if not start:
                if timeframe == "1D":
                    start = end - timedelta(days=365)
                else:
                    start = end - timedelta(days=30)

            bars = self.api.get_bars(
                symbol=symbol, timeframe=tf, start=start, end=end, adjustment="raw"
            )

            if not bars:
                return pd.DataFrame()

            data = [
                {
                    "timestamp": bar.t,
                    "open": bar.o,
                    "high": bar.h,
                    "low": bar.l,
                    "close": bar.c,
                    "volume": bar.v,
                }
                for bar in bars
            ]

            df = pd.DataFrame(data)
            df["timestamp"] = pd.to_datetime(df["timestamp"])
            df.set_index("timestamp", inplace=True)

            return df

        except Exception as e:
            logger.error(f"Error getting historical data for {symbol}: {str(e)}")
            return pd.DataFrame()

    def get_latest_quote(self, symbol: str) -> Optional[Dict[str, Any]]:
        """Get latest quote for a symbol"""
        if not self.api:
            return None

        try:
            quote = self.api.get_latest_quote(symbol)
            return {
                "symbol": symbol,
                "ask_price": quote.askprice,
                "ask_size": quote.asksize,
                "bid_price": quote.bidprice,
                "bid_size": quote.bidsize,
                "timestamp": quote.timestamp,
            }
        except Exception as e:
            logger.error(f"Error getting quote for {symbol}: {str(e)}")
            return None

    def get_latest_trade(self, symbol: str) -> Optional[Dict[str, Any]]:
        """Get latest trade for a symbol"""
        if not self.api:
            return None

        try:
            trade = self.api.get_latest_trade(symbol)
            return {
                "symbol": symbol,
                "price": trade.price,
                "size": trade.size,
                "timestamp": trade.timestamp,
            }
        except Exception as e:
            logger.error(f"Error getting latest trade for {symbol}: {str(e)}")
            return None

    def is_market_open(self) -> bool:
        """Check if market is currently open"""
        if not self.api:
            return False

        try:
            clock = self.api.get_clock()
            return clock.is_open
        except Exception as e:
            logger.error(f"Error checking market status: {str(e)}")
            return False

    def get_market_hours(self) -> Optional[Dict[str, Any]]:
        """Get market hours"""
        if not self.api:
            return None

        try:
            clock = self.api.get_clock()
            return {
                "is_open": clock.is_open,
                "next_open": clock.next_open,
                "next_close": clock.next_close,
                "timestamp": clock.timestamp,
            }
        except Exception as e:
            logger.error(f"Error getting market hours: {str(e)}")
            return None

    def get_watchlist(self, watchlist_id: str = None) -> List[str]:
        """Get watchlist symbols"""
        if not self.api:
            return []

        try:
            if watchlist_id:
                watchlist = self.api.get_watchlist(watchlist_id)
            else:
                watchlists = self.api.get_watchlists()
                if watchlists:
                    watchlist = watchlists[0]  # Get first watchlist
                else:
                    return []

            return [asset.symbol for asset in watchlist.assets]
        except Exception as e:
            logger.error(f"Error getting watchlist: {str(e)}")
            return []

    def get_current_price(self, symbol: str) -> Optional[Dict[str, float]]:
        """Get current price for a symbol"""
        if not self.api:
            return None

        try:
            quote = self.api.get_last_quote(symbol)
            return {"ask": float(quote.ask_price), "bid": float(quote.bid_price)}
        except Exception as e:
            logger.error(f"Error getting current price for {symbol}: {str(e)}")
            return None

    def place_market_order(
        self, symbol: str, quantity: int, side: str
    ) -> Optional[Dict[str, Any]]:
        """Place a market order"""
        return self.submit_market_order(symbol, quantity, side)

    def place_limit_order(
        self, symbol: str, quantity: int, limit_price: float, side: str
    ) -> Optional[Dict[str, Any]]:
        """Place a limit order"""
        return self.submit_limit_order(symbol, quantity, limit_price, side)

    def place_stop_order(
        self, symbol: str, quantity: int, stop_price: float, side: str
    ) -> Optional[Dict[str, Any]]:
        """Place a stop order"""
        return self.submit_stop_order(symbol, quantity, stop_price, side)
