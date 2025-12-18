# 🤖 Trading Bots - Quick Reference Card

## 🚀 Quick Start (3 Steps)

### 1. Configure API Keys
```python
# Edit config/api_keys.py
ALPACA_API_KEY = "your_key_here"
ALPACA_SECRET_KEY = "your_secret_here"
ALPACA_BASE_URL = "https://paper-api.alpaca.markets"  # Paper trading
```

### 2. Launch Interactive Menu
```bash
python scripts/bots/quick_start.py
```

### 3. Or Run Directly
```bash
python scripts/bots/run_multi_strategy_bot.py
```

---

## 📊 Available Bots

| Bot | Command | Best For |
|-----|---------|----------|
| **Multi-Strategy** ⭐ | `run_multi_strategy_bot.py` | All-in-one, diversified |
| Momentum | `run_momentum_bot.py` | Trending markets |
| Mean Reversion | `run_mean_reversion_bot.py` | Range-bound markets |
| RSI | `run_rsi_bot.py` | Reversals |
| MACD | `run_macd_bot.py` | Momentum shifts |

**⭐ Recommended:** Start with Multi-Strategy Bot

---

## 💻 Code Examples

### Simple - Run Multi-Strategy Bot
```python
from src.agent.bots.multi_strategy_bot import MultiStrategyBot

bot = MultiStrategyBot(
    symbols=["AAPL", "MSFT", "GOOGL", "SPY", "QQQ"],
    total_capital=10000.0
)
bot.start()
```

### Custom - Run Momentum Bot
```python
from src.agent.bots.momentum_bot import MomentumBot

bot = MomentumBot(
    symbols=["TSLA", "NVDA", "AMD"],
    max_position_size=1000.0,
    stop_loss_pct=0.03,  # 3% stop loss
    take_profit_pct=0.06  # 6% take profit
)
bot.start()
```

### Pre-configured Template
```python
from config.bot_configs import get_config
from src.agent.bots.multi_strategy_bot import MultiStrategyBot

config = get_config('moderate_multi')
bot = MultiStrategyBot(**config)
bot.start()
```

---

## ⚙️ Common Parameters

```python
symbols = ["AAPL", "MSFT"]      # Stocks to trade
max_position_size = 1000.0      # $ per position
stop_loss_pct = 0.03            # 3% stop loss
take_profit_pct = 0.06          # 6% take profit
update_interval = 300           # Check every 5 min
```

---

## 🎯 Pre-configured Strategies

Use these with `get_config()`:

**Conservative:**
- `conservative_multi` - ETFs only, low risk
- `conservative_mean_reversion` - Safe mean reversion

**Moderate (Recommended):**
- `moderate_multi` - Balanced approach ⭐
- `moderate_momentum` - Standard momentum
- `moderate_rsi` - Standard RSI

**Aggressive:**
- `aggressive_multi` - High risk/reward
- `aggressive_momentum` - Fast momentum
- `aggressive_macd` - Quick MACD signals

**Sector-Specific:**
- `tech` - Technology stocks
- `energy` - Energy sector
- `finance` - Financial sector

**Time-Based:**
- `intraday` - Day trading
- `swing` - Swing trading

---

## 📈 Monitor Performance

```python
# Get bot status
status = bot.get_status()

print(f"Total Trades: {status['total_trades']}")
print(f"Win Rate: {status['winning_trades']}/{status['total_trades']}")
print(f"Total P&L: ${status['total_pnl']:.2f}")
print(f"Open Positions: {status['open_positions']}")
```

---

## 🛡️ Risk Management

All bots include:
- ✅ Automatic stop loss
- ✅ Automatic take profit
- ✅ Position size limits
- ✅ Maximum concurrent positions
- ✅ Market hours checking
- ✅ Buying power verification

---

## 📁 File Locations

```
Bot Code:          src/agent/bots/
Runner Scripts:    scripts/bots/
Configurations:    config/bot_configs.py
Examples:          examples/trading_bot_examples.py
Documentation:     docs/TRADING_BOTS.md
Summary:           docs/BOTS_SUMMARY.md
```

---

## 🔥 Most Common Use Cases

### 1. Beginner - Safe Start
```bash
python scripts/bots/run_mean_reversion_bot.py
# Trades: SPY, QQQ (ETFs)
# Risk: Low
```

### 2. Intermediate - Diversified
```bash
python scripts/bots/run_multi_strategy_bot.py
# Trades: Multiple stocks
# Risk: Medium
# Strategies: All 4
```

### 3. Advanced - Custom Strategy
```python
from src.agent.bots.base_bot import BaseBot

class MyBot(BaseBot):
    def generate_signals(self, symbol):
        # Your logic here
        pass
```

---

## ⚠️ Safety Checklist

Before going live:
- [ ] Set up paper trading account
- [ ] Configure API keys correctly
- [ ] Test with small position sizes
- [ ] Monitor for 2+ weeks
- [ ] Understand each strategy
- [ ] Set appropriate stop losses
- [ ] Check logs regularly

---

## 🆘 Quick Troubleshooting

| Problem | Solution |
|---------|----------|
| Bot won't start | Check API keys in `config/api_keys.py` |
| No trades | Verify market hours, check buying power |
| Import errors | Run from project root directory |
| Poor performance | Adjust parameters, try different symbols |

---

## 📚 Learn More

- **Full Guide:** [docs/TRADING_BOTS.md](TRADING_BOTS.md)
- **Summary:** [docs/BOTS_SUMMARY.md](BOTS_SUMMARY.md)
- **Examples:** [examples/trading_bot_examples.py](../examples/trading_bot_examples.py)

---

## 🎓 Trading Tips

1. **Start Small** - Begin with ETFs (SPY, QQQ)
2. **Paper Trade** - Test for weeks before real money
3. **Diversify** - Use Multi-Strategy Bot
4. **Monitor** - Check logs and performance daily
5. **Adjust** - Fine-tune based on results

---

## 💡 Pro Tips

- **Best Results:** Multi-Strategy Bot with moderate settings
- **Safest:** Mean Reversion Bot with ETFs
- **Most Trades:** RSI Bot with volatile stocks
- **Best Win Rate:** MACD Bot with trend filter
- **Fastest:** Momentum Bot with short lookback

---

## 🏁 Get Started Now

```bash
# Option 1: Interactive menu
python scripts/bots/quick_start.py

# Option 2: Direct launch (recommended)
python scripts/bots/run_multi_strategy_bot.py

# Option 3: Custom code
python examples/trading_bot_examples.py
```

---

**Questions?** Check [docs/TRADING_BOTS.md](TRADING_BOTS.md) for complete documentation.

**Disclaimer:** Educational purposes only. Paper trade first!
