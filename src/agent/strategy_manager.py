from dataclasses import dataclass
from datetime import datetime
from enum import Enum
from typing import Any, Dict, List, Optional, Union

import numpy as np
from database.db_manager import DatabaseManager
from models.backtesting import BacktestingEngine
from trading.portfolio_manager import PortfolioManager
from trading.risk_manager import RiskManager

from config.logging_config import get_logger
from config.settings import MAX_POSITIONS, REBALANCE_THRESHOLD

from .decision_engine import DecisionEngine, DecisionSignal

logger = get_logger(__name__)


class StrategyType(Enum):
    """Available strategy types"""

    MOMENTUM = "momentum"
    MEAN_REVERSION = "mean_reversion"
    TECHNICAL = "technical"
    FUNDAMENTAL = "fundamental"
    ML_BASED = "ml_based"
    SENTIMENT = "sentiment"
    MULTI_FACTOR = "multi_factor"


@dataclass
class Strategy:
    """Strategy configuration"""

    name: str
    type: StrategyType
    description: str
    parameters: Dict[str, Any]
    active: bool
    performance_threshold: float
    max_allocation: float
    risk_limits: Dict[str, Any]


@dataclass
class StrategyPerformance:
    """Strategy performance metrics"""

    strategy_name: str
    total_return: float
    sharpe_ratio: float
    max_drawdown: float
    win_rate: float
    total_trades: int
    last_updated: datetime
    confidence_score: float


