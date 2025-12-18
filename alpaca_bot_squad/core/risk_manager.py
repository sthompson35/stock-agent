"""
Risk Manager - Volatility-Normalized Position Sizing
Uses ATR-based stops to ensure consistent risk across all trades
"""

from typing import Dict, Optional

import numpy as np
import yfinance as yf


class RiskManager:
    """
    Professional-grade risk management with volatility normalization
    """

    def __init__(self, account_size: float = 100000):
        self.account_size = account_size
        self.max_portfolio_heat = 0.08  # Max 8% portfolio heat
        self.max_single_trade_risk = 0.01  # Max 1% per trade

    def calculate_position_size(self,
                                symbol: str,
                                price: float,
                                strategy_type: str,
                                stop_atr_multiple: float = 2.0,
                                account_size: Optional[float] = None) -> Dict:
        """
        Calculate position size based on volatility-normalized risk

        Args:
            symbol: Stock symbol
            price: Current price
            strategy_type: Type of strategy (determines risk %)
            stop_atr_multiple: How many ATRs for stop (e.g., 2.0)
            account_size: Override account size

        Returns:
            {
                'shares': int,
                'position_value': float,
                'stop_price': float,
                'risk_dollars': float,
                'risk_percent': float,
                'atr': float
            }
        """
        if account_size is None:
            account_size = self.account_size

        # Get ATR for volatility
        atr = self._get_atr(symbol)

        # Strategy-specific risk parameters
        STRATEGY_RISK = {
            'TREND': 0.006,  # 0.6% risk (lower - let winners run)
            'MOMENTUM': 0.007,  # 0.7%
            'BREAKOUT': 0.008,  # 0.8% (higher volatility)
            'MEAN_REVERSION': 0.005,  # 0.5% (tight stops)
            'VOLATILITY': 0.010,  # 1.0% (event-driven)
            'VALUE': 0.004,  # 0.4% (patient holds)
            'PAIRS': 0.006,  # 0.6% (market-neutral)
            'QUANT': 0.007,  # 0.7%
        }

        risk_per_trade = STRATEGY_RISK.get(strategy_type, 0.007)
        risk_dollars = account_size * risk_per_trade

        # Calculate stop distance
        stop_distance = stop_atr_multiple * atr
        stop_price = price - stop_distance

        # Position sizing: risk_dollars / stop_distance
        shares = int(risk_dollars / stop_distance)

        # Cap at 10% position size
        max_shares = int((account_size * 0.10) / price)
        shares = min(shares, max_shares)

        # Ensure at least 1 share
        shares = max(shares, 1)

        position_value = shares * price
        actual_risk = shares * stop_distance

        return {
            'shares': shares,
            'position_value': position_value,
            'stop_price': round(stop_price, 2),
            'risk_dollars': round(actual_risk, 2),
            'risk_percent': round((actual_risk / account_size) * 100, 2),
            'atr': round(atr, 2),
            'stop_distance': round(stop_distance, 2)
        }

    def calculate_partial_exits(self, entry_price: float, atr: float, strategy_type: str) -> Dict:
        """
        Calculate partial profit-taking levels

        Args:
            entry_price: Entry price
            atr: Current ATR
            strategy_type: Strategy type

        Returns:
            {
                'first_target': (price, size),  # Take 1/3 at 1R
                'second_target': (price, size), # Take 1/3 at 2R
                'trailing_stop': atr_multiple   # Trail remaining
            }
        """
        # Strategy-specific exit rules
        EXIT_RULES = {
            'TREND': {
                'first_r': 2.0,    # Take 1/3 at 2R
                'second_r': 4.0,   # Take 1/3 at 4R
                'trail_atr': 2.5   # Trail at 2.5 ATR
            },
            'MOMENTUM': {
                'first_r': 1.5,
                'second_r': 3.0,
                'trail_atr': 2.0
            },
            'BREAKOUT': {
                'first_r': 2.0,
                'second_r': 3.5,
                'trail_atr': 2.5
            },
            'MEAN_REVERSION': {
                'first_r': 0.8,    # Quick profit (80% of risk)
                'second_r': 1.5,
                'trail_atr': 1.0   # Tight trail
            },
            'VOLATILITY': {
                'first_r': 1.0,
                'second_r': 2.0,
                'trail_atr': 1.5
            },
            'VALUE': {
                'first_r': 3.0,    # Patient targets
                'second_r': 6.0,
                'trail_atr': 3.0
            }
        }

        rules = EXIT_RULES.get(strategy_type, EXIT_RULES['MOMENTUM'])

        first_target = entry_price + (atr * rules['first_r'])
        second_target = entry_price + (atr * rules['second_r'])

        return {
            'first_target': (round(first_target, 2), 0.33),  # 1/3 position
            'second_target': (round(second_target, 2), 0.33),  # 1/3 position
            'trailing_stop_atr': rules['trail_atr'],  # Remaining 1/3
            'exit_rule': f"1/3@{rules['first_r']}R, 1/3@{rules['second_r']}R, trail {rules['trail_atr']}ATR"
        }

    def check_portfolio_heat(self, open_positions: list, new_trade_risk: float) -> bool:
        """
        Check if adding new trade would exceed portfolio heat limit

        Args:
            open_positions: List of current open positions with risk_dollars
            new_trade_risk: Risk $ for new trade

        Returns:
            True if safe to add trade, False if exceeds limit
        """
        current_heat = sum(pos.get('risk_dollars', 0) for pos in open_positions)
        total_heat = current_heat + new_trade_risk
        max_heat = self.account_size * self.max_portfolio_heat

        return total_heat <= max_heat

    def get_max_positions(self, strategy_type: str) -> int:
        """
        Get maximum concurrent positions for strategy type

        Args:
            strategy_type: Strategy type

        Returns:
            Max number of concurrent positions
        """
        MAX_POSITIONS = {
            'TREND': 8,
            'MOMENTUM': 6,
            'BREAKOUT': 5,
            'MEAN_REVERSION': 10,  # Higher turnover
            'VOLATILITY': 4,       # Higher risk per trade
            'VALUE': 12,           # Patient accumulation
            'PAIRS': 6,            # Pair = 2 positions
            'QUANT': 15            # Diversified quant
        }

        return MAX_POSITIONS.get(strategy_type, 8)

    def calculate_kelly_fraction(self, win_rate: float, avg_win: float, avg_loss: float) -> float:
        """
        Calculate Kelly Criterion position sizing

        Args:
            win_rate: Historical win rate (0.0-1.0)
            avg_win: Average win amount
            avg_loss: Average loss amount (positive)

        Returns:
            Kelly fraction (typically use 1/4 to 1/2 of full Kelly)
        """
        if avg_loss == 0:
            return 0.0

        win_loss_ratio = avg_win / avg_loss
        kelly = (win_rate * win_loss_ratio - (1 - win_rate)) / win_loss_ratio

        # Use 1/4 Kelly for safety
        fractional_kelly = kelly * 0.25

        # Cap at 2% per trade
        return min(max(fractional_kelly, 0.0), 0.02)

    def _get_atr(self, symbol: str, period: int = 14) -> float:
        """
        Get Average True Range for symbol

        Args:
            symbol: Stock symbol
            period: ATR period (default 14)

        Returns:
            ATR value
        """
        try:
            ticker = yf.Ticker(symbol)
            data = ticker.history(period="1mo")

            if len(data) < period:
                # Fallback: 2% of price
                return data['Close'].iloc[-1] * 0.02

            high = data['High']
            low = data['Low']
            close = data['Close']

            tr1 = high - low
            tr2 = abs(high - close.shift())
            tr3 = abs(low - close.shift())

            import pandas as pd
            tr = pd.concat([tr1, tr2, tr3], axis=1).max(axis=1)
            atr = tr.rolling(period).mean().iloc[-1]

            return atr if not np.isnan(atr) else data['Close'].iloc[-1] * 0.02

        except Exception:
            # Fallback: assume 2% ATR
            return 2.0

    def update_account_size(self, new_size: float):
        """Update account size for position sizing calculations"""
        self.account_size = new_size
