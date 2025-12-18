# DAILY TRADING ROUTINE - QUICK REFERENCE

## 🌅 Every Morning (Before Market Open)

### Option 1: Automated (Recommended)
**Run once to set up:**
```powershell
# Run PowerShell as Administrator
powershell -ExecutionPolicy Bypass -File schedule_morning_prep.ps1
```
- Automatically runs at 8:30 AM ET, Monday-Friday
- Generates briefing, checks systems, creates charts
- View results in terminal or check charts in `data/charts/`

### Option 2: Manual
```bash
# Quick morning briefing (5 minutes before open)
python morning_briefing.py

# OR comprehensive preparation (15 minutes before open)
python auto_morning_prep.py
```

---

## 📊 Morning Briefing Shows:

✅ **Market Status** - Time until open, crypto status
✅ **Account Status** - Portfolio value, buying power, P&L
✅ **Pending Orders** - 65 orders ready to execute at open
✅ **Opportunities** - Oversold/overbought stocks, volume spikes
✅ **Bot Readiness** - All 7 bots operational
✅ **Action Items** - What to do next

---

## 🚀 At Market Open (9:30 AM ET)

### Deploy Trading Bots
```bash
# Balanced mode (recommended for daily trading)
python deploy_unified.py --continuous --mode balanced

# OR Dynasty mode (maximum 20% positions)
python deploy_unified.py --continuous --mode dynasty

# OR Conservative mode (smaller positions)
python deploy_unified.py --continuous --mode conservative
```

### Monitor Trading
```bash
# Live dashboard (real-time positions and P&L)
python live_dashboard.py

# Enhanced dashboard (with pending orders)
python dashboard_enhanced.py

# Portfolio dashboard (detailed P&L tracking)
python portfolio_dashboard.py
```

---

## 📈 During Market Hours (9:30 AM - 4:00 PM ET)

### Check Levels Every 30-60 Minutes
```bash
# Real-time levels for all symbols
python levels_dashboard.py

# Quick account status
python quick_status_check.py
```

### Generate Charts for Active Positions
```bash
# Specific symbol
python key_levels_chart.py AAPL

# Multiple symbols
python key_levels_chart.py SPY QQQ AAPL MSFT

# All bot watchlists (55 symbols)
python key_levels_chart.py
```

### Check Individual Bot Performance
```bash
# Run specific bot
python alpaca_bot_squad/bots/mean_reversion.py
python alpaca_bot_squad/bots/trend_rider.py
python alpaca_bot_squad/bots/breakout_scalper.py
```

---

## 🌙 After Market Close (After 4:00 PM ET)

### Review Performance
```bash
# Daily tracking
python daily_tracker.py

# Portfolio summary
python portfolio_dashboard.py
```

### Check for After-Hours Opportunities
```bash
# Crypto continues 24/7
python alpaca_bot_squad/bots/crypto_trader.py

# Pre-market scanning for next day
python morning_briefing.py
```

---

## 🌐 Crypto Trading (24/7/365)

### Anytime - Day or Night
```bash
# Check crypto opportunities
python morning_briefing.py  # Shows oversold cryptos

# Run crypto bot
python alpaca_bot_squad/bots/crypto_trader.py

# Generate crypto charts
python key_levels_chart.py BTC-USD
python key_levels_chart.py ETH-USD
python key_levels_chart.py LTC-USD
```

---

## ⚡ Quick Commands Reference

| Command | Purpose | When to Use |
|---------|---------|-------------|
| `python morning_briefing.py` | Pre-market readiness check | Before 9:30 AM |
| `python deploy_unified.py --continuous --mode balanced` | Start all bots | At 9:30 AM |
| `python levels_dashboard.py` | Check all key levels | Every 30-60 min |
| `python live_dashboard.py` | Monitor positions | During market hours |
| `python key_levels_chart.py SYMBOL` | Generate chart | For specific analysis |
| `python quick_status_check.py` | Fast account check | Quick updates |
| `python verify_24_7.py` | System verification | If issues arise |

