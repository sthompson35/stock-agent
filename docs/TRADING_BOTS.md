# Trading Bots Documentation

Complete guide to the automated trading bots in this project.

## Overview

This project includes 5 production-ready trading bots:

1. **Momentum Bot** - Trades trending stocks using price momentum
2. **Mean Reversion Bot** - Trades oversold/overbought conditions
3. **RSI Bot** - Uses RSI with divergence detection
4. **MACD Bot** - MACD crossover with trend confirmation
5. **Multi-Strategy Bot** - Runs all bots in parallel with dynamic allocation

## Quick Start

### 1. Configure API Keys

Edit `config/api_keys.py` with your Alpaca credentials:

```python
ALPACA_API_KEY = "your_key_here"
ALPACA_SECRET_KEY = "your_secret_here"
ALPACA_BASE_URL = "https://paper-api.alpaca.markets"  # Paper trading
```

### 2. Install Dependencies

```bash
pip install -r requirements.txt
```

### 3. Run a Bot

```bash
# Run single strategy
python scripts/bots/run_momentum_bot.py

# Or run all strategies together
python scripts/bots/run_multi_strategy_bot.py
```

## Bot Strategies

### 1. Momentum Bot

**Strategy**: Buys stocks with strong upward momentum above moving average.

**Entry Signals**:
- Price > 50-day moving average
- Rate of change > 2% threshold
- Volume surge confirmation

**Exit Signals**:
- Price < moving average
- Negative rate of change
- Stop loss (3%) or take profit (6%)

**Best For**: Trending markets, growth stocks

**Example**:
```python
from agent.bots.momentum_bot import MomentumBot

bot = MomentumBot(
    symbols=["AAPL", "MSFT", "NVDA"],
    lookback_period=20,
    roc_threshold=2.0,
    ma_period=50,
    max_position_size=1000.0,
    stop_loss_pct=0.03,
    take_profit_pct=0.06
)

bot.start()
```

### 2. Mean Reversion Bot

**Strategy**: Buys oversold stocks expecting reversion to mean.

**Entry Signals**:
- Price touches lower Bollinger Band
- RSI < 30 (oversold)
- High Bollinger Band width (volatility)

**Exit Signals**:
- Price reaches upper Bollinger Band
- RSI > 70 (overbought)
- Price returns to mean with profit

**Best For**: Range-bound markets, ETFs

**Example**:
```python
from agent.bots.mean_reversion_bot import MeanReversionBot

bot = MeanReversionBot(
    symbols=["SPY", "QQQ", "DIA"],
    bb_period=20,
    bb_std=2.0,
    rsi_oversold=30,
    rsi_overbought=70,
    max_position_size=2000.0
)

bot.start()
```

### 3. RSI Bot

**Strategy**: Trades pure RSI signals with divergence detection.

**Entry Signals**:
- RSI < 30 (oversold)
- Bullish divergence (price lower low, RSI higher low)
- RSI turning upward

**Exit Signals**:
- RSI > 70 (overbought)
- RSI crosses above 50 (profit zone)
- RSI showing weakness

**Best For**: Identifying reversals, volatile stocks

**Example**:
```python
from agent.bots.rsi_bot import RSIBot

bot = RSIBot(
    symbols=["AAPL", "TSLA", "AMD"],
    rsi_period=14,
    rsi_oversold=30,
    rsi_overbought=70,
    use_divergence=True,
    max_position_size=1500.0
)

bot.start()
```

### 4. MACD Bot

**Strategy**: Trades MACD crossovers with histogram and trend filter.

**Entry Signals**:
- Bullish MACD crossover (MACD > Signal)
- Positive and increasing histogram
- Price above 200-day MA (trend filter)

**Exit Signals**:
- Bearish MACD crossover
- Histogram turning negative
- Momentum weakness

**Best For**: Catching momentum shifts, trending stocks

**Example**:
```python
from agent.bots.macd_bot import MACDBot

bot = MACDBot(
    symbols=["AAPL", "GOOGL", "META"],
    fast_period=12,
    slow_period=26,
    signal_period=9,
    use_histogram=True,
    trend_filter=True,
    max_position_size=2000.0
)

bot.start()
```

### 5. Multi-Strategy Bot

**Strategy**: Runs all 4 strategies simultaneously with dynamic allocation.

**Features**:
- Parallel execution of all strategies
- Dynamic capital allocation based on performance
- Position conflict detection
- Automatic rebalancing every hour
- Comprehensive performance tracking

**Example**:
```python
from agent.bots.multi_strategy_bot import MultiStrategyBot

bot = MultiStrategyBot(
    symbols=["AAPL", "MSFT", "GOOGL", "AMZN", "SPY", "QQQ"],
    total_capital=10000.0,
    enable_momentum=True,
    enable_mean_reversion=True,
    enable_rsi=True,
    enable_macd=True,
    rebalance_interval=3600
)

bot.start()
```

## Risk Management

All bots include built-in risk management:

- **Stop Loss**: Automatic exit when loss threshold reached
- **Take Profit**: Automatic exit when profit target reached
- **Position Sizing**: Configurable maximum position size
- **Position Limits**: Maximum concurrent positions
- **Confidence Thresholds**: Only trade high-confidence signals