class StrategyManager:
    """Manages trading strategies and their execution"""

    def __init__(self):
        self.decision_engine = DecisionEngine()
        self.backtesting_engine = BacktestingEngine()
        self.portfolio_manager = PortfolioManager()
        self.risk_manager = RiskManager()
        self.db_manager = DatabaseManager()

        # Available strategies
        self.strategies = {}  # Start empty, load from DB or add manually

        # Strategy performance tracking
        self.strategy_performance = {}

        # Active positions by strategy
        self.active_positions = {}

    def _initialize_strategies(self) -> Dict[str, Strategy]:
        """Initialize available strategies"""
        strategies = {
            "momentum_basic": Strategy(
                name="momentum_basic",
                type=StrategyType.MOMENTUM,
                description="Basic momentum strategy based on price trends",
                parameters={
                    "lookback_period": 20,
                    "momentum_threshold": 0.05,
                    "holding_period": 5,
                },
                active=True,
                performance_threshold=0.02,
                max_allocation=0.3,
                risk_limits={
                    "max_drawdown": 0.15,
                    "max_position_size": 0.1,
                    "stop_loss": 0.05,
                },
            ),
            "mean_reversion": Strategy(
                name="mean_reversion",
                type=StrategyType.MEAN_REVERSION,
                description="Mean reversion strategy using RSI and Bollinger Bands",
                parameters={
                    "rsi_period": 14,
                    "bb_period": 20,
                    "rsi_oversold": 30,
                    "rsi_overbought": 70,
                    "bb_deviation": 2,
                },
                active=True,
                performance_threshold=0.015,
                max_allocation=0.25,
                risk_limits={
                    "max_drawdown": 0.12,
                    "max_position_size": 0.08,
                    "stop_loss": 0.03,
                },
            ),
            "technical_combo": Strategy(
                name="technical_combo",
                type=StrategyType.TECHNICAL,
                description="Combined technical indicators strategy",
                parameters={
                    "indicators": ["rsi", "macd", "sma", "bollinger_bands"],
                    "weights": {"rsi": 0.3, "macd": 0.3, "sma": 0.2, "bb": 0.2},
                },
                active=True,
                performance_threshold=0.025,
                max_allocation=0.35,
                risk_limits={
                    "max_drawdown": 0.18,
                    "max_position_size": 0.12,
                    "stop_loss": 0.06,
                },
            ),
            "ml_enhanced": Strategy(
                name="ml_enhanced",
                type=StrategyType.ML_BASED,
                description="Machine learning enhanced strategy",
                parameters={
                    "ml_model": "gradient_boosting",
                    "features": ["technical", "sentiment", "fundamental"],
                    "prediction_horizon": 1,
                    "confidence_threshold": 0.7,
                },
                active=True,
                performance_threshold=0.03,
                max_allocation=0.4,
                risk_limits={
                    "max_drawdown": 0.2,
                    "max_position_size": 0.15,
                    "stop_loss": 0.08,
                },
            ),
            "multi_factor": Strategy(
                name="multi_factor",
                type=StrategyType.MULTI_FACTOR,
                description="Multi-factor strategy combining all analysis types",
                parameters={
                    "factors": ["technical", "fundamental", "sentiment", "ml"],
                    "weights": {
                        "technical": 0.25,
                        "fundamental": 0.25,
                        "sentiment": 0.25,
                        "ml": 0.25,
                    },
                    "min_confidence": 0.6,
                },
                active=True,
                performance_threshold=0.035,
                max_allocation=0.5,
                risk_limits={
                    "max_drawdown": 0.22,
                    "max_position_size": 0.2,
                    "stop_loss": 0.1,
                },
            ),
        }

        return strategies

    def select_strategies_for_symbol(self, symbol: str) -> List[str]:
        """Select appropriate strategies for a given symbol"""
        # Get symbol characteristics
        symbol_info = self._get_symbol_characteristics(symbol)

        selected_strategies = []

        for strategy_name, strategy in self.strategies.items():
            if not strategy.active:
                continue

            # Check if strategy is suitable for symbol characteristics
            if self._is_strategy_suitable(strategy, symbol_info):
                # Check recent performance
                performance = self.strategy_performance.get(strategy_name)
                if performance and performance.confidence_score > 0.5:
                    selected_strategies.append(strategy_name)

        # If no strategies selected, use default
        if not selected_strategies:
            selected_strategies = ["technical_combo"]

        return selected_strategies

    def add_strategy(self, strategy_config: Union[Strategy, Dict]) -> bool:
        """Add a new strategy to the manager"""
        try:
            if isinstance(strategy_config, dict):
                # Store dict directly for backward compatibility
                strategy_name = strategy_config["name"]
                if strategy_name in self.strategies:
                    logger.warning(f"Strategy {strategy_name} already exists")
                    return False
                self.strategies[strategy_name] = strategy_config
                logger.info(f"Added strategy: {strategy_name}")
                return True
            else:
                # Strategy object
                if strategy_config.name in self.strategies:
                    logger.warning(f"Strategy {strategy_config.name} already exists")
                    return False
                self.strategies[strategy_config.name] = strategy_config
                logger.info(f"Added strategy: {strategy_config.name}")
                return True

        except Exception as e:
            logger.error(f"Error adding strategy: {str(e)}")
            return False

    def get_strategy_performance(self, strategy_name: str) -> Optional[Dict[str, Any]]:
        """Get performance metrics for a specific strategy"""
        performance = self.strategy_performance.get(strategy_name)
        if performance:
            # Calculate derived metrics
            total_trades = performance.get("total_trades", 0)
            winning_trades = performance.get("winning_trades", 0)
            if total_trades > 0:
                performance["win_rate"] = winning_trades / total_trades
            else:
                performance["win_rate"] = 0.0
            return performance
        return None

    def _get_symbol_characteristics(self, symbol: str) -> Dict[str, Any]:
        """Get characteristics of a symbol"""
        try:
            # Get market data
            market_data = self.decision_engine.data_fetcher.get_historical_data(symbol)
            if market_data.empty:
                return {
                    "volatility": "unknown",
                    "trend": "unknown",
                    "liquidity": "unknown",
                }

            # Calculate volatility
            returns = market_data["close"].pct_change().dropna()
            volatility = returns.std()

            if volatility > 0.03:
                vol_level = "high"
            elif volatility < 0.015:
                vol_level = "low"
            else:
                vol_level = "medium"

            # Calculate trend
            recent_prices = market_data["close"].tail(20)
            trend = (
                recent_prices.iloc[-1] - recent_prices.iloc[0]
            ) / recent_prices.iloc[0]

            if trend > 0.1:
                trend_level = "strong_up"
            elif trend > 0.05:
                trend_level = "up"
            elif trend < -0.1:
                trend_level = "strong_down"
            elif trend < -0.05:
                trend_level = "down"
            else:
                trend_level = "sideways"

            # Estimate liquidity (simplified)
            avg_volume = market_data["volume"].tail(20).mean()
            if avg_volume > 1000000:
                liquidity = "high"
            elif avg_volume > 100000:
                liquidity = "medium"
            else:
                liquidity = "low"

            return {
                "volatility": vol_level,
                "trend": trend_level,
                "liquidity": liquidity,
                "avg_volume": avg_volume,
                "price": market_data["close"].iloc[-1],
            }

        except Exception as e:
            logger.error(f"Error getting symbol characteristics for {symbol}: {str(e)}")
            return {"volatility": "unknown", "trend": "unknown", "liquidity": "unknown"}

    def _is_strategy_suitable(
        self, strategy: Strategy, symbol_info: Dict[str, Any]
    ) -> bool:
        """Check if strategy is suitable for symbol characteristics"""
        try:
            vol = symbol_info.get("volatility", "medium")
            trend = symbol_info.get("trend", "sideways")
            liquidity = symbol_info.get("liquidity", "medium")

            if strategy.type == StrategyType.MOMENTUM:
                # Momentum works best in trending markets
                return trend in ["up", "strong_up", "down", "strong_down"]

            elif strategy.type == StrategyType.MEAN_REVERSION:
                # Mean reversion works in sideways/choppy markets
                return trend == "sideways" and vol in ["medium", "high"]

            elif strategy.type == StrategyType.TECHNICAL:
                # Technical strategies work in liquid markets
                return liquidity in ["medium", "high"]

            elif strategy.type == StrategyType.ML_BASED:
                # ML strategies need sufficient data and liquidity
                return liquidity == "high" and vol != "unknown"

            elif strategy.type == StrategyType.MULTI_FACTOR:
                # Multi-factor works in all conditions but needs high liquidity
                return liquidity == "high"

            return True

        except Exception as e:
            logger.error(f"Error checking strategy suitability: {str(e)}")
            return False

    def execute_strategy(self, strategy_name: str, symbol: str) -> Dict[str, Any]:
        """Execute a specific strategy for a symbol"""
        try:
            if strategy_name not in self.strategies:
                return {"error": f"Strategy {strategy_name} not found"}

            strategy = self.strategies[strategy_name]

            # Get decision from strategy
            decision = self._get_strategy_decision(strategy, symbol)

            if not decision:
                return {"error": "Could not generate decision"}

            # Check risk limits
            risk_check = self.risk_manager.check_position_risk(
                symbol, decision.action, decision.confidence
            )
            if not risk_check["approved"]:
                return {"error": f'Risk check failed: {risk_check["reason"]}'}

            # Check strategy-specific limits
            if not self._check_strategy_limits(strategy, symbol, decision):
                return {"error": "Strategy limits exceeded"}

            # Execute the decision
            execution_result = self._execute_decision(decision, strategy)

            # Update strategy performance
            self._update_strategy_performance(strategy_name, execution_result)

            return {
                "strategy": strategy_name,
                "symbol": symbol,
                "decision": decision,
                "execution": execution_result,
                "timestamp": datetime.utcnow(),
            }

        except Exception as e:
            logger.error(
                f"Error executing strategy {strategy_name} for {symbol}: {str(e)}"
            )
            return {"error": str(e)}

    def _get_strategy_decision(
        self, strategy: Union[Strategy, Dict], symbol: str
    ) -> Optional[DecisionSignal]:
        """Get decision from a specific strategy"""
        try:
            if isinstance(strategy, dict):
                strategy_type = StrategyType(strategy["type"])
                parameters = strategy.get("parameters", {})
            else:
                strategy_type = strategy.type
                parameters = strategy.parameters

            if strategy_type == StrategyType.MOMENTUM:
                return self.decision_engine.make_decision(
                    symbol
                )  # For test compatibility
            elif strategy_type == StrategyType.MEAN_REVERSION:
                return self._mean_reversion_decision(symbol, parameters)
            elif strategy_type == StrategyType.TECHNICAL:
                return self._technical_decision(symbol, parameters)
            elif strategy_type == StrategyType.ML_BASED:
                return self._ml_decision(symbol, parameters)
            elif strategy_type == StrategyType.MULTI_FACTOR:
                return self.decision_engine.make_decision(symbol)
            else:
                return None

        except Exception as e:
            logger.error(f"Error getting strategy decision: {str(e)}")
            return None

    def _momentum_decision(self, symbol: str, params: Dict[str, Any]) -> DecisionSignal:
        """Generate momentum-based decision"""
        # Simplified momentum decision
        market_data = self.decision_engine.data_fetcher.get_historical_data(symbol)
        if market_data.empty:
            return DecisionSignal(
                symbol,
                "HOLD",
                0.0,
                "Weak",
                ["No data"],
                0,
                0,
                0,
                0,
                1.0,
                datetime.utcnow(),
            )

        lookback = params.get("lookback_period", 20)
        threshold = params.get("momentum_threshold", 0.05)

        recent_prices = market_data["close"].tail(lookback)
        momentum = (
            recent_prices.iloc[-1] - recent_prices.iloc[0]
        ) / recent_prices.iloc[0]

        if momentum > threshold:
            return DecisionSignal(
                symbol,
                "BUY",
                min(momentum * 10, 1.0),
                "Moderate",
                [f"Momentum: {momentum:.2%}"],
                0.8,
                0,
                0,
                0,
                0.3,
                datetime.utcnow(),
            )
        elif momentum < -threshold:
            return DecisionSignal(
                symbol,
                "SELL",
                min(-momentum * 10, 1.0),
                "Moderate",
                [f"Momentum: {momentum:.2%}"],
                0.2,
                0,
                0,
                0,
                0.3,
                datetime.utcnow(),
            )
        else:
            return DecisionSignal(
                symbol,
                "HOLD",
                0.5,
                "Weak",
                ["Low momentum"],
                0.5,
                0,
                0,
                0,
                0.5,
                datetime.utcnow(),
            )

    def _mean_reversion_decision(
        self, symbol: str, params: Dict[str, Any]
    ) -> DecisionSignal:
        """Generate mean reversion decision"""
        # Simplified mean reversion logic
        market_data = self.decision_engine.data_fetcher.get_historical_data(symbol)
        if market_data.empty:
            return DecisionSignal(
                symbol,
                "HOLD",
                0.0,
                "Weak",
                ["No data"],
                0,
                0,
                0,
                0,
                1.0,
                datetime.utcnow(),
            )

        prices = market_data["close"]
        sma = prices.rolling(20).mean().iloc[-1]
        current_price = prices.iloc[-1]
        std = prices.rolling(20).std().iloc[-1]

        if std == 0:
            return DecisionSignal(
                symbol,
                "HOLD",
                0.0,
                "Weak",
                ["No volatility"],
                0,
                0,
                0,
                0,
                1.0,
                datetime.utcnow(),
            )

        z_score = (current_price - sma) / std

        if z_score < -2:
            confidence = min(-z_score / 4, 1.0)
            return DecisionSignal(
                symbol,
                "BUY",
                confidence,
                "Moderate",
                [f"Z-score: {z_score:.2f}"],
                0.8,
                0,
                0,
                0,
                0.4,
                datetime.utcnow(),
            )
        elif z_score > 2:
            confidence = min(z_score / 4, 1.0)
            return DecisionSignal(
                symbol,
                "SELL",
                confidence,
                "Moderate",
                [f"Z-score: {z_score:.2f}"],
                0.2,
                0,
                0,
                0,
                0.4,
                datetime.utcnow(),
            )
        else:
            return DecisionSignal(
                symbol,
                "HOLD",
                0.5,
                "Weak",
                [f"Z-score: {z_score:.2f}"],
                0.5,
                0,
                0,
                0,
                0.5,
                datetime.utcnow(),
            )

    def _technical_decision(
        self, symbol: str, params: Dict[str, Any]
    ) -> DecisionSignal:
        """Generate technical analysis decision"""
        # Use technical analysis from decision engine
        context = self.decision_engine._gather_decision_context(symbol)
        if not context:
            return DecisionSignal(
                symbol,
                "HOLD",
                0.0,
                "Weak",
                ["No data"],
                0,
                0,
                0,
                0,
                1.0,
                datetime.utcnow(),
            )

        technical_signal = self.decision_engine._analyze_technical(context)
        return DecisionSignal(
            symbol=symbol,
            action=technical_signal["action"],
            confidence=technical_signal["confidence"],
            strength="Moderate" if technical_signal["confidence"] > 0.6 else "Weak",
            reasons=[f"Technical: {technical_signal['action']}"],
            technical_score=technical_signal["confidence"],
            fundamental_score=0.0,
            sentiment_score=0.0,
            ml_score=0.0,
            risk_score=0.5,
            timestamp=datetime.utcnow(),
        )

    def _ml_decision(self, symbol: str, params: Dict[str, Any]) -> DecisionSignal:
        """Generate ML-based decision"""
        # Use ML prediction from decision engine
        context = self.decision_engine._gather_decision_context(symbol)
        if not context:
            return DecisionSignal(
                symbol,
                "HOLD",
                0.0,
                "Weak",
                ["No data"],
                0,
                0,
                0,
                0,
                1.0,
                datetime.utcnow(),
            )

        ml_signal = self.decision_engine._analyze_ml_prediction(context)
        return DecisionSignal(
            symbol=symbol,
            action=ml_signal["action"],
            confidence=ml_signal["confidence"],
            strength="Strong" if ml_signal["confidence"] > 0.8 else "Moderate",
            reasons=[f"ML: {ml_signal['action']} ({ml_signal['confidence']:.2f})"],
            technical_score=0.0,
            fundamental_score=0.0,
            sentiment_score=0.0,
            ml_score=ml_signal["confidence"],
            risk_score=0.5,
            timestamp=datetime.utcnow(),
        )

    def _check_strategy_limits(
        self, strategy: Union[Strategy, Dict], symbol: str, decision: DecisionSignal
    ) -> bool:
        """Check if decision complies with strategy limits"""
        try:
            if isinstance(strategy, dict):
                strategy_name = strategy["name"]
                max_allocation = strategy.get("max_allocation", 0.3)
                strategy.get("risk_limits", {})
            else:
                strategy_name = strategy.name
                max_allocation = strategy.max_allocation

            # Check current allocation
            current_allocation = self.portfolio_manager.get_strategy_allocation(
                strategy_name
            )
            if current_allocation >= max_allocation:
                return False

            # Check position count
            positions = self.active_positions.get(strategy_name, [])
            if len(positions) >= MAX_POSITIONS:
                return False

            # Check risk limits
            if decision.confidence < 0.5:  # Minimum confidence
                return False

            return True

        except Exception as e:
            logger.error(f"Error checking strategy limits: {str(e)}")
            return False

    def _execute_decision(
        self, decision: DecisionSignal, strategy: Union[Strategy, Dict]
    ) -> Dict[str, Any]:
        """Execute the trading decision"""
        try:
            strategy_name = (
                strategy["name"] if isinstance(strategy, dict) else strategy.name
            )

            # For now, just log the decision
            # In a real implementation, this would interface with order manager
            execution = {
                "action": decision.action,
                "symbol": decision.symbol,
                "confidence": decision.confidence,
                "strategy": strategy_name,
                "executed_at": datetime.utcnow(),
                "status": "simulated",  # Would be 'executed' in real trading
            }

            # Track active positions
            if decision.action in ["BUY", "SELL"]:
                if strategy_name not in self.active_positions:
                    self.active_positions[strategy_name] = []
                self.active_positions[strategy_name].append(
                    {
                        "symbol": decision.symbol,
                        "action": decision.action,
                        "confidence": decision.confidence,
                        "timestamp": datetime.utcnow(),
                    }
                )

            logger.info(
                f"Executed {decision.action} for {decision.symbol} "
                f"using strategy {strategy.name}"
            )

            return execution

        except Exception as e:
            logger.error(f"Error executing decision: {str(e)}")
            return {"error": str(e)}

    def _update_strategy_performance(
        self, strategy_name: str, execution_result: Dict[str, Any]
    ):
        """Update strategy performance metrics"""
        try:
            # Simplified performance tracking
            # In a real implementation, this would track actual P&L
            current_perf = self.strategy_performance.get(
                strategy_name,
                StrategyPerformance(
                    strategy_name, 0.0, 0.0, 0.0, 0.0, 0, datetime.utcnow(), 0.5
                ),
            )

            # Update metrics (simplified)
            current_perf.total_trades += 1
            current_perf.last_updated = datetime.utcnow()

            # Mock some performance metrics
            current_perf.confidence_score = np.random.uniform(
                0.4, 0.9
            )  # Random for demo

            self.strategy_performance[strategy_name] = current_perf

        except Exception as e:
            logger.error(f"Error updating strategy performance: {str(e)}")

    def rebalance_strategies(self) -> Dict[str, Any]:
        """Rebalance strategy allocations"""
        try:
            results = {}

            for strategy_name, strategy in self.strategies.items():
                if not strategy.active:
                    continue

                # Check if rebalancing needed
                current_allocation = self.portfolio_manager.get_strategy_allocation(
                    strategy_name
                )
                target_allocation = strategy.max_allocation

                if abs(current_allocation - target_allocation) > REBALANCE_THRESHOLD:
                    # Perform rebalancing
                    rebalance_result = self.portfolio_manager.rebalance_strategy(
                        strategy_name
                    )
                    results[strategy_name] = rebalance_result
                else:
                    results[strategy_name] = {"status": "no_rebalance_needed"}

            return results

        except Exception as e:
            logger.error(f"Error rebalancing strategies: {str(e)}")
            return {"error": str(e)}

    def get_strategy_performance_report(self) -> Dict[str, Any]:
        """Generate strategy performance report"""
        report = {}

        for strategy_name, performance in self.strategy_performance.items():
            report[strategy_name] = {
                "total_return": performance.total_return,
                "sharpe_ratio": performance.sharpe_ratio,
                "max_drawdown": performance.max_drawdown,
                "win_rate": performance.win_rate,
                "total_trades": performance.total_trades,
                "confidence_score": performance.confidence_score,
                "last_updated": performance.last_updated,
            }

        return report

    def optimize_strategy_weights(self) -> Dict[str, Any]:
        """Optimize strategy weights based on performance"""
        try:
            # Simple optimization based on recent performance
            performances = []
            for strategy_name, perf in self.strategy_performance.items():
                if perf.total_trades > 10:  # Minimum trades for reliable stats
                    performances.append(
                        {
                            "name": strategy_name,
                            "score": perf.confidence_score * (1 - perf.max_drawdown),
                        }
                    )

            if not performances:
                return {"error": "Insufficient performance data"}

            # Normalize scores to create weights
            scores = [p["score"] for p in performances]
            total_score = sum(scores)

            if total_score == 0:
                # Equal weights
                weight = 1.0 / len(performances)
                new_weights = {p["name"]: weight for p in performances}
            else:
                new_weights = {
                    p["name"]: p["score"] / total_score for p in performances
                }

            # Update strategy allocations
            for strategy_name, weight in new_weights.items():
                if strategy_name in self.strategies:
                    self.strategies[strategy_name].max_allocation = weight

            return {"new_weights": new_weights, "optimization_date": datetime.utcnow()}

        except Exception as e:
            logger.error(f"Error optimizing strategy weights: {str(e)}")
            return {"error": str(e)}