---

## 🎯 Current Trading Status (As of Last Briefing)

### Market
- **Status**: 🔴 CLOSED
- **Opens**: Tuesday 9:30 AM ET
- **Time Until Open**: 8h 39m

### Account
- **Portfolio Value**: $100,000.00
- **Buying Power**: $82,398.43
- **Status**: ✅ READY FOR TRADING

### Pending Orders
- **Total**: 65 orders across 44 symbols
- **Estimated Value**: ~$115,959.42
- **Status**: ✅ READY TO EXECUTE AT OPEN

### Opportunities (From Last Scan)
- **Oversold** (12): BTC-USD, DOGE-USD, LTC-USD, T, TMF
- **Overbought** (18): JNJ, PEP, PFE, TSLA, BAC
- **At Support** (7): CVX, DOGE-USD, T, TLT, TMF

### Bots
- ✅ All 7 bots ready
- ✅ 55 symbols monitored
- ✅ Crypto trading active 24/7

---

## 🔄 Typical Daily Workflow

### 8:00 AM - Pre-Market Prep
```bash
python morning_briefing.py
```
- Review opportunities
- Check pending orders
- Verify account status
- Note oversold/overbought conditions

### 9:25 AM - Final Check
```bash
python levels_dashboard.py
```
- Last-minute level checks
- Identify immediate setups

### 9:30 AM - Market Open
```bash
python deploy_unified.py --continuous --mode balanced
```
- Deploy all bots
- Monitor execution

### 10:00 AM, 12:00 PM, 2:00 PM - Intraday Checks
```bash
python live_dashboard.py
python levels_dashboard.py
```
- Monitor P&L
- Check for new signals
- Adjust as needed

### 4:00 PM - Market Close
```bash
python portfolio_dashboard.py
```
- Review day's performance
- Note positions held overnight

### Evening/Weekend - Crypto Monitoring
```bash
python alpaca_bot_squad/bots/crypto_trader.py
```
- Check 24/7 crypto opportunities
- Generate crypto charts

---

## 📁 Output Locations

- **Charts**: `data/charts/` (PNG files, 300 DPI)
- **Logs**: `logs/` (bot activity logs)
- **Data**: `data/` (cache, processed data)
- **Reports**: Terminal output (copy/save as needed)

---

## 🆘 If Something Goes Wrong

### System Verification
```bash
python verify_24_7.py
python verify_all_systems.py
```

### Test Systems
```bash
python test_system.py
python test_integration.py
```

### Check for Bugs
```bash
python test_bugs.py
```

---

## 💡 Pro Tips

1. **Set Morning Alarm**: 8:30 AM ET to review briefing before open
2. **Use Automated Prep**: Schedule `schedule_morning_prep.ps1` to run automatically
3. **Check Crypto at Night**: BTC/ETH often move overnight - opportunities available 24/7
4. **Save Charts**: Charts in `data/charts/` are timestamped - review trends over time
5. **Monitor Oversold List**: Best entry opportunities often in oversold stocks/cryptos
6. **Watch Volume Spikes**: High volume = strong moves, pay attention
7. **Respect Support/Resistance**: Key levels are where big moves happen

---

## 🎓 Reading the Briefing

### BB Position
- **<20%**: Oversold, potential bounce
- **20-80%**: Neutral range
- **>80%**: Overbought, potential pullback

### RSI
- **<30**: Oversold, buy signal
- **30-70**: Neutral
- **>70**: Overbought, sell signal

### Status Indicators
- 🟢 **Oversold**: Buy opportunity
- 🔴 **Overbought**: Sell/avoid
- 🛡️ **At Support**: Potential bounce level
- 🚧 **At Resistance**: Potential reversal level
- 🔥 **Volume Spike**: Strong move in progress

---

**Last Updated**: December 16, 2025 12:50 AM ET
**System Status**: ✅ All Systems Operational
**Ready For**: Tuesday Market Open (9:30 AM ET in 8h 39m)

---

*Run `python morning_briefing.py` anytime for latest status*
