"""
Base Strategy - Abstract Base Class for All Trading Bots
Provides unified interface with professional-grade frameworks
"""

from abc import ABC, abstractmethod
from typing import Dict, List

import pandas as pd
import yfinance as yf

from .execution_manager import ExecutionManager
from .regime_detector import RegimeDetector
from .risk_manager import RiskManager
from .signal_scorer import SignalScorer


class BaseStrategy(ABC):
    """
    Abstract base class for all trading strategies

    Provides:
    - Regime filtering
    - Risk management
    - Signal scoring
    - Smart execution
    - Performance tracking
    """

    def __init__(self, client, name: str, strategy_type: str):
        """
        Initialize base strategy

        Args:
            client: Alpaca trading client
            name: Strategy name (e.g., "Trend Rider")
            strategy_type: Type for risk/execution (e.g., "TREND", "MOMENTUM")
        """
        self.client = client
        self.name = name
        self.strategy_type = strategy_type

        # Core frameworks
        self.regime_detector = RegimeDetector(client)
        self.risk_manager = RiskManager(account_size=100000)
        self.execution_manager = ExecutionManager(client)
        self.signal_scorer = SignalScorer(self.regime_detector)

        # Strategy configuration
        self.watchlist = []
        self.max_positions = self.risk_manager.get_max_positions(strategy_type)

        # Performance tracking
        self.stats = {
            'trades': 0,
            'wins': 0,
            'losses': 0,
            'win_rate': 0.0,
            'total_pnl': 0.0,
            'avg_win': 0.0,
            'avg_loss': 0.0,
            'expectancy': 0.0,
            'signals_generated': 0,
            'signals_filtered': 0,
            'regime_filtered': 0
        }

    @abstractmethod
    def scan(self, capital: float) -> List[Dict]:
        """
        Scan for trading signals

        Must be implemented by each strategy

        Args:
            capital: Available capital

        Returns:
            List of signals with format:
            {
                'symbol': str,
                'action': 'buy' | 'sell',
                'price': float,
                'confidence': float (0-100),
                'strategy': str,
                'reasoning': str
            }
        """
        pass

    def generate_signals(self, capital: float) -> List[Dict]:
        """
        Main signal generation workflow with all filters

        Args:
            capital: Available capital

        Returns:
            List of filtered, scored signals ready for execution
        """
        # Update account size for position sizing
        self.risk_manager.update_account_size(capital)

        # Get raw signals from strategy
        raw_signals = self.scan(capital)
        self.stats['signals_generated'] += len(raw_signals)

        # Filter through all quality checks
        filtered_signals = []

        for signal in raw_signals:
            # 1. Regime Filter
            strategy_name = signal.get('strategy', 'UNKNOWN')
            if not self.regime_detector.is_strategy_allowed(strategy_name):
                self.stats['regime_filtered'] += 1
                continue

            # 2. Signal Quality Score
            score_result = self.signal_scorer.score_signal(
                symbol=signal['symbol'],
                strategy_type=self.strategy_type,
                current_price=signal['price'],
                signal_direction='long' if signal['action'] == 'buy' else 'short'
            )

            if not score_result['trade_allowed']:  # Score < 70
                self.stats['signals_filtered'] += 1
                continue

            # 3. Position Sizing
            sizing = self.risk_manager.calculate_position_size(
                symbol=signal['symbol'],
                price=signal['price'],
                strategy_type=self.strategy_type,
                stop_atr_multiple=signal.get('stop_atr_multiple', 2.0)
            )

            # 4. Execution Parameters
            execution_params = self.execution_manager.get_order_params(
                symbol=signal['symbol'],
                side=signal['action'],
                shares=sizing['shares'],
                current_price=signal['price'],
                strategy_type=self.strategy_type
            )

            # Skip if execution manager says skip
            if execution_params.get('order_type') == 'skip':
                continue

            # 5. Profit Targets
            profit_targets = self.risk_manager.calculate_partial_exits(
                entry_price=signal['price'],
                atr=sizing['atr'],
                strategy_type=self.strategy_type
            )

            # Enrich signal with all professional-grade parameters
            enhanced_signal = {
                **signal,
                'signal_score': score_result['total_score'],
                'score_breakdown': score_result['breakdown'],
                'shares': sizing['shares'],
                'position_value': sizing['position_value'],
                'stop_price': sizing['stop_price'],
                'risk_dollars': sizing['risk_dollars'],
                'risk_percent': sizing['risk_percent'],
                'atr': sizing['atr'],
                'target_1': profit_targets['first_target'],
                'target_2': profit_targets['second_target'],
                'trailing_stop_atr': profit_targets['trailing_stop_atr'],
                'exit_rule': profit_targets['exit_rule'],
                'execution_params': execution_params,
                'order_type': execution_params['order_type'],
                'limit_price': execution_params.get('limit_price'),
            }

            filtered_signals.append(enhanced_signal)

        return filtered_signals

    def execute_signal(self, signal: Dict) -> Dict:
        """
        Execute a trading signal

        Args:
            signal: Enhanced signal from generate_signals()

        Returns:
            Execution result
        """
        result = self.execution_manager.execute_order(signal['execution_params'])

        if result['success']:
            self.stats['trades'] += 1

        return result

    def get_market_data(self, symbol: str, period: str = "1mo") -> pd.DataFrame:
        """
        Get market data for symbol

        Args:
            symbol: Stock symbol
            period: Data period (1d, 5d, 1mo, 3mo, 1y, etc.)

        Returns:
            DataFrame with OHLCV data
        """
        try:
            ticker = yf.Ticker(symbol)
            data = ticker.history(period=period)
            return data
        except Exception as e:
            print(f"Error getting data for {symbol}: {e}")
            return pd.DataFrame()

    def calculate_indicators(self, data: pd.DataFrame) -> pd.DataFrame:
        """
        Calculate common technical indicators

        Args:
            data: OHLCV DataFrame

        Returns:
            DataFrame with added indicator columns
        """
        if len(data) == 0:
            return data

        df = data.copy()

        # Moving Averages
        df['SMA_10'] = df['Close'].rolling(10).mean()
        df['SMA_20'] = df['Close'].rolling(20).mean()
        df['SMA_50'] = df['Close'].rolling(50).mean()
        df['SMA_200'] = df['Close'].rolling(200).mean() if len(df) >= 200 else df['SMA_50']

        # EMA
        df['EMA_12'] = df['Close'].ewm(span=12).mean()
        df['EMA_26'] = df['Close'].ewm(span=26).mean()

        # MACD
        df['MACD'] = df['EMA_12'] - df['EMA_26']
        df['MACD_Signal'] = df['MACD'].ewm(span=9).mean()
        df['MACD_Hist'] = df['MACD'] - df['MACD_Signal']

        # RSI
        delta = df['Close'].diff()
        gain = (delta.where(delta > 0, 0)).rolling(14).mean()
        loss = (-delta.where(delta < 0, 0)).rolling(14).mean()
        rs = gain / loss
        df['RSI'] = 100 - (100 / (1 + rs))

        # Bollinger Bands
        df['BB_Middle'] = df['Close'].rolling(20).mean()
        bb_std = df['Close'].rolling(20).std()
        df['BB_Upper'] = df['BB_Middle'] + (bb_std * 2)
        df['BB_Lower'] = df['BB_Middle'] - (bb_std * 2)
        df['BB_Width'] = (df['BB_Upper'] - df['BB_Lower']) / df['BB_Middle']

        # ATR
        high_low = df['High'] - df['Low']
        high_close = abs(df['High'] - df['Close'].shift())
        low_close = abs(df['Low'] - df['Close'].shift())
        tr = pd.concat([high_low, high_close, low_close], axis=1).max(axis=1)
        df['ATR'] = tr.rolling(14).mean()

        # Volume indicators
        df['Volume_SMA'] = df['Volume'].rolling(20).mean()
        df['RVOL'] = df['Volume'] / df['Volume_SMA']

        # Momentum
        df['Momentum_3mo'] = df['Close'].pct_change(63)  # ~3 months
        df['Momentum_1mo'] = df['Close'].pct_change(21)  # ~1 month

        return df

    def update_stats(self, trade_result: Dict):
        """
        Update strategy statistics

        Args:
            trade_result: Result of closed trade
                {
                    'pnl': float,
                    'entry_price': float,
                    'exit_price': float,
                    'win': bool
                }
        """
        self.stats['trades'] += 1

        pnl = trade_result['pnl']
        self.stats['total_pnl'] += pnl

        if trade_result['win']:
            self.stats['wins'] += 1
            self.stats['avg_win'] = (
                (self.stats['avg_win'] * (self.stats['wins'] - 1) + pnl) /
                self.stats['wins']
            )
        else:
            self.stats['losses'] += 1
            self.stats['avg_loss'] = (
                (self.stats['avg_loss'] * (self.stats['losses'] - 1) + abs(pnl)) /
                self.stats['losses']
            )

        # Win rate
        if self.stats['trades'] > 0:
            self.stats['win_rate'] = (self.stats['wins'] / self.stats['trades']) * 100

        # Expectancy
        if self.stats['trades'] > 0:
            win_rate = self.stats['wins'] / self.stats['trades']
            loss_rate = 1 - win_rate
            avg_loss = self.stats['avg_loss'] if self.stats['avg_loss'] > 0 else 1
            self.stats['expectancy'] = (
                (win_rate * self.stats['avg_win']) -
                (loss_rate * avg_loss)
            )

    def get_performance_summary(self) -> Dict:
        """
        Get strategy performance summary

        Returns:
            Dictionary with performance metrics
        """
        return {
            'strategy_name': self.name,
            'strategy_type': self.strategy_type,
            'total_trades': self.stats['trades'],
            'wins': self.stats['wins'],
            'losses': self.stats['losses'],
            'win_rate': round(self.stats['win_rate'], 2),
            'total_pnl': round(self.stats['total_pnl'], 2),
            'avg_win': round(self.stats['avg_win'], 2),
            'avg_loss': round(self.stats['avg_loss'], 2),
            'expectancy': round(self.stats['expectancy'], 2),
            'signals_generated': self.stats['signals_generated'],
            'signals_filtered': self.stats['signals_filtered'],
            'regime_filtered': self.stats['regime_filtered'],
            'filter_rate': round(
                (self.stats['signals_filtered'] + self.stats['regime_filtered']) /
                max(self.stats['signals_generated'], 1) * 100,
                2
            )
        }

    def __str__(self):
        return f"{self.name} ({self.strategy_type})"
