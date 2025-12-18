# 🕐 24/7 TRADING SYSTEM

**Status:** ✅ **OPERATIONAL**
**Crypto Trading:** 24/7/365
**Stock Trading:** Monday-Friday, 9:30 AM - 4:00 PM ET
**Last Updated:** December 15, 2024

---

## 📅 TRADING SCHEDULE

### 🪙 **CRYPTOCURRENCY - 24/7**
- **Trading Days:** Every day (Monday-Sunday)
- **Trading Hours:** 24 hours (always active)
- **Bot:** CryptoBot 24/7
- **Asset Class:** Crypto (BTC/USD, ETH/USD, LTC/USD, etc.)
- **Capital Allocation:** 20% of portfolio
- **Status:** ✅ Always tradeable

**Crypto Pairs Monitored:**
- BTC/USD (Bitcoin)
- ETH/USD (Ethereum)
- LTC/USD (Litecoin)
- BCH/USD (Bitcoin Cash)
- DOGE/USD (Dogecoin)

### 📈 **STOCKS/ETFs/OPTIONS - Monday-Friday**
- **Trading Days:** Monday through Friday only
- **Regular Hours:** 9:30 AM - 4:00 PM ET
- **Pre-Market:** 4:00 AM - 9:30 AM ET (extended)
- **After-Hours:** 4:00 PM - 8:00 PM ET (extended)
- **Bots:** 6 specialized bots
- **Asset Classes:** US Equities, ETFs, Options
- **Capital Allocation:** 80% of portfolio
- **Weekend:** ❌ No trading (market closed)

**Stock Bots Active:**
1. Breakout Scalper
2. Mean Reversion
3. Dividend Defensive
4. Trend Rider
5. Pairs Trader
6. Volatility Momentum

---

## 🎯 CURRENT STATUS

### Right Now (December 16, 2024 - 12:26 AM ET):
- **Day:** Tuesday (weekday)
- **Crypto:** 🟢 **ACTIVE** - Trading now
- **Stocks:** 🔴 **CLOSED** - Opens in ~9 hours (9:30 AM ET)

### What's Trading:
- ✅ **Crypto:** Active and generating signals (1 signal: ETH/USD buy)
- ❌ **Stocks:** Waiting for market open

---

## 💰 CAPITAL ALLOCATION

**Total Portfolio:** $82,398.43

### Allocation Strategy:
```
Crypto (24/7):     $16,479.69  (20%)
  ├─ BTC/USD:       $3,295.94
  ├─ ETH/USD:       $3,295.94  ← Generated buy signal!
  ├─ LTC/USD:       $3,295.94
  ├─ BCH/USD:       $3,295.94
  └─ DOGE/USD:      $3,295.93

Stocks (M-F):      $65,918.74  (80%)
  ├─ Per Bot:      ~$10,986 each
  └─ 6 bots total
```

---

## 🚀 DEPLOYMENT OPTIONS

### Option 1: Single Scan
```bash
python deploy_unified.py
```
- Runs one scan cycle
- Crypto: Always active
- Stocks: Only if market open

### Option 2: Continuous Mode (Recommended)
```bash
python deploy_unified.py --continuous --interval 5
```
- Scans every 5 minutes
- Crypto: Trading 24/7
- Stocks: Trading Mon-Fri during market hours
- Automatically adjusts to market schedule

### Option 3: Dynasty Mode
```bash
python deploy_unified.py --mode dynasty --continuous
```
- Maximum risk allocation
- All bots at full power
- Crypto 24/7 + Stocks M-F

### Trading Modes:
- `--mode conservative` - Low risk (5% positions)
- `--mode balanced` - Medium risk (10% positions) **[Default]**
- `--mode aggressive` - High risk (15% positions)
- `--mode dynasty` - Maximum (20% positions)

---

## ⏰ MARKET TIMING

### Weekday Schedule (Monday-Friday):

**12:00 AM - 4:00 AM ET:**
- ✅ Crypto trading active
- ❌ Stock market closed

**4:00 AM - 9:30 AM ET:**
- ✅ Crypto trading active
- 🟡 Pre-market hours (extended trading available)

**9:30 AM - 4:00 PM ET:**
- ✅ Crypto trading active
- ✅ Stock market OPEN (all bots active)

**4:00 PM - 8:00 PM ET:**
- ✅ Crypto trading active
- 🟡 After-hours (extended trading available)

**8:00 PM - 12:00 AM ET:**
- ✅ Crypto trading active
- ❌ Stock market closed

