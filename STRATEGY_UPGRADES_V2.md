# STRATEGY UPGRADES V2.0 - PROFESSIONAL GRADE ENHANCEMENTS

## 🎯 Overview

This document specifies comprehensive upgrades to all 28 trading strategies, transforming them from basic signal generators into professional-grade, regime-aware, risk-normalized trading systems.

**Upgrade Categories:**
- **Global Framework**: Applies to ALL strategies
- **Category-Specific**: Enhancements per strategy type
- **Reality Calibration**: Fix unrealistic statistics
- **Implementation Templates**: Drop-in code specs

---

## 🌍 GLOBAL UPGRADES (Apply to Every Strategy)

### A) Regime Filter (Prevents Using Wrong Tool)

**Problem:** Trend strategies fail in choppy markets; mean reversion fails in strong trends.

**Solution:** Classify market regime before ANY bot fires.

```python
class RegimeDetector:
    """Market regime classification for all strategies"""

    def __init__(self, client):
        self.client = client

    def get_regime_score(self) -> dict:
        """
        Returns regime classification (0-100 score per regime type)
        """
        spy_data = self.get_spy_data(period="1y")

        # Calculate regime indicators
        sma_200 = spy_data['Close'].rolling(200).mean().iloc[-1]
        sma_50 = spy_data['Close'].rolling(50).mean().iloc[-1]
        current_price = spy_data['Close'].iloc[-1]

        # ADX for trend strength
        adx = self.calculate_adx(spy_data, period=14)

        # ATR for volatility
        atr_pct = (spy_data['Close'].rolling(14).std() / current_price) * 100

        # VIX for risk sentiment
        vix_data = self.get_vix_data()
        vix_current = vix_data['Close'].iloc[-1]
        vix_sma = vix_data['Close'].rolling(20).mean().iloc[-1]

        # Breadth (advance/decline if available)
        breadth_score = self.calculate_breadth()

        # REGIME CLASSIFICATION
        regimes = {
            'TREND': 0,
            'CHOP': 0,
            'RISK_OFF': 0,
            'EVENT': 0
        }

        # TREND REGIME: SPY > 200DMA + 50DMA slope up + ADX > 18
        if current_price > sma_200:
            regimes['TREND'] += 40
        if sma_50 > spy_data['Close'].rolling(50).mean().iloc[-10]:  # 50DMA rising
            regimes['TREND'] += 30
        if adx > 18:
            regimes['TREND'] += 30

        # CHOP REGIME: SPY near 200DMA, ADX < 18, ATR% elevated
        distance_from_200 = abs((current_price - sma_200) / sma_200) * 100
        if distance_from_200 < 3:  # Within 3% of 200DMA
            regimes['CHOP'] += 40
        if adx < 18:
            regimes['CHOP'] += 40
        if atr_pct > atr_pct.rolling(60).mean():
            regimes['CHOP'] += 20

        # RISK-OFF REGIME: SPY < 200DMA + VIX uptrend + breadth weak
        if current_price < sma_200:
            regimes['RISK_OFF'] += 40
        if vix_current > vix_sma:
            regimes['RISK_OFF'] += 30
        if breadth_score < 45:  # Weak breadth
            regimes['RISK_OFF'] += 30

        # EVENT REGIME: Earnings season + volatility expansion
        if self.is_earnings_season():
            regimes['EVENT'] += 50
        if atr_pct > atr_pct.rolling(60).mean() * 1.3:  # Vol expanding
            regimes['EVENT'] += 50

        return regimes

    def is_strategy_allowed(self, strategy_name: str, regime: dict) -> bool:
        """
        Check if strategy is allowed to trade in current regime
        """
        # Define regime requirements per strategy
        REGIME_REQUIREMENTS = {
            # TREND STRATEGIES - need TREND regime
            'TIME_SERIES_MOMENTUM': {'TREND': 60},
            'PULLBACK_IN_TREND': {'TREND': 50},
            'BREAKOUT_MOMENTUM': {'TREND': 40, 'EVENT': 40},
            'MOMENTUM_ROTATION': {'TREND': 55},
            'RELATIVE_STRENGTH': {'TREND': 65},

            # MEAN REVERSION - need CHOP regime
            'RSI_ZSCORE_OVERSOLD': {'CHOP': 50},
            'VWAP_REVERSION': {'CHOP': 40},
            'BB_REVERSION': {'CHOP': 60},
            'GAP_FILL': {'CHOP': 45},
            'SUPPORT_RESISTANCE': {'CHOP': 50},

            # EVENT STRATEGIES - need EVENT regime
            'EARNINGS_MOMENTUM': {'EVENT': 70},
            'POST_EARNINGS_DRIFT': {'EVENT': 60},
            'VOLATILITY_EXPANSION': {'EVENT': 50, 'CHOP': 40},
            'NEWS_CATALYST': {'EVENT': 65},
            'ORB': {'TREND': 40, 'EVENT': 40},

            # FUNDAMENTAL - work in most regimes (lower thresholds)
            'VALUE_INVESTING': {'RISK_OFF': 40},
            'QUALITY_FACTOR': {'TREND': 30, 'CHOP': 30},
            'DIVIDEND_YIELD': {'RISK_OFF': 35, 'CHOP': 35},

            # MARKET-NEUTRAL - work in all regimes
            'PAIRS_TRADING': {},  # No regime requirement
            'STAT_ARB': {},
            'MARKET_NEUTRAL_LS': {},
        }

        requirements = REGIME_REQUIREMENTS.get(strategy_name, {})
        if not requirements:  # No requirements = always allowed
            return True

        # Check if any regime meets threshold
        for regime_type, threshold in requirements.items():
            if regime.get(regime_type, 0) >= threshold:
                return True

        return False
```

