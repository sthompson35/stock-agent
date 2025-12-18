from dataclasses import dataclass
from datetime import datetime, timedelta
from typing import Any, Dict, List, Optional

import numpy as np
import pandas as pd
from database.db_manager import DatabaseManager

from config.logging_config import get_logger
from config.settings import COMMISSION_PER_TRADE, SLIPPAGE
from data.data_fetcher import DataFetcher

from .prediction_engine import PredictionEngine

logger = get_logger(__name__)


@dataclass
class BacktestResult:
    """Data class for backtest results"""

    symbol: str
    strategy_name: str
    start_date: datetime
    end_date: datetime
    initial_capital: float
    final_value: float
    total_return: float
    annualized_return: float
    volatility: float
    sharpe_ratio: float
    max_drawdown: float
    win_rate: float
    total_trades: int
    profitable_trades: int
    avg_trade_return: float
    max_trade_return: float
    min_trade_return: float
    benchmark_return: float
    alpha: float
    beta: float
    trades: List[Dict[str, Any]]
    daily_returns: List[float]
    portfolio_values: List[float]


class BacktestingEngine:
    """Comprehensive backtesting engine for trading strategies"""

    def __init__(self):
        self.data_fetcher = DataFetcher()
        self.db_manager = DatabaseManager()
        self.prediction_engine = PredictionEngine()

    def run_backtest(
        self,
        symbol: str,
        strategy_name: str,
        start_date: datetime,
        end_date: datetime,
        initial_capital: float = 10000.0,
        position_size: float = 0.1,
    ) -> BacktestResult:
        """Run comprehensive backtest for a strategy"""

        # Get historical data
        historical_data = self.data_fetcher.get_historical_data(
            symbol, start_date, end_date
        )

        if historical_data.empty:
            raise ValueError(f"No historical data available for {symbol}")

        # Initialize portfolio
        portfolio = Portfolio(initial_capital)
        trades = []

        # Run strategy
        for i in range(50, len(historical_data) - 1):  # Start after enough data
            current_date = historical_data.index[i]
            current_price = historical_data.iloc[i]["close"]

            # Generate signal based on strategy
            signal = self._generate_strategy_signal(
                strategy_name, historical_data.iloc[: i + 1]
            )

            if signal["action"] in ["BUY", "SELL"]:
                # Execute trade
                trade = self._execute_trade(
                    portfolio, signal, current_price, current_date, position_size
                )
                if trade:
                    trades.append(trade)

            # Update portfolio value
            portfolio.update_value(current_price)

        # Calculate final metrics
        final_value = portfolio.get_total_value(historical_data.iloc[-1]["close"])
        daily_returns = portfolio.get_daily_returns()
        benchmark_returns = self._calculate_benchmark_returns(historical_data)

        # Performance metrics
        total_return = (final_value - initial_capital) / initial_capital
        annualized_return = self._calculate_annualized_return(
            total_return, start_date, end_date
        )
        volatility = np.std(daily_returns) * np.sqrt(252) if daily_returns else 0
        sharpe_ratio = self._calculate_sharpe_ratio(daily_returns, annualized_return)
        max_drawdown = self._calculate_max_drawdown(portfolio.portfolio_values)

        # Trade metrics
        profitable_trades = len([t for t in trades if t["pnl"] > 0])
        win_rate = profitable_trades / len(trades) if trades else 0
        trade_returns = [t["pnl"] for t in trades]
        avg_trade_return = np.mean(trade_returns) if trade_returns else 0
        max_trade_return = max(trade_returns) if trade_returns else 0
        min_trade_return = min(trade_returns) if trade_returns else 0

        # Benchmark comparison
        benchmark_return = self._calculate_total_return(benchmark_returns)
        alpha = total_return - benchmark_return
        beta = self._calculate_beta(daily_returns, benchmark_returns)

        result = BacktestResult(
            symbol=symbol,
            strategy_name=strategy_name,
            start_date=start_date,
            end_date=end_date,
            initial_capital=initial_capital,
            final_value=final_value,
            total_return=total_return,
            annualized_return=annualized_return,
            volatility=volatility,
            sharpe_ratio=sharpe_ratio,
            max_drawdown=max_drawdown,
            win_rate=win_rate,
            total_trades=len(trades),
            profitable_trades=profitable_trades,
            avg_trade_return=avg_trade_return,
            max_trade_return=max_trade_return,
            min_trade_return=min_trade_return,
            benchmark_return=benchmark_return,
            alpha=alpha,
            beta=beta,
            trades=trades,
            daily_returns=daily_returns,
            portfolio_values=portfolio.portfolio_values,
        )

        # Save to database
        self._save_backtest_result(result)

        logger.info(
            f"Backtest completed for {symbol} ({strategy_name}): {total_return:.2%} return"
        )
        return result

    def _generate_strategy_signal(
        self, strategy_name: str, data: pd.DataFrame
    ) -> Dict[str, Any]:
        """Generate trading signal based on strategy"""
        if strategy_name == "momentum":
            return self._momentum_strategy(data)
        elif strategy_name == "mean_reversion":
            return self._mean_reversion_strategy(data)
        elif strategy_name == "ml_prediction":
            return self._ml_prediction_strategy(data)
        elif strategy_name == "technical":
            return self._technical_strategy(data)
        else:
            return {"action": "HOLD", "confidence": 0.0}

    def _momentum_strategy(self, data: pd.DataFrame) -> Dict[str, Any]:
        """Simple momentum strategy"""
        if len(data) < 20:
            return {"action": "HOLD", "confidence": 0.0}

        recent_prices = data["close"].tail(20)
        momentum = (
            recent_prices.iloc[-1] - recent_prices.iloc[0]
        ) / recent_prices.iloc[0]

        if momentum > 0.05:
            return {"action": "BUY", "confidence": min(abs(momentum) * 10, 1.0)}
        elif momentum < -0.05:
            return {"action": "SELL", "confidence": min(abs(momentum) * 10, 1.0)}
        else:
            return {"action": "HOLD", "confidence": 0.0}

    def _mean_reversion_strategy(self, data: pd.DataFrame) -> Dict[str, Any]:
        """Mean reversion strategy"""
        if len(data) < 50:
            return {"action": "HOLD", "confidence": 0.0}

        prices = data["close"]
        sma_20 = prices.rolling(20).mean().iloc[-1]
        current_price = prices.iloc[-1]
        std_20 = prices.rolling(20).std().iloc[-1]

        z_score = (current_price - sma_20) / std_20 if std_20 > 0 else 0

        if z_score < -2:
            return {"action": "BUY", "confidence": min(abs(z_score) / 4, 1.0)}
        elif z_score > 2:
            return {"action": "SELL", "confidence": min(abs(z_score) / 4, 1.0)}
        else:
            return {"action": "HOLD", "confidence": 0.0}

    def _ml_prediction_strategy(self, data: pd.DataFrame) -> Dict[str, Any]:
        """ML-based prediction strategy"""
        try:
            # Use prediction engine for signal
            symbol = getattr(data, "name", "UNKNOWN")  # Try to get symbol from data
            if symbol == "UNKNOWN":
                return {"action": "HOLD", "confidence": 0.0}

            signal = self.prediction_engine.generate_trading_signal(symbol)
            if "error" in signal:
                return {"action": "HOLD", "confidence": 0.0}

            return {"action": signal["signal"], "confidence": signal["confidence"]}
        except Exception as e:
            logger.error(f"Error in ML strategy: {str(e)}")
            return {"action": "HOLD", "confidence": 0.0}

    def _technical_strategy(self, data: pd.DataFrame) -> Dict[str, Any]:
        """Technical analysis based strategy"""
        if len(data) < 50:
            return {"action": "HOLD", "confidence": 0.0}

        # Simple RSI + MACD strategy
        prices = data["close"]

        # RSI calculation
        delta = prices.diff()
        gain = (delta.where(delta > 0, 0)).rolling(14).mean()
        loss = (-delta.where(delta < 0, 0)).rolling(14).mean()
        rs = gain / loss
        rsi = 100 - (100 / (1 + rs)).iloc[-1]

        # MACD calculation
        ema_12 = prices.ewm(span=12).mean()
        ema_26 = prices.ewm(span=26).mean()
        macd = ema_12 - ema_26
        signal_line = macd.ewm(span=9).mean()
        macd_hist = macd - signal_line

        macd_signal = (
            "BUY"
            if macd.iloc[-1] > signal_line.iloc[-1]
            and macd_hist.iloc[-1] > macd_hist.iloc[-2]
            else (
                "SELL"
                if macd.iloc[-1] < signal_line.iloc[-1]
                and macd_hist.iloc[-1] < macd_hist.iloc[-2]
                else "HOLD"
            )
        )

        rsi_signal = "BUY" if rsi < 30 else "SELL" if rsi > 70 else "HOLD"

        # Combine signals
        if macd_signal == rsi_signal == "BUY":
            return {"action": "BUY", "confidence": 0.8}
        elif macd_signal == rsi_signal == "SELL":
            return {"action": "SELL", "confidence": 0.8}
        else:
            return {"action": "HOLD", "confidence": 0.0}

    def _execute_trade(
        self,
        portfolio: "Portfolio",
        signal: Dict[str, Any],
        price: float,
        date: datetime,
        position_size: float,
    ) -> Optional[Dict[str, Any]]:
        """Execute a trade"""
        try:
            if signal["action"] == "BUY" and portfolio.cash > 0:
                # Calculate position size
                investment = portfolio.cash * position_size
                shares = int(investment / price)

                if shares > 0:
                    cost = shares * price * (1 + COMMISSION_PER_TRADE + SLIPPAGE)
                    if cost <= portfolio.cash:
                        portfolio.buy(shares, price, cost, date)
                        return {
                            "type": "BUY",
                            "price": price,
                            "shares": shares,
                            "cost": cost,
                            "date": date,
                            "pnl": 0,  # Will be calculated on sell
                        }

            elif signal["action"] == "SELL" and portfolio.shares > 0:
                revenue = (
                    portfolio.shares * price * (1 - COMMISSION_PER_TRADE - SLIPPAGE)
                )
                pnl = revenue - portfolio.average_cost * portfolio.shares

                portfolio.sell(price, revenue, date)
                return {
                    "type": "SELL",
                    "price": price,
                    "shares": portfolio.shares,
                    "revenue": revenue,
                    "date": date,
                    "pnl": pnl,
                }

        except Exception as e:
            logger.error(f"Error executing trade: {str(e)}")

        return None

    def _calculate_annualized_return(
        self, total_return: float, start_date: datetime, end_date: datetime
    ) -> float:
        """Calculate annualized return"""
        days = (end_date - start_date).days
        if days <= 0:
            return 0
        years = days / 365.25
        return (1 + total_return) ** (1 / years) - 1

    def _calculate_sharpe_ratio(
        self, daily_returns: List[float], annualized_return: float
    ) -> float:
        """Calculate Sharpe ratio"""
        if not daily_returns:
            return 0

        risk_free_rate = 0.02  # Assume 2% risk-free rate
        excess_returns = [r - risk_free_rate / 252 for r in daily_returns]
        if np.std(excess_returns) == 0:
            return 0

        return np.mean(excess_returns) / np.std(excess_returns) * np.sqrt(252)

    def _calculate_max_drawdown(self, portfolio_values: List[float]) -> float:
        """Calculate maximum drawdown"""
        if not portfolio_values:
            return 0

        peak = portfolio_values[0]
        max_drawdown = 0

        for value in portfolio_values:
            if value > peak:
                peak = value
            drawdown = (peak - value) / peak
            max_drawdown = max(max_drawdown, drawdown)

        return max_drawdown

    def _calculate_benchmark_returns(self, data: pd.DataFrame) -> List[float]:
        """Calculate benchmark (buy and hold) returns"""
        prices = data["close"]
        returns = prices.pct_change(fill_method=None).dropna().tolist()
        return returns

    def _calculate_total_return(self, returns: List[float]) -> float:
        """Calculate total return from daily returns"""
        if not returns:
            return 0
        return np.prod([1 + r for r in returns]) - 1

    def _calculate_beta(
        self, strategy_returns: List[float], benchmark_returns: List[float]
    ) -> float:
        """Calculate beta relative to benchmark"""
        if not strategy_returns or not benchmark_returns:
            return 1.0

        # Ensure same length
        min_len = min(len(strategy_returns), len(benchmark_returns))
        strategy_returns = strategy_returns[-min_len:]
        benchmark_returns = benchmark_returns[-min_len:]

        covariance = np.cov(strategy_returns, benchmark_returns)[0, 1]
        benchmark_variance = np.var(benchmark_returns)

        if benchmark_variance == 0:
            return 1.0

        return covariance / benchmark_variance

    def _save_backtest_result(self, result: BacktestResult) -> None:
        """Save backtest result to database"""
        try:
            backtest_data = {
                "symbol": result.symbol,
                "strategy_name": result.strategy_name,
                "start_date": result.start_date,
                "end_date": result.end_date,
                "initial_capital": result.initial_capital,
                "final_value": result.final_value,
                "total_return": result.total_return,
                "annualized_return": result.annualized_return,
                "volatility": result.volatility,
                "sharpe_ratio": result.sharpe_ratio,
                "max_drawdown": result.max_drawdown,
                "win_rate": result.win_rate,
                "total_trades": result.total_trades,
                "profitable_trades": result.profitable_trades,
                "avg_trade_return": result.avg_trade_return,
                "max_trade_return": result.max_trade_return,
                "min_trade_return": result.min_trade_return,
                "benchmark_return": result.benchmark_return,
                "alpha": result.alpha,
                "beta": result.beta,
                "trades_data": result.trades,
                "daily_returns": result.daily_returns,
                "portfolio_values": result.portfolio_values,
            }

            self.db_manager.save_backtest_result(
                strategy_name=result.strategy_name,
                start_date=result.start_date,
                end_date=result.end_date,
                initial_capital=result.initial_capital,
                final_capital=result.final_value,
                total_return=result.total_return,
                annualized_return=result.annualized_return,
                max_drawdown=result.max_drawdown,
                sharpe_ratio=result.sharpe_ratio,
                win_rate=result.win_rate,
                total_trades=result.total_trades,
                parameters={
                    "symbol": result.symbol,
                    "volatility": result.volatility,
                    "profitable_trades": result.profitable_trades,
                    "avg_trade_return": result.avg_trade_return,
                    "max_trade_return": result.max_trade_return,
                    "min_trade_return": result.min_trade_return,
                    "benchmark_return": result.benchmark_return,
                    "alpha": result.alpha,
                    "beta": result.beta,
                    "trades_data": result.trades,
                    "daily_returns": result.daily_returns,
                    "portfolio_values": result.portfolio_values,
                }
            )
            logger.info(f"Saved backtest result for {result.symbol}")

        except Exception as e:
            logger.error(f"Error saving backtest result: {str(e)}")

    def compare_strategies(
        self,
        symbol: str,
        strategies: List[str],
        start_date: datetime,
        end_date: datetime,
    ) -> Dict[str, BacktestResult]:
        """Compare multiple strategies"""
        results = {}

        for strategy in strategies:
            try:
                result = self.run_backtest(symbol, strategy, start_date, end_date)
                results[strategy] = result
            except Exception as e:
                logger.error(f"Error running {strategy}: {str(e)}")

        return results

    def walk_forward_analysis(
        self,
        symbol: str,
        strategy_name: str,
        start_date: datetime,
        end_date: datetime,
        train_window: int = 252,
        test_window: int = 21,
    ) -> Dict[str, Any]:
        """Perform walk-forward analysis"""
        results = []
        current_date = start_date

        while current_date + timedelta(days=train_window + test_window) <= end_date:
            train_end = current_date + timedelta(days=train_window)
            test_end = train_end + timedelta(days=test_window)

            # Train on historical data
            if strategy_name == "ml_prediction":
                self.prediction_engine.update_models([symbol])

            # Test on future data
            result = self.run_backtest(symbol, strategy_name, train_end, test_end)
            results.append(result)

            current_date += timedelta(days=test_window)

        # Aggregate results
        total_return = (
            np.prod([1 + r.total_return for r in results]) - 1 if results else 0
        )
        avg_sharpe = np.mean([r.sharpe_ratio for r in results]) if results else 0

        return {
            "total_return": total_return,
            "avg_sharpe_ratio": avg_sharpe,
            "num_periods": len(results),
            "period_results": results,
        }


