import signal
import threading
import time
from dataclasses import dataclass
from datetime import datetime
from enum import Enum
from typing import Any, Dict, List, Optional, Set, Union

from database.db_manager import DatabaseManager
from models.backtesting import BacktestingEngine
from models.prediction_engine import PredictionEngine
from trading.broker_interface import BrokerInterface
from trading.order_manager import OrderManager
from trading.portfolio_manager import PortfolioManager
from trading.risk_manager import RiskManager

from config.logging_config import get_logger
from config.settings import TRADING_HOURS_END, TRADING_HOURS_START, UPDATE_INTERVAL
from data.data_fetcher import DataFetcher

from .decision_engine import DecisionEngine, DecisionSignal
from .strategy_manager import StrategyManager

logger = get_logger(__name__)


class AgentState(Enum):
    """Agent operational states"""

    INITIALIZING = "initializing"
    RUNNING = "running"
    PAUSED = "paused"
    STOPPED = "stopped"
    ERROR = "error"


class TradingMode(Enum):
    """Trading execution modes"""

    LIVE = "live"
    PAPER = "paper"
    SIMULATION = "simulation"


@dataclass
class AgentStatus:
    """Agent status information"""

    state: AgentState
    mode: TradingMode
    uptime: float
    last_update: datetime
    active_positions: int
    total_portfolio_value: float
    daily_pnl: float
    win_rate: float
    total_trades: int


