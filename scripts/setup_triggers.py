#!/usr/bin/env python3
"""
Quick Trigger Setup
Customizes triggers with recommended settings, then starts monitoring
"""

import json
from pathlib import Path

from colorama import Fore, Style, init

init(autoreset=True)

TRIGGERS_FILE = Path("data/triggers.json")
TRIGGERS_FILE.parent.mkdir(exist_ok=True)

print(Fore.CYAN + "=" * 70)
print(Fore.CYAN + f"{'QUICK TRIGGER SETUP':^70}")
print(Fore.CYAN + "=" * 70 + Style.RESET_ALL)

print(f"\n{Fore.YELLOW}Let's customize your trading triggers!{Style.RESET_ALL}\n")

# Initialize triggers
triggers = {
    "stop_loss": {"enabled": True, "percentage": 3.0, "description": "Sell position if it drops 3% from entry"},
    "take_profit": {"enabled": True, "percentage": 6.0, "description": "Sell position if it gains 6% from entry"},
    "trailing_stop": {"enabled": False, "percentage": 2.0, "description": "Trailing stop loss"},
    "price_alerts": {"enabled": True, "alerts": [], "description": "Alert when stock reaches target price"},
    "time_based": {"enabled": True, "start_time": "09:35:00", "stop_time": "15:55:00", "description": "Only trade during specified hours"},
    "volatility_stop": {"enabled": False, "threshold": 5.0, "description": "Stop trading if volatility exceeds threshold"},
    "max_daily_loss": {"enabled": True, "amount": 1000.00, "description": "Stop all trading if daily loss exceeds amount"},
    "max_daily_gain": {"enabled": False, "amount": 2000.00, "description": "Stop trading and lock in profits at target"}
}

# 1. Stop Loss
print(f"{Fore.WHITE}1. Stop Loss Protection{Style.RESET_ALL}")
print(f"   Current: {Fore.YELLOW}3.0%{Style.RESET_ALL}")
print("   Recommendation: 2-5% (tighter for safer, wider for more room)")
try:
    response = input("   Enter stop loss % (or press Enter for 3%): ").strip()
    if response:
        triggers['stop_loss']['percentage'] = float(response)
        print(f"   {Fore.GREEN}✓ Set to {triggers['stop_loss']['percentage']}%{Style.RESET_ALL}")
    else:
        print(f"   {Fore.GREEN}✓ Using default 3%{Style.RESET_ALL}")
except ValueError:
    print(f"   {Fore.YELLOW}Using default 3%{Style.RESET_ALL}")

# 2. Take Profit
print(f"\n{Fore.WHITE}2. Take Profit Target{Style.RESET_ALL}")
print(f"   Current: {Fore.YELLOW}6.0%{Style.RESET_ALL}")
print("   Recommendation: 4-10% (lower for quick gains, higher for bigger wins)")
try:
    response = input("   Enter take profit % (or press Enter for 6%): ").strip()
    if response:
        triggers['take_profit']['percentage'] = float(response)
        print(f"   {Fore.GREEN}✓ Set to {triggers['take_profit']['percentage']}%{Style.RESET_ALL}")
    else:
        print(f"   {Fore.GREEN}✓ Using default 6%{Style.RESET_ALL}")
except ValueError:
    print(f"   {Fore.YELLOW}Using default 6%{Style.RESET_ALL}")

# 3. Max Daily Loss
print(f"\n{Fore.WHITE}3. Max Daily Loss Limit{Style.RESET_ALL}")
print(f"   Current: {Fore.YELLOW}$1,000{Style.RESET_ALL}")
print("   This stops ALL trading if you lose this much in one day")
try:
    response = input("   Enter max daily loss in $ (or press Enter for $1000): ").strip()
    if response:
        triggers['max_daily_loss']['amount'] = float(response)
        print(f"   {Fore.GREEN}✓ Set to ${triggers['max_daily_loss']['amount']:,.2f}{Style.RESET_ALL}")
    else:
        print(f"   {Fore.GREEN}✓ Using default $1,000{Style.RESET_ALL}")
except ValueError:
    print(f"   {Fore.YELLOW}Using default $1,000{Style.RESET_ALL}")

# 4. Max Daily Gain (Optional)
print(f"\n{Fore.WHITE}4. Max Daily Gain Target (Optional){Style.RESET_ALL}")
print("   This locks in profits when you hit your daily target")
response = input("   Enable daily gain target? (yes/no, default: no): ").strip().lower()
if response == 'yes':
    try:
        amount = input("   Enter daily gain target in $ (default: $2000): ").strip()
        if amount:
            triggers['max_daily_gain']['amount'] = float(amount)
        triggers['max_daily_gain']['enabled'] = True
        print(f"   {Fore.GREEN}✓ Enabled at ${triggers['max_daily_gain']['amount']:,.2f}{Style.RESET_ALL}")
    except ValueError:
        triggers['max_daily_gain']['enabled'] = False
        print(f"   {Fore.YELLOW}Disabled{Style.RESET_ALL}")
else:
    triggers['max_daily_gain']['enabled'] = False
    print(f"   {Fore.GREEN}✓ Disabled (will let winners run){Style.RESET_ALL}")