**Implementation:** Every bot's `scan()` method must check regime FIRST.

---

### B) Risk Normalization (Stop Fantasy Win-Rates)

**Problem:** Win-rates are meaningless without controlling loss size.

**Solution:** Volatility-targeted position sizing.

```python
class RiskManager:
    """Volatility-normalized position sizing for all strategies"""

    def __init__(self, account_equity: float):
        self.account_equity = account_equity

    def calculate_position_size(
        self,
        symbol: str,
        entry_price: float,
        strategy_type: str,
        atr: float
    ) -> int:
        """
        Calculate position size using volatility targeting

        Args:
            symbol: Stock symbol
            entry_price: Entry price
            strategy_type: Strategy category (trend, mean_reversion, etc)
            atr: 14-period ATR

        Returns:
            Number of shares to buy
        """
        # RISK PER TRADE by strategy type
        RISK_PCT = {
            'trend': 0.0075,          # 0.75% - wider stops
            'mean_reversion': 0.005,  # 0.50% - tighter stops
            'breakout': 0.006,        # 0.60% - medium stops
            'event': 0.004,           # 0.40% - smaller risk (volatile)
            'fundamental': 0.01,      # 1.00% - long hold time
            'market_neutral': 0.0025  # 0.25% - pairs hedge
        }

        # ATR MULTIPLIER for stop distance by strategy
        ATR_MULTIPLIER = {
            'trend': 2.5,             # Wider stops for trends
            'mean_reversion': 1.5,    # Tight stops for MR
            'breakout': 1.8,          # Medium stops
            'event': 1.2,             # Very tight (volatile)
            'fundamental': 3.0,       # Wide stops (patient)
            'market_neutral': 1.0     # Tight (hedged)
        }

        # Calculate stop distance
        risk_pct = RISK_PCT.get(strategy_type, 0.005)
        atr_mult = ATR_MULTIPLIER.get(strategy_type, 2.0)

        stop_distance = atr * atr_mult
        risk_dollars = self.account_equity * risk_pct

        # Position size
        shares = int(risk_dollars / stop_distance)

        # Position value check (don't exceed max position size)
        position_value = shares * entry_price
        max_position_value = self.account_equity * 0.15  # Max 15% per position

        if position_value > max_position_value:
            shares = int(max_position_value / entry_price)

        return max(1, shares)  # At least 1 share
```

**Key Changes:**
- Position size now based on volatility, NOT arbitrary percentages
- Each strategy type has appropriate risk profile
- ATR-based stops prevent "guessing" stop levels

---

### C) Execution Rules (Reduce Slippage + Bad Fills)