class StockAgent:
    """Main stock trading agent orchestrating all components"""

    def __init__(self, mode: Union[TradingMode, str] = TradingMode.PAPER, enable_ml_sentiment: bool = False):
        # Convert string mode to enum if needed
        if isinstance(mode, str):
            try:
                mode = TradingMode(mode.lower())
            except ValueError:
                mode = TradingMode.PAPER  # Default fallback
        elif not isinstance(mode, TradingMode):
            mode = TradingMode.PAPER

        self.mode = mode
        self.state = AgentState.INITIALIZING
        self.enable_ml_sentiment = enable_ml_sentiment

        # Initialize core components with dependencies
        self.broker_interface = BrokerInterface()
        self.data_fetcher = DataFetcher()
        self.db_manager = DatabaseManager()

        self.order_manager = OrderManager(broker=self.broker_interface)
        self.portfolio_manager = PortfolioManager(
            broker=self.broker_interface, order_manager=self.order_manager
        )
        self.risk_manager = RiskManager(
            broker=self.broker_interface, portfolio_manager=self.portfolio_manager
        )

        # Initialize decision engine with ML sentiment option (off by default for faster startup)
        self.decision_engine = DecisionEngine(enable_ml_sentiment=enable_ml_sentiment)
        self.strategy_manager = StrategyManager()
        self.prediction_engine = PredictionEngine()
        self.backtesting_engine = BacktestingEngine()

        # Agent state
        self.start_time = datetime.utcnow()
        self.last_update = datetime.utcnow()
        self.active_symbols: Set[str] = set()
        self.watchlist: List[str] = []

        # Control flags
        self.running = False
        self.is_running = False  # Alias for backward compatibility
        self.update_thread: Optional[threading.Thread] = None

        # Performance tracking
        self.daily_pnl = 0.0
        self.total_trades = 0
        self.winning_trades = 0

        logger.info(f"StockAgent initialized in {mode.value} mode (ML sentiment: {enable_ml_sentiment})")

    def start(self) -> None:
        """Start the trading agent"""
        try:
            if self.state == AgentState.RUNNING:
                logger.warning("Agent is already running")
                return

            logger.info("Starting StockAgent...")
            self.state = AgentState.RUNNING
            self.running = True
            self.is_running = True

            # Initialize components
            self._initialize_components()

            # Start background update thread
            self.update_thread = threading.Thread(
                target=self._run_update_loop, daemon=True
            )
            self.update_thread.start()

            # Set up signal handlers for graceful shutdown
            signal.signal(signal.SIGINT, self._signal_handler)
            signal.signal(signal.SIGTERM, self._signal_handler)

            # Perform initial trading cycle for testing
            self._perform_trading_cycle()

            logger.info("StockAgent started successfully")

        except Exception as e:
            logger.error(f"Error starting agent: {str(e)}")
            self.state = AgentState.ERROR

    def stop(self) -> None:
        """Stop the trading agent"""
        logger.info("Stopping StockAgent...")
        self.running = False
        self.is_running = False
        self.state = AgentState.STOPPED

        if self.update_thread and self.update_thread.is_alive():
            self.update_thread.join(timeout=5)

        # Close all positions if in live mode
        if self.mode == TradingMode.LIVE:
            self._close_all_positions()

        logger.info("StockAgent stopped")

    def pause(self) -> None:
        """Pause trading operations"""
        self.state = AgentState.PAUSED
        logger.info("StockAgent paused")

    def resume(self) -> None:
        """Resume trading operations"""
        if self.state == AgentState.PAUSED:
            self.state = AgentState.RUNNING
            logger.info("StockAgent resumed")

    def _initialize_components(self) -> None:
        """Initialize all agent components"""
        try:
            # Initialize database
            self.db_manager.initialize_database()

            # Load watchlist
            self.watchlist = self._load_watchlist()

            # Initialize portfolio
            self.portfolio_manager.initialize_portfolio()

            # Update models
            if self.watchlist:
                self.prediction_engine.update_models(self.watchlist)

            logger.info("All components initialized")

        except Exception as e:
            logger.error(f"Error initializing components: {str(e)}")
            raise

    def _load_watchlist(self) -> List[str]:
        """Load trading watchlist"""
        # Default watchlist - in production, this would be configurable
        default_watchlist = [
            "AAPL",
            "MSFT",
            "GOOGL",
            "AMZN",
            "TSLA",
            "NVDA",
            "META",
            "NFLX",
            "BABA",
            "ORCL",
        ]

        try:
            # Try to load from database
            saved_watchlist = self.db_manager.get_watchlist()
            if saved_watchlist:
                return saved_watchlist
            else:
                # Save default watchlist
                self.db_manager.save_watchlist(default_watchlist)
                return default_watchlist

        except Exception as e:
            logger.error(f"Error loading watchlist: {str(e)}")
            return default_watchlist

    def _run_update_loop(self) -> None:
        """Main update loop running in background thread"""
        while self.running and self.state == AgentState.RUNNING:
            try:
                start_time = time.time()

                # Check if within trading hours
                if self._is_trading_hours():
                    self._perform_trading_cycle()
                else:
                    logger.debug("Outside trading hours, skipping cycle")

                # Update portfolio value
                self._update_portfolio_status()

                # Risk checks
                self._perform_risk_checks()

                # Sleep until next update
                elapsed = time.time() - start_time
                sleep_time = max(0, UPDATE_INTERVAL - elapsed)
                time.sleep(sleep_time)

                self.last_update = datetime.utcnow()

            except Exception as e:
                logger.error(f"Error in update loop: {str(e)}")
                time.sleep(UPDATE_INTERVAL)  # Wait before retrying

    def _is_trading_hours(self) -> bool:
        """Check if current time is within trading hours"""
        now = datetime.now().time()
        start_time = datetime.strptime(TRADING_HOURS_START, "%H:%M").time()
        end_time = datetime.strptime(TRADING_HOURS_END, "%H:%M").time()

        # Check if weekday (Monday=0, Sunday=6)
        today = datetime.now().weekday()
        if today >= 5:  # Saturday or Sunday
            return False

        return start_time <= now <= end_time

    def _perform_trading_cycle(self) -> None:
        """Perform one complete trading cycle"""
        try:
            # Update market data
            self.data_fetcher.update_all_data()

            # Analyze opportunities
            opportunities = self._scan_for_opportunities()

            # Execute trades
            for opportunity in opportunities:
                self._execute_opportunity(opportunity)

            # Rebalance portfolio if needed
            self._check_portfolio_rebalance()

        except Exception as e:
            logger.error(f"Error in trading cycle: {str(e)}")

    def _scan_for_opportunities(self) -> List[Dict[str, Any]]:
        """Scan for trading opportunities"""
        opportunities = []

        for symbol in self.watchlist:
            try:
                # Get decision
                decision = self.decision_engine.make_decision(symbol)

                if decision.action in ["BUY", "SELL"] and decision.confidence > 0.6:
                    # Check if we already have a position
                    current_position = self.portfolio_manager.get_position(symbol)

                    if decision.action == "BUY" and current_position == 0:
                        opportunities.append(
                            {
                                "symbol": symbol,
                                "action": "BUY",
                                "decision": decision,
                                "priority": decision.confidence,
                            }
                        )
                    elif decision.action == "SELL" and current_position > 0:
                        opportunities.append(
                            {
                                "symbol": symbol,
                                "action": "SELL",
                                "decision": decision,
                                "priority": decision.confidence,
                            }
                        )

            except Exception as e:
                logger.error(f"Error scanning {symbol}: {str(e)}")

        # Sort by priority
        opportunities.sort(key=lambda x: x["priority"], reverse=True)

        # Limit to top opportunities
        return opportunities[:5]

    def _execute_opportunity(self, opportunity: Dict[str, Any]) -> None:
        """Execute a trading opportunity"""
        try:
            symbol = opportunity["symbol"]
            action = opportunity["action"]
            decision = opportunity["decision"]

            # Select strategy
            strategies = self.strategy_manager.select_strategies_for_symbol(symbol)
            if not strategies:
                return

            strategy_name = strategies[0]  # Use top strategy

            # Execute strategy
            result = self.strategy_manager.execute_strategy(strategy_name, symbol)

            if "error" not in result:
                # Execute order
                order_result = self.order_manager.place_order(
                    symbol=symbol,
                    action=action,
                    quantity=self._calculate_position_size(symbol, decision),
                    order_type="market",
                    decision=decision,
                )

                if order_result["status"] == "filled":
                    self.total_trades += 1
                    logger.info(f"Executed {action} order for {symbol}")

                    # Update performance tracking
                    self._update_performance_tracking(order_result)

        except Exception as e:
            logger.error(f"Error executing opportunity for {symbol}: {str(e)}")

    def _calculate_position_size(self, symbol: str, decision: DecisionSignal) -> int:
        """Calculate position size based on risk management"""
        try:
            # Get current price
            current_price = self.data_fetcher.get_current_price(symbol)
            if not current_price:
                return 0

            # Risk-based position sizing
            risk_amount = (
                self.portfolio_manager.get_portfolio_value() * 0.02
            )  # 2% risk per trade
            stop_loss_pct = 0.05  # 5% stop loss

            # Adjust for decision confidence
            risk_multiplier = decision.confidence

            position_value = risk_amount / stop_loss_pct * risk_multiplier
            shares = int(position_value / current_price)

            # Apply maximum position limits
            max_shares = int(
                self.portfolio_manager.get_portfolio_value() * 0.1 / current_price
            )
            shares = min(shares, max_shares)

            return max(shares, 0)

        except Exception as e:
            logger.error(f"Error calculating position size for {symbol}: {str(e)}")
            return 0

    def _check_portfolio_rebalance(self) -> None:
        """Check if portfolio needs rebalancing"""
        try:
            # Check portfolio balance
            if self.portfolio_manager.needs_rebalance():
                rebalance_result = self.portfolio_manager.rebalance_portfolio()
                logger.info(f"Portfolio rebalanced: {rebalance_result}")

            # Check strategy allocations
            strategy_rebalance = self.strategy_manager.rebalance_strategies()
            if "error" not in strategy_rebalance:
                logger.info("Strategy allocations rebalanced")

        except Exception as e:
            logger.error(f"Error checking portfolio rebalance: {str(e)}")

    def _update_portfolio_status(self) -> None:
        """Update portfolio status and performance"""
        try:
            # Update portfolio value
            self.portfolio_manager.update_portfolio_value()

            # Calculate daily P&L
            portfolio_value = self.portfolio_manager.get_portfolio_value()
            # Simplified daily P&L calculation
            self.daily_pnl = portfolio_value * 0.001  # Mock calculation

        except Exception as e:
            logger.error(f"Error updating portfolio status: {str(e)}")

    def _perform_risk_checks(self) -> None:
        """Perform periodic risk checks"""
        try:
            # Check portfolio risk
            risk_status = self.risk_manager.check_portfolio_risk()
            if not risk_status["safe"]:
                logger.warning(f"Risk alert: {risk_status['issues']}")
                # Could pause trading or reduce positions

            # Check drawdown
            drawdown = self.risk_manager.calculate_drawdown()
            if drawdown > 0.1:  # 10% drawdown
                logger.warning(f"High drawdown detected: {drawdown:.2%}")
                # Could trigger risk reduction measures

        except Exception as e:
            logger.error(f"Error performing risk checks: {str(e)}")

    def _update_performance_tracking(self, order_result: Dict[str, Any]) -> None:
        """Update performance tracking metrics"""
        try:
            # Simplified performance tracking
            if order_result.get("pnl", 0) > 0:
                self.winning_trades += 1

        except Exception as e:
            logger.error(f"Error updating performance tracking: {str(e)}")

    def _close_all_positions(self) -> None:
        """Close all open positions (for shutdown)"""
        try:
            positions = self.portfolio_manager.get_all_positions()
            for symbol, position in positions.items():
                if position["quantity"] > 0:
                    self.order_manager.place_order(
                        symbol=symbol,
                        action="SELL",
                        quantity=position["quantity"],
                        order_type="market",
                    )
                    logger.info(f"Closed position in {symbol}")

        except Exception as e:
            logger.error(f"Error closing positions: {str(e)}")

    def _signal_handler(self, signum, frame) -> None:
        """Handle shutdown signals"""
        logger.info(f"Received signal {signum}, shutting down...")
        self.stop()

    def get_status(self) -> Dict[str, Any]:
        """Get current agent status"""
        uptime = (datetime.utcnow() - self.start_time).total_seconds()

        status = AgentStatus(
            state=self.state,
            mode=self.mode,
            uptime=uptime,
            last_update=self.last_update,
            active_positions=len(self.broker_interface.get_positions()),
            total_portfolio_value=self.portfolio_manager.get_portfolio_value(),
            daily_pnl=self.daily_pnl,
            win_rate=self.winning_trades / max(self.total_trades, 1),
            total_trades=self.total_trades,
        )

        # Return as dict for backward compatibility
        return {
            "is_running": self.is_running,
            "state": status.state.value,
            "mode": status.mode.value,
            "uptime": status.uptime,
            "last_update": status.last_update,
            "active_positions": status.active_positions,
            "portfolio_value": status.total_portfolio_value,
            "daily_pnl": status.daily_pnl,
            "win_rate": status.win_rate,
            "total_trades": status.total_trades,
        }

    def add_to_watchlist(self, symbol: str) -> bool:
        """Add symbol to watchlist"""
        try:
            if symbol not in self.watchlist:
                self.watchlist.append(symbol)
                self.db_manager.save_watchlist(self.watchlist)
                logger.info(f"Added {symbol} to watchlist")
                return True
            return False

        except Exception as e:
            logger.error(f"Error adding {symbol} to watchlist: {str(e)}")
            return False

    def remove_from_watchlist(self, symbol: str) -> bool:
        """Remove symbol from watchlist"""
        try:
            if symbol in self.watchlist:
                self.watchlist.remove(symbol)
                self.db_manager.save_watchlist(self.watchlist)
                logger.info(f"Removed {symbol} from watchlist")
                return True
            return False

        except Exception as e:
            logger.error(f"Error removing {symbol} from watchlist: {str(e)}")
            return False

    def get_portfolio_summary(self) -> Dict[str, Any]:
        """Get portfolio summary"""
        try:
            return self.portfolio_manager.get_portfolio_summary()
        except Exception as e:
            logger.error(f"Error getting portfolio summary: {str(e)}")
            return {"error": str(e)}

    def run_backtest(
        self,
        symbol: str,
        start_date: datetime,
        end_date: datetime,
        strategy: str = "multi_factor",
    ) -> Dict[str, Any]:
        """Run backtest for analysis"""
        try:
            result = self.backtesting_engine.run_backtest(
                symbol, strategy, start_date, end_date
            )
            return {
                "symbol": symbol,
                "strategy": strategy,
                "total_return": result.total_return,
                "sharpe_ratio": result.sharpe_ratio,
                "max_drawdown": result.max_drawdown,
                "win_rate": result.win_rate,
                "total_trades": result.total_trades,
            }
        except Exception as e:
            logger.error(f"Error running backtest: {str(e)}")
            return {"error": str(e)}

    def get_decision_explanation(self, symbol: str) -> str:
        """Get detailed explanation for a symbol's decision"""
        try:
            decision = self.decision_engine.make_decision(symbol)
            return self.decision_engine.get_decision_explanation(decision)
        except Exception as e:
            logger.error(f"Error getting decision explanation: {str(e)}")
            return f"Error: {str(e)}"