class Portfolio:
    """Simple portfolio class for backtesting"""

    def __init__(self, initial_capital: float):
        self.initial_capital = initial_capital
        self.cash = initial_capital
        self.shares = 0
        self.average_cost = 0.0
        self.portfolio_values = [initial_capital]
        self.daily_returns = []

    def buy(self, shares: int, price: float, cost: float, date: datetime) -> None:
        """Buy shares"""
        if cost > self.cash:
            return

        self.cash -= cost
        self.shares += shares

        # Update average cost
        total_cost = self.average_cost * (self.shares - shares) + cost
        self.average_cost = total_cost / self.shares

    def sell(self, price: float, revenue: float, date: datetime) -> None:
        """Sell all shares"""
        self.cash += revenue
        self.shares = 0
        self.average_cost = 0.0

    def update_value(self, current_price: float) -> None:
        """Update portfolio value"""
        portfolio_value = self.cash + self.shares * current_price
        self.portfolio_values.append(portfolio_value)

        # Calculate daily return
        if len(self.portfolio_values) > 1:
            prev_value = self.portfolio_values[-2]
            daily_return = (portfolio_value - prev_value) / prev_value
            self.daily_returns.append(daily_return)

    def get_total_value(self, current_price: float) -> float:
        """Get current total portfolio value"""
        return self.cash + self.shares * current_price

    def get_daily_returns(self) -> List[float]:
        """Get daily returns"""
        return self.daily_returns.copy()
