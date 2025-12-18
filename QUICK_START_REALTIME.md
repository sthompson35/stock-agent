# QUICK START GUIDE - Real-Time Trading

## ⚡ Get Started in 3 Steps

### 1. Run Health Check
```powershell
python system_health_check.py
```
This validates your entire setup and identifies any missing configurations.

### 2. Configure API Keys (if needed)
Edit `.env` file with your Alpaca credentials:
```env
ALPACA_PAPER_API_KEY=your_key_here
ALPACA_PAPER_API_SECRET=your_secret_here
```

### 3. Launch Trading Bots
```powershell
# Launch all bots
python activate_all_bots.py

# Or launch individual bots
python run_momentum_bot_lite.py
python -m alpaca_bot_squad.main
```

---

## 🎯 Real-Time Performance Features

### ✅ Optimized Update Intervals
All bots now configured for real-time operation:
- **Ultra Fast** (5s): Scalping strategies
- **Fast** (15s): Momentum, RSI, Breakout
- **Normal** (60s): MACD, Mean Reversion
- **Moderate** (5min): Swing trading
- **Slow** (15min): Long-term strategies

### ✅ Configuration Files
- `config/realtime_config.py` - Real-time performance settings
- `config/settings.py` - Core configuration
- `config/bot_configs.py` - Bot-specific settings
- `.vscode/settings.json` - IDE configuration with Python paths

### ✅ System Health Tools
- `system_health_check.py` - Complete system validation
- `verify_all_systems.py` - Quick status check
- `ready_check.py` - Trading readiness verification

---

## 🤖 Available Trading Bots

### Core Bots (src/agent/bots/)
1. **MomentumBot** - Trend following with strong momentum
2. **MeanReversionBot** - Buy dips, sell rallies
3. **RSIBot** - Oversold/overbought trading
4. **MACDBot** - MACD crossover strategy
5. **MultiStrategyBot** - Combined strategies

### Advanced Bots (alpaca_bot_squad/bots/)
1. **BreakoutScalper** - Quick breakout trades
2. **DividendDefensive** - Income-focused trading
3. **MeanReversion** - Statistical arbitrage
4. **PairsTrader** - Pairs trading strategy
5. **TrendRider** - Trend following
6. **VolatilityMomentum** - Volatility-based trading
7. **CryptoBot** - 24/7 cryptocurrency trading
8. **ValueFundamental** - Fundamental analysis
9. **MarketNeutral** - Market-neutral strategies
10. **AdvancedQuant** - Quantitative models

---

## 📊 Real-Time Monitoring

### Dashboard Options
```powershell
# Enhanced dashboard
python dashboard_enhanced.py

# Portfolio dashboard
python portfolio_dashboard.py

# Live key levels
python levels_dashboard.py
```

### Daily Tracking
```powershell
# Daily performance tracker
python daily_tracker.py

# Morning briefing
python morning_briefing.py
```

---

## 🔧 Performance Optimization

### Enabled Features
✓ Parallel processing for multiple symbols
✓ Aggressive caching for faster data access
✓ Async operations where possible
✓ Connection pooling for API requests
✓ Optimized update intervals per strategy
✓ Market hours detection for adaptive timing

### Real-Time Settings
- **Price Data Cache**: 30s
- **Technical Indicators Cache**: 60s
- **Account Info Refresh**: 30s
- **Position Monitoring**: 30s
- **Risk Checks**: 60s
- **Stop-Loss Monitoring**: 15s

---

## 🛡️ Safety Features

### Risk Management
- Circuit breaker at 5% portfolio drawdown
- Maximum daily loss limit: 3%
- Auto-pause on errors: 60s cooldown
- Position size limits enforced
- Stop-loss monitoring every 15s

### Emergency Controls
```python
# In config/realtime_config.py
CIRCUIT_BREAKER_THRESHOLD = 0.05  # 5% drawdown
MAX_DAILY_LOSS_PCT = 0.03         # 3% max loss
AUTO_PAUSE_ON_ERROR = True
```

---

## 📈 Market Hours Optimization

The system automatically adjusts update frequency:
- **Market Hours**: 60s updates (more active)
- **Extended Hours**: 120s updates (moderate)
- **Off Hours**: 300s updates (conserve resources)

For 24/7 crypto trading, see `alpaca_bot_squad/bots/crypto_trader.py`

---

## 🔍 Troubleshooting

### Common Issues

**Import Errors**
- Solution: VS Code settings now include `src` in Python path
- Verify: `.vscode/settings.json` has `python.analysis.extraPaths`

**API Connection**
- Run: `python system_health_check.py`
- Check: `.env` file has correct credentials
- Verify: Account is active on Alpaca

**Missing Dependencies**
```powershell
pip install -r requirements.txt
```

**Performance Issues**
- Check: `config/realtime_config.py` for tuning options
- Adjust: `WORKER_THREADS` for parallel processing
- Enable: `AGGRESSIVE_CACHING` for speed

---

## 📚 Additional Resources

### Documentation
- `README.md` - Complete project documentation
- `DAILY_ROUTINE.md` - Daily trading workflows
- `TRIGGER_GUIDE.md` - Automation triggers
- `READY_24_7.md` - 24/7 trading setup

### Strategy Guides
- `TREND_MOMENTUM_STRATEGIES.md`
- `MEAN_REVERSION_STRATEGIES.md`
- `MARKET_NEUTRAL_STRATEGIES.md`
- `VALUE_FUNDAMENTAL_STRATEGIES.md`
- `VOLATILITY_EVENT_STRATEGIES.md`
- `ADVANCED_QUANT_STRATEGIES.md`

---

## ⚠️ Important Notes

1. **Always test in paper trading first** - Use `ALPACA_PAPER_*` credentials
2. **Monitor system health** - Run health checks regularly
3. **Review logs** - Check `logs/` directory for issues
4. **Adjust for market conditions** - Update intervals and thresholds as needed
5. **Respect risk limits** - Never override safety features

---

## 🎓 Next Steps

1. ✅ Run `python system_health_check.py`
2. ✅ Configure your `.env` file
3. ✅ Test with paper trading
4. ✅ Monitor performance
5. ✅ Gradually increase position sizes
6. ✅ Review daily performance with `daily_tracker.py`

---

**Ready to Trade!** 🚀

For questions or issues, check the logs in `logs/stock_agent.log`
