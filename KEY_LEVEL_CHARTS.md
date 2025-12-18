# KEY LEVEL CHARTS - COMPREHENSIVE GUIDE

## 📊 Overview
This document identifies all key level charts and technical analysis tools available in the trading system.

---

## 🎯 Available Chart Systems

### 1. **Key Levels Chart Generator** (`key_levels_chart.py`)
**Purpose**: Generate comprehensive technical analysis charts with visual key levels

**Key Features**:
- ✅ Support & Resistance Levels (clustered pivot points)
- ✅ Bollinger Bands (upper, middle, lower)
- ✅ Moving Averages (SMA 20, 50, 200 + EMA 9, 21)
- ✅ Fibonacci Retracement Levels (0, 23.6%, 38.2%, 50%, 61.8%, 78.6%, 100%)
- ✅ RSI (Relative Strength Index) with overbought/oversold zones
- ✅ Volume Profile with Point of Control (POC)
- ✅ Volume Analysis with 20-day MA
- ✅ Price zones highlighted

**Usage**:
```bash
# Generate chart for specific symbol
python key_levels_chart.py SPY

# Generate charts for all bot watchlists (55 symbols)
python key_levels_chart.py
```

**Output**: High-resolution PNG charts saved to `data/charts/`

---

### 2. **Levels Dashboard** (`levels_dashboard.py`)
**Purpose**: Real-time display of key technical levels across all bot watchlists

**Key Features**:
- ✅ Live price monitoring
- ✅ Support/Resistance identification
- ✅ Bollinger Band position percentage
- ✅ RSI values with overbought/oversold alerts
- ✅ Trend indicators (UP/DOWN/FLAT based on MA alignment)
- ✅ Volume ratio analysis
- ✅ Critical level alerts
- ✅ Market summary statistics

**Usage**:
```bash
python levels_dashboard.py
```

**Displays**:
- Critical alerts (testing support/resistance, extreme conditions)
- Market summary (% overbought, oversold, trending)
- Per-bot watchlist breakdowns
- Color-coded status indicators

---

### 3. **Portfolio Dashboard** (`portfolio_dashboard.py`)
**Purpose**: Real-time position monitoring with P&L and performance metrics

**Key Features**:
- ✅ Account summary
- ✅ Position-level P&L tracking
- ✅ Alert system (stop loss, take profit warnings)
- ✅ Performance metrics

**Usage**:
```bash
python portfolio_dashboard.py
```

---

### 4. **Live Dashboard** (`live_dashboard.py`)
**Purpose**: Quick status overview of account and trading activity

**Key Features**:
- ✅ Account overview (portfolio value, buying power, cash)
- ✅ Pending orders summary
- ✅ Active positions with P&L
- ✅ Market status (open/closed)

**Usage**:
```bash
python live_dashboard.py
```

---

### 5. **Enhanced Dashboard** (`dashboard_enhanced.py`)
**Purpose**: Enhanced portfolio view with pending orders integration

**Key Features**:
- ✅ Account summary
- ✅ Open positions tracking
- ✅ Pending orders display
- ✅ Alert configuration
- ✅ Market status indicator

**Usage**:
```bash
python dashboard_enhanced.py
```

---

## 📈 Key Technical Levels Identified

### Support & Resistance
- **Identification**: Local minima/maxima over rolling windows
- **Clustering**: Similar levels grouped within 2% tolerance
- **Display**: Green lines (support), Red lines (resistance)

### Bollinger Bands
- **Calculation**: 20-day SMA ± 2 standard deviations
- **Position**: Percentage from lower to upper band
  - 0-20% = Oversold zone
  - 20-80% = Neutral zone
  - 80-100% = Overbought zone

### Moving Averages
1. **SMA 20** (Short-term trend) - Red dashed line
2. **SMA 50** (Medium-term trend) - Cyan dashed line
3. **SMA 200** (Long-term trend) - Yellow solid line
4. **EMA 9** (Fast response) - Light green dotted line
5. **EMA 21** (Medium response) - Pink dotted line

### Fibonacci Levels
- **Calculation**: From period high to low
- **Levels**: 0%, 23.6%, 38.2%, 50%, 61.8%, 78.6%, 100%
- **Display**: Gold dotted lines with labels

### RSI (Relative Strength Index)
- **Period**: 14 days
- **Overbought**: > 70 (red zone)
- **Oversold**: < 30 (green zone)
- **Neutral**: 30-70

### Volume Analysis
- **Volume Profile**: Price distribution by trading volume
- **POC (Point of Control)**: Price level with highest volume
- **Volume MA**: 20-day moving average
- **Display**: Bar chart with green (up day) / red (down day) coloring

---

## 🎨 Chart Components

