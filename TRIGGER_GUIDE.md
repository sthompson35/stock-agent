# 🎯 Trigger System - Quick Start Guide

## Overview
The Trigger System provides automated start/stop controls for your trading activities. It monitors positions and executes actions based on configurable rules.

## 🚀 Quick Start

### 1. Configure Triggers
```bash
python trigger_control.py
```

This opens an interactive menu where you can:
- View current trigger settings
- Enable/disable stop loss and take profit
- Set daily loss/gain limits
- Configure trading hours
- Add price alerts

### 2. Start Monitoring
```bash
python trigger_system.py
```

This starts the trigger monitoring system that will:
- Check positions every 10 seconds
- Execute sell orders when triggers hit
- Send alerts for price targets
- Stop trading based on time/loss limits

## 📊 Available Triggers

### 🔴 Stop Loss (Default: 3%)
**Status: ENABLED**
- Automatically sells a position if it drops 3% from entry
- Protects against large losses
- Example: Buy AAPL at $100, auto-sells at $97

### 🟢 Take Profit (Default: 6%)
**Status: ENABLED**
- Automatically sells a position when it gains 6%
- Locks in profits
- Example: Buy AAPL at $100, auto-sells at $106

### 💰 Max Daily Loss (Default: $1,000)
**Status: ENABLED**
- Stops ALL trading if daily losses exceed $1,000
- Prevents revenge trading
- Resets daily

### 🎯 Max Daily Gain (Default: $2,000)
**Status: DISABLED**
- Stops trading when daily gains reach target
- Locks in good days
- Optional - enable in control panel

### ⏰ Time-Based Trading (Default: 9:35 AM - 3:55 PM ET)
**Status: ENABLED**
- Only trades during specified hours
- Avoids volatile market open/close
- Customizable hours

### 🔔 Price Alerts
**Status: ENABLED**
- Get notified when stocks reach target prices
- Set alerts for any symbol
- Direction: above or below

### 📈 Trailing Stop (Default: 2%)
**Status: DISABLED**
- Moves stop loss up as price increases
- Protects gains while allowing upside
- Advanced feature

### 🌪️ Volatility Stop (Default: 5%)
**Status: DISABLED**
- Stops trading if volatility exceeds threshold
- Protects during market chaos
- Advanced feature

## 🎮 Control Panel Options

### Option 1: View Current Triggers
Shows all trigger configurations with current status

### Option 2: Enable/Disable Stop Loss
Toggle stop loss on/off and set percentage threshold

### Option 3: Enable/Disable Take Profit
Toggle take profit on/off and set percentage target

### Option 4: Set Max Daily Loss Limit
Configure maximum acceptable daily loss in dollars

### Option 5: Set Max Daily Gain Target
Set daily profit target to lock in gains

### Option 6: Configure Trading Hours
Set custom start and stop times for trading

### Option 7: Add Price Alert
Create alerts for specific price levels on any stock

### Option 8: Reset to Defaults
Reset all triggers to recommended default values

### Option 9: Start Monitoring
Launch the trigger monitoring system

## 💡 Example Workflows

### Conservative Trading (Protect Capital)
```
1. Stop Loss: 2% (tighter)
2. Take Profit: 4% (quicker)
3. Max Daily Loss: $500
4. Trading Hours: 10:00 AM - 3:00 PM
```

### Aggressive Trading (Let Winners Run)
```
1. Stop Loss: 5% (wider)
2. Take Profit: 10% (higher)
3. Trailing Stop: ENABLED at 3%
4. Max Daily Loss: $2,000
```

### Day Trading Setup
```
1. Stop Loss: 1% (very tight)
2. Take Profit: 2% (quick scalps)
3. Max Daily Loss: $300
4. Max Daily Gain: $600
5. Trading Hours: 9:35 AM - 3:55 PM
```

## 📈 Current Default Configuration

✅ **Stop Loss**: 3% - Sells if position drops 3%
✅ **Take Profit**: 6% - Sells if position gains 6%
✅ **Max Daily Loss**: $1,000 - Stops trading at -$1,000/day
✅ **Trading Hours**: 9:35 AM - 3:55 PM ET
✅ **Price Alerts**: Enabled

❌ **Max Daily Gain**: Disabled
❌ **Trailing Stop**: Disabled
❌ **Volatility Stop**: Disabled

## 🔧 Files Created

- `trigger_system.py` - Main monitoring system
- `trigger_control.py` - Configuration interface
- `data/triggers.json` - Saved trigger configuration

## ⚡ Real-World Example

**Scenario**: You bought AAPL at $274.11 (3 shares)

**With Triggers Active**:
- If AAPL drops to $265.89 (-3%) → Auto-sells 3 shares
- If AAPL rises to $290.56 (+6%) → Auto-sells 3 shares
- At 3:55 PM → Stops monitoring until next day
- If daily loss hits $1,000 → Stops all trading

**Without Triggers**:
- Manual monitoring required
- Risk of emotional decisions
- Could miss optimal exit points

## 🚨 Important Notes

1. **Triggers run independently** - Start monitoring in separate terminal
2. **Market hours only** - Triggers check during trading hours
3. **Paper trading** - Safe to experiment with settings
4. **Persistent config** - Settings saved to `data/triggers.json`
5. **Real-time monitoring** - Checks every 10 seconds

## 🎯 Next Steps

1. ✅ Configure your triggers in control panel
2. ✅ Start the monitoring system
3. ✅ Let it run while you have positions
4. ✅ Check logs to see triggered actions
5. ✅ Adjust settings based on results

---

**Your triggers are now protecting your capital! 🛡️**