## Configuration Options

### Common Parameters

```python
max_position_size = 1000.0   # Maximum $ per position
stop_loss_pct = 0.03         # 3% stop loss
take_profit_pct = 0.06       # 6% take profit
update_interval = 300        # Update every 5 minutes
```

### Strategy-Specific Parameters

**Momentum Bot**:
- `lookback_period`: Days for momentum calculation (default: 20)
- `roc_threshold`: Minimum rate of change % (default: 2.0)
- `ma_period`: Moving average period (default: 50)

**Mean Reversion Bot**:
- `bb_period`: Bollinger Bands period (default: 20)
- `bb_std`: Standard deviations (default: 2.0)
- `rsi_oversold/overbought`: RSI thresholds (default: 30/70)

**RSI Bot**:
- `rsi_period`: RSI calculation period (default: 14)
- `use_divergence`: Enable divergence detection (default: True)

**MACD Bot**:
- `fast_period/slow_period`: EMA periods (default: 12/26)
- `signal_period`: Signal line period (default: 9)
- `trend_filter`: Filter by 200-day MA (default: True)

## Monitoring

### Real-Time Logs

Bots log all activity:
- Entry/exit signals with reasons
- Position opens/closes with P&L
- Performance metrics
- Errors and warnings

### Status Updates

Multi-Strategy Bot prints periodic status:
```
Multi-Strategy Status
====================================
momentum        | Trades:  12 | Win Rate: 58.3% | P&L: $+245.30 | Positions: 2
mean_reversion  | Trades:   8 | Win Rate: 62.5% | P&L: $+189.50 | Positions: 1
rsi             | Trades:  15 | Win Rate: 60.0% | P&L: $+312.75 | Positions: 3
macd            | Trades:  10 | Win Rate: 70.0% | P&L: $+428.90 | Positions: 2
------------------------------------
TOTAL           | Trades:  45 | P&L: $+1176.45 | Positions: 8
```

## Best Practices

1. **Start with Paper Trading**
   - Always test with paper trading first
   - Use `ALPACA_BASE_URL = "https://paper-api.alpaca.markets"`

2. **Start Small**
   - Begin with small position sizes
   - Gradually increase as you gain confidence

3. **Monitor Regularly**
   - Check logs daily
   - Review performance weekly
   - Adjust parameters based on results

4. **Diversify**
   - Use Multi-Strategy Bot for diversification
   - Trade different asset classes
   - Don't over-concentrate in one sector

5. **Risk Management**
   - Never risk more than 2% per trade
   - Keep total portfolio risk under 10%
   - Use stop losses on every trade

## Troubleshooting

### Bot won't start
- Check API keys in `config/api_keys.py`
- Verify internet connection
- Check if market is open

### No trades executing
- Verify symbols are valid
- Check confidence thresholds
- Review signal generation logs
- Ensure sufficient buying power

### Poor performance
- Adjust strategy parameters
- Try different symbols
- Check market conditions (trending vs ranging)
- Review and backtest strategy

## Advanced Usage

### Custom Bot

Create your own bot by extending `BaseBot`:

```python
from agent.bots.base_bot import BaseBot

class MyCustomBot(BaseBot):
    def __init__(self, symbols, **kwargs):
        super().__init__(name="MyCustomBot", symbols=symbols, **kwargs)

    def generate_signals(self, symbol):
        # Your signal logic here
        return {
            'action': 'BUY',  # or 'SELL' or 'HOLD'
            'confidence': 0.8,
            'price': 150.0,
            'reasons': ['Your reason here']
        }

    def should_enter_position(self, symbol, signal):
        return signal['confidence'] > 0.7

    def should_exit_position(self, symbol, position):
        return True  # Your exit logic
```

### Backtesting

Before running live, backtest your strategy:

```python
from models.backtesting import BacktestingEngine

engine = BacktestingEngine()
results = engine.backtest_strategy(
    strategy_name="momentum",
    symbols=["AAPL"],
    start_date="2024-01-01",
    end_date="2024-12-01"
)

print(f"Total Return: {results['total_return']:.2%}")
print(f"Sharpe Ratio: {results['sharpe_ratio']:.2f}")
print(f"Max Drawdown: {results['max_drawdown']:.2%}")
```

## Performance Tracking

Each bot tracks:
- Total trades executed
- Win rate percentage
- Total P&L (profit and loss)
- Open positions
- Runtime statistics

Access via:
```python
status = bot.get_status()
print(status)
```

## Safety Features

- **Market Hours Check**: Only trades during market hours
- **Buying Power Check**: Verifies sufficient capital
- **Position Limits**: Prevents over-trading
- **Error Handling**: Graceful error recovery
- **Logging**: Complete audit trail

## Support

For issues or questions:
1. Check logs in `logs/` directory
2. Review configuration in `config/`
3. Consult strategy parameters
4. Test with paper trading first

## License

See LICENSE file for details.

---

**Disclaimer**: These bots are for educational purposes. Always paper trade first and understand the risks before live trading.