```python
class ExecutionManager:
    """Smart order execution for all strategies"""

    def get_order_type(self, strategy_category: str, action: str) -> dict:
        """
        Determine order type based on strategy and action

        Returns dict with: order_type, limit_offset, time_in_force
        """
        rules = {
            'mean_reversion': {
                'BUY': {
                    'order_type': 'limit',      # Fade with limits
                    'limit_offset': -0.001,     # 0.1% below market
                    'time_in_force': 'day'
                },
                'SELL': {
                    'order_type': 'limit',
                    'limit_offset': 0.001,      # 0.1% above market
                    'time_in_force': 'day'
                }
            },
            'breakout': {
                'BUY': {
                    'order_type': 'stop_limit',  # Buy stops for breakouts
                    'stop_offset': 0.002,         # 0.2% above breakout
                    'limit_offset': 0.003,        # 0.3% limit
                    'time_in_force': 'day'
                },
                'SELL': {
                    'order_type': 'limit',
                    'limit_offset': 0.001,
                    'time_in_force': 'day'
                }
            },
            'trend': {
                'BUY': {
                    'order_type': 'limit',
                    'limit_offset': -0.0005,  # Small limit
                    'time_in_force': 'day'
                },
                'SELL': {
                    'order_type': 'market',   # Exit trends at market
                    'time_in_force': 'day'
                }
            }
        }

        return rules.get(strategy_category, {}).get(action, {
            'order_type': 'market',
            'time_in_force': 'day'
        })

    def is_tradeable(self, symbol: str, current_time: datetime) -> bool:
        """
        Check if stock is tradeable now

        Filters:
        - No first/last 2 minutes (except ORB)
        - Spread check
        - Volume check
        """
        # Time filter (skip first/last 2 min)
        market_open = current_time.replace(hour=9, minute=30, second=0)
        market_close = current_time.replace(hour=16, minute=0, second=0)

        if current_time < market_open + timedelta(minutes=2):
            return False
        if current_time > market_close - timedelta(minutes=2):
            return False

        # Get quote
        quote = self.get_latest_quote(symbol)

        # Spread filter: < 0.15%
        spread_pct = ((quote['ask'] - quote['bid']) / quote['bid']) * 100
        if spread_pct > 0.15:
            return False

        # Volume filter: ensure liquidity
        if quote.get('volume', 0) < 100000:  # Min 100k daily volume
            return False

        return True
```

**Execution Improvements:**
- ✅ Mean reversion uses LIMITS (fade into moves)
- ✅ Breakouts use STOP-LIMITS (chase momentum carefully)
- ✅ Trends use smart limits on entry, market on exit
- ✅ Skip first/last 2 minutes (except ORB)
- ✅ Spread filter prevents slippage
- ✅ Volume filter ensures liquidity

---

### D) Portfolio Constraints (Prevent Strategy Pile-Ups)

```python
class PortfolioConstraints:
    """Portfolio-level risk management"""

    def __init__(self, client):
        self.client = client

    def check_constraints(self, new_signal: dict) -> dict:
        """
        Check if new signal violates portfolio constraints

        Returns: {
            'allowed': bool,
            'reason': str,
            'current_exposure': dict
        }
        """
        positions = self.client.get_all_positions()

        # Calculate current exposures
        exposures = self.calculate_exposures(positions)

        # CONSTRAINT 1: Max exposure per sector (30%)
        new_sector = self.get_sector(new_signal['symbol'])
        sector_exposure = exposures['sectors'].get(new_sector, 0)

        if sector_exposure > 0.30:
            return {
                'allowed': False,
                'reason': f'Sector {new_sector} at {sector_exposure*100:.1f}% (max 30%)',
                'current_exposure': exposures
            }

        # CONSTRAINT 2: Max correlated positions (no more than 2 in same theme)
        theme = new_signal.get('theme', 'unknown')
        theme_count = exposures['themes'].get(theme, 0)

        if theme_count >= 2:
            return {
                'allowed': False,
                'reason': f'Theme {theme} has {theme_count} positions (max 2)',
                'current_exposure': exposures
            }

        # CONSTRAINT 3: Max positions per bot
        bot_name = new_signal['bot']
        bot_positions = exposures['bots'].get(bot_name, 0)

        MAX_POSITIONS_PER_BOT = {
            'TrendRider': 5,
            'BreakoutScalper': 2,
            'MeanReversion': 4,
            'VolatilityMomentum': 3,
            'ValueFundamental': 8,
            'MomentumRotation': 5,
            'RelativeStrength': 6,
            'PairsTrader': 10,  # Pairs count as 2
            'MarketNeutral': 12,
            'AdvancedQuant': 4
        }

        max_allowed = MAX_POSITIONS_PER_BOT.get(bot_name, 5)
        if bot_positions >= max_allowed:
            return {
                'allowed': False,
                'reason': f'Bot {bot_name} at {bot_positions}/{max_allowed} positions',
                'current_exposure': exposures
            }

        # CONSTRAINT 4: Max gross exposure (85% of equity)
        gross_exposure = exposures['gross_exposure']
        if gross_exposure > 0.85:
            return {
                'allowed': False,
                'reason': f'Gross exposure at {gross_exposure*100:.1f}% (max 85%)',
                'current_exposure': exposures
            }

        return {
            'allowed': True,
            'reason': 'All constraints passed',
            'current_exposure': exposures
        }
```

