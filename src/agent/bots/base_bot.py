"""
Base Trading Bot

Foundation class for all trading bots with common functionality.
"""

import time as time_module
from abc import ABC, abstractmethod
from datetime import datetime, time
from enum import Enum
from typing import Any, Dict, List

from trading.broker_interface import BrokerInterface
from trading.portfolio_manager import PortfolioManager
from trading.risk_manager import RiskManager

from config.logging_config import get_logger
from data.data_fetcher import DataFetcher

logger = get_logger(__name__)


class BotStatus(Enum):
    """Bot status states"""
    INITIALIZING = "initializing"
    RUNNING = "running"
    PAUSED = "paused"
    STOPPED = "stopped"
    ERROR = "error"


class BaseBot(ABC):
    """Base class for all trading bots"""

    def __init__(
        self,
        name: str,
        symbols: List[str],
        max_position_size: float = 1000.0,
        stop_loss_pct: float = 0.02,
        take_profit_pct: float = 0.04,
        update_interval: int = 60
    ):
        """
        Initialize base bot

        Args:
            name: Bot name
            symbols: List of symbols to trade
            max_position_size: Maximum position size in dollars
            stop_loss_pct: Stop loss percentage (e.g., 0.02 = 2%)
            take_profit_pct: Take profit percentage
            update_interval: Update interval in seconds
        """
        self.name = name
        self.symbols = symbols
        self.max_position_size = max_position_size
        self.stop_loss_pct = stop_loss_pct
        self.take_profit_pct = take_profit_pct
        self.update_interval = update_interval

        # Initialize components
        self.broker = BrokerInterface()
        self.risk_manager = RiskManager()
        self.portfolio_manager = PortfolioManager()
        self.data_fetcher = DataFetcher()

        # Bot state
        self.status = BotStatus.INITIALIZING
        self.running = False
        self.positions: Dict[str, Dict] = {}
        self.pending_orders: Dict[str, Any] = {}

        # Performance tracking
        self.total_trades = 0
        self.winning_trades = 0
        self.losing_trades = 0
        self.total_pnl = 0.0
        self.start_time = None

        logger.info(f"{self.name} initialized with symbols: {symbols}")

    @abstractmethod
    def generate_signals(self, symbol: str) -> Dict[str, Any]:
        """
        Generate trading signals for a symbol

        Returns:
            Dict with keys: action (BUY/SELL/HOLD), confidence, price, reasons
        """
        pass

    @abstractmethod
    def should_enter_position(self, symbol: str, signal: Dict[str, Any]) -> bool:
        """Determine if should enter a position"""
        pass

    @abstractmethod
    def should_exit_position(self, symbol: str, position: Dict[str, Any]) -> bool:
        """Determine if should exit a position"""
        pass

    def start(self):
        """Start the bot"""
        logger.info(f"Starting {self.name}...")
        self.status = BotStatus.RUNNING
        self.running = True
        self.start_time = datetime.now()

        try:
            self._run_main_loop()
        except KeyboardInterrupt:
            logger.info(f"{self.name} interrupted by user")
            self.stop()
        except Exception as e:
            logger.error(f"{self.name} error: {e}", exc_info=True)
            self.status = BotStatus.ERROR
            self.stop()

    def stop(self):
        """Stop the bot"""
        logger.info(f"Stopping {self.name}...")
        self.running = False
        self.status = BotStatus.STOPPED
        self._print_summary()

    def pause(self):
        """Pause the bot"""
        logger.info(f"Pausing {self.name}...")
        self.status = BotStatus.PAUSED

    def resume(self):
        """Resume the bot"""
        logger.info(f"Resuming {self.name}...")
        self.status = BotStatus.RUNNING

    def _run_main_loop(self):
        """Main trading loop"""
        logger.info(f"{self.name} entering main loop")

        while self.running:
            if self.status == BotStatus.PAUSED:
                time_module.sleep(self.update_interval)
                continue

            try:
                # Check market hours
                if not self._is_market_hours():
                    logger.debug("Outside market hours, sleeping...")
                    time_module.sleep(60)
                    continue

                # Process each symbol
                for symbol in self.symbols:
                    self._process_symbol(symbol)

                # Manage existing positions
                self._manage_positions()

                # Update performance metrics
                self._update_metrics()

                # Sleep until next update
                time_module.sleep(self.update_interval)

            except Exception as e:
                logger.error(f"Error in main loop: {e}", exc_info=True)
                time_module.sleep(self.update_interval)

    def _process_symbol(self, symbol: str):
        """Process a single symbol"""
        try:
            # Generate trading signal
            signal = self.generate_signals(symbol)

            if not signal:
                return

            # Check if we should enter a position
            if signal['action'] == 'BUY' and symbol not in self.positions:
                if self.should_enter_position(symbol, signal):
                    self._enter_position(symbol, signal)

            # Check if we should exit existing position
            elif signal['action'] == 'SELL' and symbol in self.positions:
                position = self.positions[symbol]
                if self.should_exit_position(symbol, position):
                    self._exit_position(symbol, signal)

        except Exception as e:
            logger.error(f"Error processing {symbol}: {e}")

    def _enter_position(self, symbol: str, signal: Dict[str, Any]):
        """Enter a new position"""
        try:
            # Calculate position size
            current_price = signal.get('price', 0)
            if current_price <= 0:
                logger.warning(f"Invalid price for {symbol}: {current_price}")
                return

            # Calculate shares based on max position size
            shares = int(self.max_position_size / current_price)
            if shares < 1:
                logger.warning(f"Position size too small for {symbol}")
                return

            # Submit order
            logger.info(f"Entering {symbol}: {shares} shares @ ${current_price:.2f}")
            logger.info(f"Reasons: {', '.join(signal.get('reasons', []))}")

            order = self.broker.submit_market_order(
                symbol=symbol,
                quantity=shares,
                side="buy",
                time_in_force="gtc"
            )

            if order:
                # Track position
                self.positions[symbol] = {
                    'symbol': symbol,
                    'shares': shares,
                    'entry_price': current_price,
                    'entry_time': datetime.now(),
                    'stop_loss': current_price * (1 - self.stop_loss_pct),
                    'take_profit': current_price * (1 + self.take_profit_pct),
                    'order_id': order.get('order_id'),
                    'signal': signal
                }
                self.total_trades += 1
                logger.info(f"Position opened for {symbol}")
            else:
                logger.error(f"Failed to submit order for {symbol}")

        except Exception as e:
            logger.error(f"Error entering position for {symbol}: {e}")

    def _exit_position(self, symbol: str, signal: Dict[str, Any]):
        """Exit an existing position"""
        try:
            position = self.positions.get(symbol)
            if not position:
                return

            shares = position['shares']
            entry_price = position['entry_price']
            current_price = signal.get('price', 0)

            # Calculate P&L
            pnl = (current_price - entry_price) * shares
            pnl_pct = ((current_price - entry_price) / entry_price) * 100

            logger.info(f"Exiting {symbol}: {shares} shares @ ${current_price:.2f}")
            logger.info(f"P&L: ${pnl:.2f} ({pnl_pct:+.2f}%)")
            logger.info(f"Reasons: {', '.join(signal.get('reasons', []))}")

            # Submit sell order
            order = self.broker.submit_market_order(
                symbol=symbol,
                quantity=shares,
                side="sell",
                time_in_force="gtc"
            )

            if order:
                # Update stats
                if pnl > 0:
                    self.winning_trades += 1
                else:
                    self.losing_trades += 1
                self.total_pnl += pnl

                # Remove position
                del self.positions[symbol]
                logger.info(f"Position closed for {symbol}")
            else:
                logger.error(f"Failed to submit sell order for {symbol}")

        except Exception as e:
            logger.error(f"Error exiting position for {symbol}: {e}")

    def _manage_positions(self):
        """Manage existing positions (stop loss, take profit)"""
        for symbol, position in list(self.positions.items()):
            try:
                # Get current price
                current_data = self.data_fetcher.get_current_price(symbol)
                if not current_data:
                    continue

                current_price = current_data.get('price', 0)
                if current_price <= 0:
                    continue

                # Check stop loss
                if current_price <= position['stop_loss']:
                    logger.warning(f"Stop loss triggered for {symbol}")
                    signal = {
                        'action': 'SELL',
                        'price': current_price,
                        'reasons': ['Stop loss triggered']
                    }
                    self._exit_position(symbol, signal)

                # Check take profit
                elif current_price >= position['take_profit']:
                    logger.info(f"Take profit triggered for {symbol}")
                    signal = {
                        'action': 'SELL',
                        'price': current_price,
                        'reasons': ['Take profit triggered']
                    }
                    self._exit_position(symbol, signal)

            except Exception as e:
                logger.error(f"Error managing position for {symbol}: {e}")

    def _update_metrics(self):
        """Update performance metrics"""
        try:
            # Calculate current P&L for open positions
            open_pnl = 0.0
            for symbol, position in self.positions.items():
                current_data = self.data_fetcher.get_current_price(symbol)
                if current_data:
                    current_price = current_data.get('price', 0)
                    entry_price = position['entry_price']
                    shares = position['shares']
                    open_pnl += (current_price - entry_price) * shares

            # Log status periodically
            if self.total_trades > 0:
                win_rate = (self.winning_trades / self.total_trades) * 100
                logger.debug(f"{self.name} Status - Total P&L: ${self.total_pnl:.2f}, "
                           f"Open P&L: ${open_pnl:.2f}, Trades: {self.total_trades}, "
                           f"Win Rate: {win_rate:.1f}%")

        except Exception as e:
            logger.error(f"Error updating metrics: {e}")

    def _is_market_hours(self) -> bool:
        """Check if current time is within market hours"""
        now = datetime.now().time()
        market_open = time(9, 30)
        market_close = time(16, 0)

        # Simple check - can be enhanced with market calendar
        return market_open <= now <= market_close

    def _print_summary(self):
        """Print bot performance summary"""
        logger.info(f"\n{'='*60}")
        logger.info(f"{self.name} Performance Summary")
        logger.info(f"{'='*60}")
        logger.info(f"Total Trades: {self.total_trades}")
        logger.info(f"Winning Trades: {self.winning_trades}")
        logger.info(f"Losing Trades: {self.losing_trades}")

        if self.total_trades > 0:
            win_rate = (self.winning_trades / self.total_trades) * 100
            logger.info(f"Win Rate: {win_rate:.2f}%")

        logger.info(f"Total P&L: ${self.total_pnl:.2f}")
        logger.info(f"Open Positions: {len(self.positions)}")

        if self.start_time:
            runtime = datetime.now() - self.start_time
            logger.info(f"Runtime: {runtime}")

        logger.info(f"{'='*60}\n")

    def get_status(self) -> Dict[str, Any]:
        """Get current bot status"""
        return {
            'name': self.name,
            'status': self.status.value,
            'symbols': self.symbols,
            'total_trades': self.total_trades,
            'winning_trades': self.winning_trades,
            'losing_trades': self.losing_trades,
            'total_pnl': self.total_pnl,
            'open_positions': len(self.positions),
            'positions': list(self.positions.keys())
        }