### Main Price Chart (Top Panel)
```
Components:
├── Price action (candlestick representation)
├── Moving averages (SMA 20, 50, 200, EMA 9, 21)
├── Bollinger Bands (with shaded area)
├── Support levels (green horizontal lines)
├── Resistance levels (red horizontal lines)
├── Fibonacci levels (gold dotted lines)
├── Point of Control (magenta dashed line)
└── Trading zone (yellow shaded area between nearest S/R)

Info Box:
├── Current price
├── Nearest support
├── Nearest resistance
├── BB position percentage
└── Current RSI
```

### Volume Chart (Middle Panel)
```
Components:
├── Volume bars (green/red by price direction)
└── 20-day volume MA (orange line)
```

### RSI Chart (Bottom Panel)
```
Components:
├── RSI line (purple)
├── Overbought level (70 - red dashed)
├── Oversold level (30 - green dashed)
└── Neutral zone (shaded gray 30-70)
```

---

## 🚦 Alert System

### Critical Level Alerts
1. **Extreme Overbought**: BB position > 90% or RSI > 75
2. **Extreme Oversold**: BB position < 10% or RSI < 25
3. **Testing Support**: Price within 1% of support level
4. **Testing Resistance**: Price within 1% of resistance level
5. **Volume Spike**: Volume > 2x average

### Status Indicators
- 🔴 **Overbought**: BB > 80% or RSI > 70
- 🟢 **Oversold**: BB < 20% or RSI < 30
- 🛡️ **At Support**: Within 2% of support
- 🚧 **At Resistance**: Within 2% of resistance
- ✓ **Neutral**: Normal trading range

### Trend Indicators
- 📈 **UP**: Price > SMA20 > SMA50
- 📉 **DOWN**: Price < SMA20 < SMA50
- ➡️ **FLAT**: Mixed MA alignment

### Volume Indicators
- 🔥 **High Volume**: > 1.5x average
- 📊 **Elevated Volume**: > 1.2x average

---

## 📊 Coverage by Bot

### Trend Rider (10 symbols)
SPY, QQQ, AAPL, MSFT, NVDA, GOOGL, META, AMZN, TSLA, AMD

### Mean Reversion (15 symbols)
SPY, QQQ, IWM, DIA, VOO, AAPL, MSFT, GOOGL, AMZN, META, JPM, BAC, WFC, GS, MS

### Breakout Scalper (10 symbols)
SPY, QQQ, TLT, GLD, SLV, XLE, XLF, XLK, XLV, XLI

### Pairs Trader (8 symbols)
KO, PEP, WMT, TGT, PFE, JNJ, CVX, XOM

### Volatility Momentum (8 symbols)
VXX, UVXY, SPXU, TQQQ, SQQQ, UPRO, TMF, TNA

### Dividend Defensive (8 symbols)
VZ, T, PM, MO, XEL, DUK, SO, D

### Crypto 24/7 (5 symbols)
BTC-USD, ETH-USD, LTC-USD, BCH-USD, DOGE-USD

**Total Coverage**: 55 unique symbols across all asset classes

---

## 🎯 Key Level Summary (Current Market - 2024-12-15)

### Major Indices
| Symbol | Price | Support | Resistance | BB% | RSI | Status |
|--------|-------|---------|------------|-----|-----|--------|
| SPY | $680.73 | $651.85 | $689.70 | 59.9% | 64.8 | At Support |
| QQQ | $610.54 | $610.39 | $611.00 | 45.0% | 55.7 | At Support |
| DIA | $485.17 | $484.17 | $488.00 | 81.6% | 74.8 | Overbought |
| IWM | $251.93 | $251.74 | $252.00 | 69.1% | 68.2 | At Support |

### Tech Leaders
| Symbol | Price | Support | Resistance | BB% | RSI | Status |
|--------|-------|---------|------------|-----|-----|--------|
| AAPL | $274.11 | $274.00 | $275.00 | 39.9% | 46.5 | At Support |
| MSFT | $474.82 | $472.52 | $477.00 | 22.3% | 50.5 | Oversold |
| NVDA | $176.29 | $176.20 | $178.00 | 12.6% | 41.4 | Oversold |
| GOOGL | $308.22 | $305.56 | $311.00 | 46.4% | 39.9 | At Support |
| META | $647.51 | $645.04 | $648.00 | 62.9% | 63.2 | At Support |
| TSLA | $475.31 | $468.00 | $482.00 | 97.0% | 79.0 | **EXTREME OVERBOUGHT** |