**Portfolio Protections:**
- ✅ Max 30% per sector (prevents sector blow-ups)
- ✅ Max 2 positions per theme (e.g., "AI stocks")
- ✅ Position limits per bot (prevents over-trading)
- ✅ Max 85% gross exposure (cash buffer)

---

### E) Signal Scoring (Binary → Probability)

**Old Way:** Simple TRUE/FALSE signals
**New Way:** 0-100 score, only trade if score > threshold

```python
class SignalScorer:
    """Convert binary signals into probability scores (0-100)"""

    def score_signal(self, signal_data: dict, strategy_type: str) -> int:
        """
        Calculate signal quality score (0-100)

        Components (0-25 each):
        - Trend strength
        - Volatility condition
        - Volume confirmation
        - Market regime alignment
        """
        score = 0

        # 1) TREND STRENGTH (0-25)
        trend_score = self.score_trend_strength(signal_data)
        score += trend_score

        # 2) VOLATILITY CONDITION (0-25)
        vol_score = self.score_volatility(signal_data, strategy_type)
        score += vol_score

        # 3) VOLUME CONFIRMATION (0-25)
        volume_score = self.score_volume(signal_data)
        score += volume_score

        # 4) MARKET REGIME ALIGNMENT (0-25)
        regime_score = self.score_regime_alignment(signal_data, strategy_type)
        score += regime_score

        return min(100, max(0, score))

    def score_trend_strength(self, data: dict) -> int:
        """Score 0-25 based on trend alignment"""
        score = 0

        # MA alignment: 5>20>50>200
        if data.get('sma_5', 0) > data.get('sma_20', 0):
            score += 7
        if data.get('sma_20', 0) > data.get('sma_50', 0):
            score += 6
        if data.get('sma_50', 0) > data.get('sma_200', 0):
            score += 6

        # Price above key MAs
        if data.get('price', 0) > data.get('sma_50', 0):
            score += 6

        return min(25, score)

    def score_volatility(self, data: dict, strategy_type: str) -> int:
        """Score 0-25 based on volatility alignment"""
        atr_pct = data.get('atr_pct', 0)
        atr_avg = data.get('atr_pct_avg', atr_pct)

        # Different strategies want different vol environments
        if strategy_type in ['trend', 'fundamental']:
            # Want LOWER volatility (stable trends)
            if atr_pct < atr_avg * 0.8:
                return 25
            elif atr_pct < atr_avg:
                return 18
            elif atr_pct < atr_avg * 1.2:
                return 12
            else:
                return 5

        elif strategy_type in ['breakout', 'event']:
            # Want HIGHER volatility (explosive moves)
            if atr_pct > atr_avg * 1.3:
                return 25
            elif atr_pct > atr_avg * 1.1:
                return 18
            elif atr_pct > atr_avg:
                return 12
            else:
                return 5

        else:  # mean_reversion, market_neutral
            # Want NORMAL volatility
            if 0.9 * atr_avg < atr_pct < 1.1 * atr_avg:
                return 25
            elif 0.8 * atr_avg < atr_pct < 1.2 * atr_avg:
                return 15
            else:
                return 8

    def score_volume(self, data: dict) -> int:
        """Score 0-25 based on volume confirmation"""
        rvol = data.get('rvol', 1.0)  # Relative volume

        # Higher RVOL = stronger confirmation
        if rvol > 2.0:
            return 25
        elif rvol > 1.5:
            return 20
        elif rvol > 1.2:
            return 15
        elif rvol > 1.0:
            return 10
        elif rvol > 0.8:
            return 5
        else:
            return 0

    def score_regime_alignment(self, data: dict, strategy_type: str) -> int:
        """Score 0-25 based on market regime fit"""
        regime = data.get('regime', {})

        # Match strategy to regime
        REGIME_PREFERENCE = {
            'trend': 'TREND',
            'mean_reversion': 'CHOP',
            'breakout': 'TREND',
            'event': 'EVENT',
            'fundamental': 'RISK_OFF',  # Value shines in corrections
            'market_neutral': None  # No preference
        }

        preferred_regime = REGIME_PREFERENCE.get(strategy_type)

        if preferred_regime is None:  # Market neutral
            return 25

        regime_score = regime.get(preferred_regime, 0)

        # Scale regime score (0-100) to signal score (0-25)
        return int(regime_score * 0.25)
```