### Weekend Schedule (Saturday-Sunday):

**All Day:**
- ✅ Crypto trading active (24/7)
- ❌ Stock market closed

---

## 📊 FEATURES BY ASSET TYPE

### Cryptocurrency (24/7)
✅ RSI-based momentum trading
✅ Volume spike detection
✅ 24-hour price change analysis
✅ No market hour restrictions
✅ Trades every day including weekends
✅ Instant execution
✅ Fractional crypto supported

### Stocks/ETFs (M-F)
✅ Technical analysis (RSI, MACD, Bollinger Bands)
✅ Fundamental analysis (dividends, P/E ratios)
✅ Sentiment analysis
✅ Multiple strategies (6 bots)
✅ Only trades during market hours
✅ Weekend = no trading
✅ Options trading supported

---

## 🔄 AUTOMATIC SCHEDULE HANDLING

The system automatically knows:
- ✅ When to trade crypto (always)
- ✅ When to trade stocks (M-F, 9:30-4:00 PM ET)
- ✅ How much time until market opens
- ✅ What day of the week it is
- ✅ What assets are currently tradeable

### Market Status Check:
```bash
python market_schedule.py
```

Output shows:
- Current time in ET
- Day of week
- Stock market status (open/closed)
- Crypto status (always open)
- Time until next market open
- Which assets are tradeable now

---

## 📈 CURRENT SIGNALS

### Active Signals (as of 12:26 AM ET):

**Crypto Signals: 1**
```
ETH/USD - BUY
  Amount: $1,647.97
  Price: $2,919.20
  RSI: 26.0 (Oversold)
  Reason: Oversold + Volume Spike
  Status: ✅ Can execute NOW (24/7)
```

**Stock Signals: 0**
```
Status: ⏰ Waiting for market open
Opens: 9:30 AM ET (in ~9 hours)
50 pending orders from previous session
```

---

## 🎛️ CONFIGURATION

### Market Hours (config/settings.py):
```python
# Stock Market Hours (Monday-Friday)
TRADING_HOURS_START = '09:30'  # 9:30 AM ET
TRADING_HOURS_END = '16:00'    # 4:00 PM ET
PRE_MARKET_START = '04:00'     # 4:00 AM ET
AFTER_HOURS_END = '20:00'      # 8:00 PM ET

# Crypto Trading (24/7/365)
CRYPTO_TRADING_ENABLED = True
CRYPTO_24_7 = True
```

### Capital Allocation:
- Crypto: 20% (can be adjusted)
- Stocks: 80% (can be adjusted)

---

## 🤖 BOT COVERAGE

### Total: 7 Bots

**Crypto Bot (1):**
- CryptoBot 24/7 - Active every day, all hours

**Stock Bots (6):**
- All active Monday-Friday, 9:30 AM - 4:00 PM ET
- Automatically idle on weekends and after hours

---

## ✅ SYSTEM READINESS

**Crypto Trading:**
- ✅ Bot operational
- ✅ 24/7 schedule confirmed
- ✅ Signal generation active
- ✅ Capital allocated ($16,479.69)
- ✅ Currently generating buy signals

**Stock Trading:**
- ✅ 6 bots operational
- ✅ M-F schedule configured
- ✅ 50 pending orders queued
- ✅ Capital allocated ($65,918.74)
- ⏰ Waiting for Monday 9:30 AM ET

---

## 🎯 QUICK REFERENCE

**Need to trade right now?**
- Use crypto bot (always active)
- `python deploy_unified.py` will scan crypto immediately

**Want 24/7 operation?**
- Run continuous mode
- `python deploy_unified.py --continuous`
- Crypto trades constantly, stocks trade M-F

**Weekend trading?**
- Only crypto is available
- Stock market closed Sat-Sun
- System automatically handles this

**Monday morning?**
- Crypto continues trading
- Stock bots activate at 9:30 AM ET
- Both running simultaneously

---

## 📞 DEPLOYMENT STATUS

**Current Time:** Tuesday, 12:26 AM ET
**Crypto Status:** 🟢 ACTIVE (trading now)
**Stock Status:** 🔴 CLOSED (opens 9:30 AM)
**System Health:** ✅ 100% Operational

**Ready to deploy:**
```bash
# 24/7 crypto + M-F stocks
python deploy_unified.py --continuous --mode balanced
```

---

**Last Updated:** December 15, 2024
**System:** Unified Trading (Crypto 24/7 + Stocks M-F)
**Status:** ✅ Production Ready 🚀