### Crypto (24/7 Trading)
| Symbol | Price | Support | Resistance | BB% | RSI | Status |
|--------|-------|---------|------------|-----|-----|--------|
| BTC-USD | $86,001 | $85,382 | $86,446 | -7.7% | 49.3 | **EXTREME OVERSOLD** |
| ETH-USD | $2,921 | $2,890 | $2,976 | 19.5% | 54.6 | Oversold |
| LTC-USD | $77.34 | $77.00 | $78.00 | 0.6% | 49.6 | **EXTREME OVERSOLD** |
| DOGE-USD | $0.13 | $0.13 | $0.13 | -2.2% | 44.8 | **EXTREME OVERSOLD** |

### Notable Conditions
- **Extreme Overbought**: TSLA (97.0% BB, 79.0 RSI), TGT (92.3% BB, 94.0 RSI), SLV (90.4% BB, 82.4 RSI)
- **Extreme Oversold**: BTC-USD (-7.7% BB), TLT (9.0% BB, 27.6 RSI), TMF (8.2% BB, 25.4 RSI), T (8.1% BB, 27.3 RSI)
- **Testing Support**: 43 symbols within 1% of support (widespread market pullback)
- **High Volume**: XEL (1.5x), MO (1.4x), VZ (1.3x)

---

## 🔄 Update Frequency

### Real-Time Dashboards
- Update manually by running the script
- Recommended: Every 5-15 minutes during market hours

### Chart Generation
- Generate daily for position analysis
- Generate on-demand for specific symbol analysis
- Batch generate weekly for full portfolio review

---

## 📁 Output Locations

### Charts
- **Location**: `data/charts/`
- **Format**: PNG (300 DPI, high resolution)
- **Naming**: `{SYMBOL}_key_levels.png`

### Logs
- **Location**: `logs/`
- **Trading logs**: Various bot activity logs

### Data
- **Location**: `data/`
- **Cache**: `data/cache/`
- **Processed**: `data/processed/`

---

## 🛠️ Technical Requirements

### Dependencies
```
matplotlib>=3.5.0    # Chart generation
seaborn>=0.11.0      # Chart styling
yfinance>=0.1.87     # Market data
pandas>=1.5.0        # Data processing
numpy>=1.21.0        # Numerical calculations
colorama             # Terminal colors
```

### Installation
All dependencies already installed in `.venv`

---

## 📚 Usage Examples

### Generate Single Symbol Chart
```bash
python key_levels_chart.py AAPL
```

### Generate All Bot Watchlist Charts
```bash
python key_levels_chart.py
```

### View Live Levels Dashboard
```bash
python levels_dashboard.py
```

### Monitor Portfolio
```bash
python portfolio_dashboard.py
```

### Quick Status Check
```bash
python live_dashboard.py
```

---

## 🎓 Interpretation Guide

### Bollinger Band Position
- **0-10%**: Extreme oversold, potential bounce
- **10-20%**: Oversold zone, watch for reversal
- **20-40%**: Lower neutral, mild bearish
- **40-60%**: True neutral, balanced
- **60-80%**: Upper neutral, mild bullish
- **80-90%**: Overbought zone, potential pullback
- **90-100%**: Extreme overbought, high risk

### RSI Interpretation
- **0-25**: Extreme oversold, strong buy signal
- **25-30**: Oversold, potential reversal
- **30-50**: Bearish bias
- **50-70**: Bullish bias
- **70-75**: Overbought, potential reversal
- **75-100**: Extreme overbought, strong sell signal

### Moving Average Alignment
- **Bullish**: Price > EMA9 > EMA21 > SMA20 > SMA50 > SMA200
- **Bearish**: Price < EMA9 < EMA21 < SMA20 < SMA50 < SMA200
- **Transition**: Mixed alignment, uncertain trend

### Volume Analysis
- **Rising prices + high volume**: Strong uptrend, continuation likely
- **Rising prices + low volume**: Weak rally, reversal risk
- **Falling prices + high volume**: Strong downtrend, continuation likely
- **Falling prices + low volume**: Weak decline, bounce possible

---

## ✅ System Status

✅ **Key Levels Chart Generator**: Operational
✅ **Levels Dashboard**: Operational
✅ **Portfolio Dashboard**: Operational
✅ **Live Dashboard**: Operational
✅ **Enhanced Dashboard**: Operational

**Total Symbols Monitored**: 55
**Chart Coverage**: 100%
**Real-time Data**: ✓ Active
**Alert System**: ✓ Functional

---

## 🎯 Next Steps

1. **Daily Routine**: Run `python levels_dashboard.py` each morning
2. **Position Analysis**: Generate charts for active positions
3. **Entry Planning**: Check levels for watchlist symbols showing signals
4. **Risk Management**: Monitor support levels for stop-loss placement
5. **Target Setting**: Use resistance levels and Fibonacci for profit targets

---

*Last Updated: December 15, 2024*
*System: Stock Trading Bot Squadron*
*Status: Production Ready - 24/7 Crypto + M-F Stocks*