**Signal Threshold:**
- **Score > 70**: Trade (high quality)
- **Score 60-70**: Consider (medium quality)
- **Score < 60**: Skip (low quality)

---

## 📊 REALITY CHECK: Fix Fantasy Statistics

### Problem: Unrealistic Win-Rate + R:R Combinations

**Old Claims:**
- "65-80% win rate with 1:3 R:R" ← **FANTASY**
- Most strategies claiming 70%+ win rate ← **OVERFIT**

**Reality:**
- **High win rate (70-80%)** → **Low R:R (1:1 to 1:2)**
- **High R:R (1:3+)** → **Lower win rate (35-50%)**
- You can't have both unless you're Renaissance Technologies

### New Realistic Targets (After Fees/Slippage)

| Strategy Type | Win Rate | Avg R:R | Expectancy | Notes |
|--------------|----------|---------|------------|-------|
| **Mean Reversion** | 65-72% | 1:1.3 | 0.30 | High WR, tight stops |
| **Trend Following** | 42-48% | 1:2.8 | 0.35 | Low WR, big wins |
| **Breakout** | 38-45% | 1:2.5 | 0.25 | Many fakeouts |
| **Value/Quality** | 55-62% | 1:2.0 | 0.38 | Patient holds |
| **Event-Driven** | 48-55% | 1:2.2 | 0.28 | Volatile outcomes |
| **Market-Neutral** | 58-64% | 1:1.1 | 0.15 | Low variance |

**Expectancy Formula:**
```
Expectancy = (Win% × AvgWin) - (Loss% × AvgLoss)

Example (Trend Following):
Win Rate: 45%, Avg Win: 2.8R, Avg Loss: 1R
Expectancy = (0.45 × 2.8) - (0.55 × 1.0) = 1.26 - 0.55 = 0.71R per trade
```

**Key Insight:** Expectancy > 0.25R is good. Focus on this, not fantasy win rates.

---

## 📋 STRATEGY SPEC SHEET TEMPLATE

For each of the 28 strategies, we need:

```python
class StrategySpec:
    """Template for strategy specification"""

    def __init__(self):
        self.name = "STRATEGY_NAME"
        self.category = "trend|mean_reversion|event|fundamental|market_neutral|advanced"

        # REGIME REQUIREMENTS
        self.regime_requirements = {
            'TREND': 60,      # Need 60+ trend score
            'CHOP': 0,        # Or any chop score
            'RISK_OFF': 0,
            'EVENT': 0
        }

        # INPUTS
        self.inputs = {
            'lookback_period': 20,
            'ma_periods': [10, 20, 50, 200],
            'atr_period': 14,
            'volume_period': 20,
            # ... strategy-specific inputs
        }

        # FILTERS (must ALL pass)
        self.entry_filters = [
            "price > sma_200",                    # Trend filter
            "atr_pct < atr_pct_avg * 1.2",       # Vol filter
            "rvol > 1.1",                         # Volume filter
            "signal_score > 70",                  # Quality filter
            # ... strategy-specific filters
        ]

        # SIGNAL TRIGGERS
        self.entry_trigger = "SPECIFIC_CONDITION"  # e.g., "MACD cross + price > 20MA"

        # STOP MODEL
        self.stop_model = {
            'type': 'atr',           # atr|fixed|trailing|time
            'atr_multiplier': 2.5,   # For ATR stops
            'fixed_pct': None,       # For fixed % stops
            'trailing_pct': None,    # For trailing stops
            'time_bars': 25          # Time stop in bars
        }

        # EXIT MODEL
        self.exit_model = {
            'take_profit': {
                'type': 'multiple',  # multiple|trailing|target
                'targets': [
                    {'r_multiple': 1.5, 'size_pct': 0.33},  # 1/3 at 1.5R
                    {'r_multiple': 2.5, 'size_pct': 0.33},  # 1/3 at 2.5R
                    {'r_multiple': 0, 'size_pct': 0.34, 'trail': 'sma_20'}  # Runner trails 20MA
                ],
            },
            'stop_loss': {
                'initial': 'atr_2.5',  # From stop_model
                'trailing': 'sma_20',   # Trail with 20MA once profitable
            },
            'time_stop': 25,  # Exit if no progress in N bars
            'trend_break': 'price < sma_50'  # Exit on trend break
        }

        # SIZING MODEL
        self.sizing_model = {
            'risk_pct': 0.0075,      # 0.75% risk per trade
            'atr_multiplier': 2.5,   # For stop distance
            'max_position_pct': 0.15, # Max 15% of equity per position
            'confidence_scaling': {
                'score_80_plus': 1.5,  # 1.5x size if score > 80
                'score_70_80': 1.0,    # Normal size 70-80
                'score_60_70': 0.5,    # Half size 60-70
                'score_below_60': 0    # No trade < 60
            }
        }

        # EXECUTION MODEL
        self.execution = {
            'order_type': 'limit',      # limit|market|stop_limit
            'limit_offset_pct': -0.001, # -0.1% for buys
            'time_in_force': 'day',
            'allow_premarket': False,
            'allow_afterhours': False,
            'skip_first_min': 2,        # Skip first 2 minutes
            'skip_last_min': 2          # Skip last 2 minutes
        }

        # EXPECTED PERFORMANCE (Realistic)
        self.performance_targets = {
            'win_rate': 0.45,           # 45% (realistic for trend)
            'avg_win_r': 2.8,           # Avg win = 2.8R
            'avg_loss_r': 1.0,          # Avg loss = 1R
            'expectancy_r': 0.71,       # (0.45*2.8) - (0.55*1.0)
            'sharpe_target': 1.2,
            'max_drawdown': 0.18,       # 18% max DD
            'hold_time_avg_days': 35
        }
```

This template will be filled for all 28 strategies in the next sections.

---

## 📁 IMPLEMENTATION FILES NEEDED

For each bot in `alpaca_bot_squad/bots/`, create/update:

1. **Bot class file** (e.g., `trend_rider.py`)
   - Inherit from base strategy class
   - Implement regime check
   - Implement signal scoring
   - Use risk normalization
   - Apply execution rules

2. **Config file** (e.g., `configs/trend_rider_config.py`)
   - Store all strategy spec parameters
   - Easy tuning without touching code

3. **Base classes** (create new)
   - `base_strategy.py` - Abstract base with all global upgrades
   - `regime_detector.py` - Market regime classifier
   - `risk_manager.py` - Position sizing engine
   - `execution_manager.py` - Smart order execution
   - `signal_scorer.py` - Signal quality scoring

---

## 🎯 NEXT STEPS

Would you like me to create:

1. **Detailed spec sheets** for all 28 strategies (separate document)?
2. **Base class implementations** (`base_strategy.py`, etc)?
3. **Example upgraded bot** (e.g., enhanced `TrendRider` with all upgrades)?
4. **Testing framework** to validate new expectancy calculations?

Let me know which component to build first, and I'll create the production-ready implementation!