# 5. Trading Hours
print(f"\n{Fore.WHITE}5. Trading Hours{Style.RESET_ALL}")
print(f"   Current: {Fore.YELLOW}9:35 AM - 3:55 PM ET{Style.RESET_ALL}")
print("   (Avoids volatile first/last 5 minutes of market)")
response = input("   Keep these hours? (yes/no, default: yes): ").strip().lower()
if response == 'no':
    start = input("   Enter start time (HH:MM:SS, e.g., 10:00:00): ").strip()
    stop = input("   Enter stop time (HH:MM:SS, e.g., 15:30:00): ").strip()
    if start and stop:
        triggers['time_based']['start_time'] = start
        triggers['time_based']['stop_time'] = stop
        print(f"   {Fore.GREEN}✓ Set to {start} - {stop}{Style.RESET_ALL}")
else:
    print(f"   {Fore.GREEN}✓ Using 9:35 AM - 3:55 PM ET{Style.RESET_ALL}")

# 6. Trailing Stop (Advanced)
print(f"\n{Fore.WHITE}6. Trailing Stop Loss (Advanced){Style.RESET_ALL}")
print("   This moves your stop loss up as the stock price rises")
response = input("   Enable trailing stop? (yes/no, default: no): ").strip().lower()
if response == 'yes':
    try:
        percent = input("   Enter trailing % (default: 2%): ").strip()
        if percent:
            triggers['trailing_stop']['percentage'] = float(percent)
        triggers['trailing_stop']['enabled'] = True
        print(f"   {Fore.GREEN}✓ Enabled at {triggers['trailing_stop']['percentage']}%{Style.RESET_ALL}")
    except ValueError:
        triggers['trailing_stop']['enabled'] = False
        print(f"   {Fore.YELLOW}Disabled{Style.RESET_ALL}")
else:
    print(f"   {Fore.GREEN}✓ Disabled (using fixed stop loss){Style.RESET_ALL}")

# 7. Price Alerts
print(f"\n{Fore.WHITE}7. Price Alerts{Style.RESET_ALL}")
print("   Add alerts for specific stock prices")
response = input("   Add a price alert? (yes/no, default: no): ").strip().lower()

while response == 'yes':
    symbol = input("   Symbol (e.g., AAPL): ").strip().upper()
    if symbol:
        try:
            price = float(input(f"   Target price for {symbol}: ").strip())
            direction = input("   Alert when price goes (above/below): ").strip().lower()

            if direction in ['above', 'below']:
                triggers['price_alerts']['alerts'].append({
                    'symbol': symbol,
                    'target_price': price,
                    'direction': direction
                })
                print(f"   {Fore.GREEN}✓ Alert added: {symbol} @ ${price} ({direction}){Style.RESET_ALL}")
            else:
                print(f"   {Fore.RED}Invalid direction{Style.RESET_ALL}")
        except ValueError:
            print(f"   {Fore.RED}Invalid price{Style.RESET_ALL}")

    response = input("   Add another alert? (yes/no): ").strip().lower()

# Save configuration
with open(TRIGGERS_FILE, 'w') as f:
    json.dump(triggers, f, indent=2)

# Display summary
print(f"\n{Fore.CYAN}{'=' * 70}")
print(f"{'TRIGGER CONFIGURATION SUMMARY':^70}")
print(f"{'=' * 70}{Style.RESET_ALL}\n")

print(f"{Fore.GREEN}✅ Stop Loss:{Style.RESET_ALL} {triggers['stop_loss']['percentage']}%")
print(f"{Fore.GREEN}✅ Take Profit:{Style.RESET_ALL} {triggers['take_profit']['percentage']}%")
print(f"{Fore.GREEN}✅ Max Daily Loss:{Style.RESET_ALL} ${triggers['max_daily_loss']['amount']:,.2f}")

if triggers['max_daily_gain']['enabled']:
    print(f"{Fore.GREEN}✅ Max Daily Gain:{Style.RESET_ALL} ${triggers['max_daily_gain']['amount']:,.2f}")
else:
    print(f"{Fore.YELLOW}⊘  Max Daily Gain:{Style.RESET_ALL} Disabled")

print(f"{Fore.GREEN}✅ Trading Hours:{Style.RESET_ALL} {triggers['time_based']['start_time']} - {triggers['time_based']['stop_time']}")

if triggers['trailing_stop']['enabled']:
    print(f"{Fore.GREEN}✅ Trailing Stop:{Style.RESET_ALL} {triggers['trailing_stop']['percentage']}%")

if triggers['price_alerts']['alerts']:
    print(f"{Fore.GREEN}✅ Price Alerts:{Style.RESET_ALL} {len(triggers['price_alerts']['alerts'])} alert(s)")
    for alert in triggers['price_alerts']['alerts']:
        print(f"   • {alert['symbol']}: ${alert['target_price']} ({alert['direction']})")

print(f"\n{Fore.GREEN}✓ Configuration saved to {TRIGGERS_FILE}{Style.RESET_ALL}")

print(f"\n{Fore.CYAN}{'=' * 70}")
print(f"{'READY TO START MONITORING':^70}")
print(f"{'=' * 70}{Style.RESET_ALL}\n")

response = input(f"{Fore.YELLOW}Start trigger monitoring now? (yes/no): {Style.RESET_ALL}").strip().lower()

if response == 'yes':
    print(f"\n{Fore.GREEN}Starting trigger monitoring system...{Style.RESET_ALL}\n")

    import os
    import sys

    # Start monitoring
    os.system(f"{sys.executable} trigger_system.py")
else:
    print(f"\n{Fore.CYAN}To start monitoring later, run:{Style.RESET_ALL}")
    print(f"{Fore.WHITE}python trigger_system.py{Style.RESET_ALL}\n")
