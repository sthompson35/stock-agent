"""
Multi-Strategy Trading Bot

Coordinates multiple trading strategies and manages portfolio allocation.
"""

import threading
from datetime import datetime
from typing import Any, Dict, List

from config.logging_config import get_logger

from .base_bot import BaseBot
from .macd_bot import MACDBot
from .mean_reversion_bot import MeanReversionBot
from .momentum_bot import MomentumBot
from .rsi_bot import RSIBot

logger = get_logger(__name__)


class MultiStrategyBot:
    """
    Master bot that runs multiple strategies in parallel and allocates capital.

    Features:
    - Runs multiple strategy bots simultaneously
    - Allocates capital based on strategy performance
    - Prevents overlapping positions across strategies
    - Monitors and rebalances allocation
    """

    def __init__(
        self,
        symbols: List[str],
        total_capital: float = 10000.0,
        enable_momentum: bool = True,
        enable_mean_reversion: bool = True,
        enable_rsi: bool = True,
        enable_macd: bool = True,
        rebalance_interval: int = 3600  # 1 hour
    ):
        """
        Initialize multi-strategy bot

        Args:
            symbols: List of symbols to trade
            total_capital: Total capital to allocate
            enable_*: Enable/disable specific strategies
            rebalance_interval: How often to rebalance allocation (seconds)
        """
        self.symbols = symbols
        self.total_capital = total_capital
        self.rebalance_interval = rebalance_interval

        # Initialize strategy bots
        self.bots: Dict[str, BaseBot] = {}

        # Split symbols across strategies to diversify
        symbol_chunks = self._split_symbols(symbols, 4)

        if enable_momentum:
            self.bots['momentum'] = MomentumBot(
                symbols=symbol_chunks[0],
                max_position_size=total_capital * 0.1,
                update_interval=300
            )

        if enable_mean_reversion:
            self.bots['mean_reversion'] = MeanReversionBot(
                symbols=symbol_chunks[1],
                max_position_size=total_capital * 0.15,
                update_interval=300
            )

        if enable_rsi:
            self.bots['rsi'] = RSIBot(
                symbols=symbol_chunks[2],
                max_position_size=total_capital * 0.12,
                update_interval=300
            )

        if enable_macd:
            self.bots['macd'] = MACDBot(
                symbols=symbol_chunks[3],
                max_position_size=total_capital * 0.13,
                update_interval=300
            )

        # Allocation tracking
        self.allocations = {name: 1.0 / len(self.bots) for name in self.bots}

        # Control
        self.running = False
        self.threads: List[threading.Thread] = []
        self.start_time = None

        logger.info(f"MultiStrategyBot initialized with {len(self.bots)} strategies")
        logger.info(f"Strategies: {list(self.bots.keys())}")

    def _split_symbols(self, symbols: List[str], n: int) -> List[List[str]]:
        """Split symbols into n chunks"""
        chunks = [[] for _ in range(n)]
        for i, symbol in enumerate(symbols):
            chunks[i % n].append(symbol)
        return chunks

    def start(self):
        """Start all strategy bots"""
        logger.info("="*60)
        logger.info("Starting Multi-Strategy Trading Bot")
        logger.info("="*60)

        self.running = True
        self.start_time = datetime.now()

        # Start each bot in its own thread
        for name, bot in self.bots.items():
            thread = threading.Thread(
                target=bot.start,
                name=f"{name}_thread",
                daemon=True
            )
            thread.start()
            self.threads.append(thread)
            logger.info(f"Started {name} strategy")

        # Monitor and rebalance in main thread
        try:
            self._monitoring_loop()
        except KeyboardInterrupt:
            logger.info("Multi-strategy bot interrupted by user")
            self.stop()

    def stop(self):
        """Stop all strategy bots"""
        logger.info("Stopping all strategies...")
        self.running = False

        # Stop all bots
        for name, bot in self.bots.items():
            bot.stop()
            logger.info(f"Stopped {name} strategy")

        # Wait for threads
        for thread in self.threads:
            thread.join(timeout=5)

        self._print_summary()

    def _monitoring_loop(self):
        """Monitor all strategies and rebalance"""
        import time

        last_rebalance = datetime.now()

        while self.running:
            try:
                # Print status periodically
                self._print_status()

                # Check if need to rebalance
                if (datetime.now() - last_rebalance).seconds > self.rebalance_interval:
                    self._rebalance_allocation()
                    last_rebalance = datetime.now()

                # Check for position conflicts
                self._check_position_conflicts()

                # Sleep
                time.sleep(60)  # Status update every minute

            except Exception as e:
                logger.error(f"Error in monitoring loop: {e}")
                time.sleep(60)

    def _print_status(self):
        """Print status of all strategies"""
        logger.info("\n" + "="*60)
        logger.info("Multi-Strategy Status")
        logger.info("="*60)

        total_positions = 0
        total_trades = 0
        total_pnl = 0.0

        for name, bot in self.bots.items():
            status = bot.get_status()
            total_positions += status['open_positions']
            total_trades += status['total_trades']
            total_pnl += status['total_pnl']

            win_rate = 0
            if status['total_trades'] > 0:
                win_rate = (status['winning_trades'] / status['total_trades']) * 100

            logger.info(f"{name:15s} | Trades: {status['total_trades']:3d} | "
                       f"Win Rate: {win_rate:5.1f}% | P&L: ${status['total_pnl']:+8.2f} | "
                       f"Positions: {status['open_positions']}")

        logger.info("-"*60)
        logger.info(f"{'TOTAL':15s} | Trades: {total_trades:3d} | "
                   f"P&L: ${total_pnl:+8.2f} | Positions: {total_positions}")
        logger.info("="*60 + "\n")

    def _rebalance_allocation(self):
        """Rebalance capital allocation based on performance"""
        logger.info("Rebalancing strategy allocation...")

        # Calculate performance scores
        scores = {}
        for name, bot in self.bots.items():
            status = bot.get_status()

            # Score based on P&L and win rate
            if status['total_trades'] > 0:
                win_rate = status['winning_trades'] / status['total_trades']
                pnl_score = status['total_pnl'] / self.total_capital
                score = (win_rate * 0.6) + (pnl_score * 0.4)
            else:
                score = 0.5  # Neutral for strategies with no trades

            scores[name] = max(score, 0.1)  # Minimum 10% allocation

        # Normalize scores to allocations
        total_score = sum(scores.values())
        new_allocations = {name: score / total_score for name, score in scores.items()}

        # Update allocations and adjust position sizes
        for name, allocation in new_allocations.items():
            old_allocation = self.allocations[name]
            self.allocations[name] = allocation

            # Adjust max position size
            new_max_position = self.total_capital * allocation * 0.2  # 20% of allocated capital per position
            self.bots[name].max_position_size = new_max_position

            logger.info(f"{name}: {old_allocation:.1%} -> {allocation:.1%} "
                       f"(${new_max_position:.2f} per position)")

    def _check_position_conflicts(self):
        """Check for same symbol held by multiple strategies"""
        all_positions = {}

        for name, bot in self.bots.items():
            for symbol in bot.positions.keys():
                if symbol not in all_positions:
                    all_positions[symbol] = []
                all_positions[symbol].append(name)

        # Warn about conflicts
        for symbol, strategies in all_positions.items():
            if len(strategies) > 1:
                logger.warning(f"Position conflict: {symbol} held by {', '.join(strategies)}")

    def _print_summary(self):
        """Print final summary"""
        logger.info("\n" + "="*60)
        logger.info("Multi-Strategy Performance Summary")
        logger.info("="*60)

        total_trades = 0
        total_wins = 0
        total_pnl = 0.0

        for name, bot in self.bots.items():
            status = bot.get_status()
            total_trades += status['total_trades']
            total_wins += status['winning_trades']
            total_pnl += status['total_pnl']

            logger.info(f"\n{name.upper()} Strategy:")
            logger.info(f"  Trades: {status['total_trades']}")
            logger.info(f"  Wins: {status['winning_trades']}")
            logger.info(f"  Losses: {status['losing_trades']}")
            logger.info(f"  P&L: ${status['total_pnl']:+.2f}")

            if status['total_trades'] > 0:
                win_rate = (status['winning_trades'] / status['total_trades']) * 100
                logger.info(f"  Win Rate: {win_rate:.2f}%")

        logger.info("\n" + "-"*60)
        logger.info("OVERALL:")
        logger.info(f"  Total Trades: {total_trades}")
        logger.info(f"  Total Wins: {total_wins}")
        logger.info(f"  Total P&L: ${total_pnl:+.2f}")

        if total_trades > 0:
            overall_win_rate = (total_wins / total_trades) * 100
            logger.info(f"  Overall Win Rate: {overall_win_rate:.2f}%")

            roi = (total_pnl / self.total_capital) * 100
            logger.info(f"  ROI: {roi:+.2f}%")

        if self.start_time:
            runtime = datetime.now() - self.start_time
            logger.info(f"  Runtime: {runtime}")

        logger.info("="*60 + "\n")

    def get_overall_status(self) -> Dict[str, Any]:
        """Get overall status of all strategies"""
        statuses = {name: bot.get_status() for name, bot in self.bots.items()}

        total_trades = sum(s['total_trades'] for s in statuses.values())
        total_wins = sum(s['winning_trades'] for s in statuses.values())
        total_pnl = sum(s['total_pnl'] for s in statuses.values())

        return {
            'running': self.running,
            'strategies': statuses,
            'total_trades': total_trades,
            'total_wins': total_wins,
            'total_pnl': total_pnl,
            'allocations': self.allocations
        }


if __name__ == "__main__":
    # Example usage
    bot = MultiStrategyBot(
        symbols=["AAPL", "MSFT", "GOOGL", "AMZN", "META", "TSLA", "NVDA", "AMD"],
        total_capital=10000.0,
        enable_momentum=True,
        enable_mean_reversion=True,
        enable_rsi=True,
        enable_macd=True,
        rebalance_interval=3600
    )

    bot.start()
