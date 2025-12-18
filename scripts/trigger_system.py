#!/usr/bin/env python3
"""
Trading Triggers - Automated Start/Stop System
Monitors positions and executes actions based on configurable triggers
"""

import json
import os
import time as time_module
from datetime import datetime, time
from pathlib import Path

import yfinance as yf
from colorama import Back, Fore, Style, init
from dotenv import load_dotenv

init(autoreset=True)
load_dotenv()

from alpaca.trading.client import TradingClient
from alpaca.trading.enums import OrderSide, TimeInForce
from alpaca.trading.requests import MarketOrderRequest

# Initialize client
api_key = os.getenv("ALPACA_PAPER_API_KEY")
api_secret = os.getenv("ALPACA_PAPER_API_SECRET")
trading_client = TradingClient(api_key, api_secret, paper=True)

# Triggers configuration file
TRIGGERS_FILE = Path("data/triggers.json")
TRIGGERS_FILE.parent.mkdir(exist_ok=True)

# Default trigger configurations
DEFAULT_TRIGGERS = {
    "stop_loss": {
        "enabled": True,
        "percentage": 3.0,  # 3% loss
        "description": "Sell position if it drops 3% from entry"
    },
    "take_profit": {
        "enabled": True,
        "percentage": 6.0,  # 6% gain
        "description": "Sell position if it gains 6% from entry"
    },
    "trailing_stop": {
        "enabled": False,
        "percentage": 2.0,  # 2% trailing
        "description": "Trailing stop loss that moves up with price"
    },
    "price_alerts": {
        "enabled": True,
        "alerts": [],  # List of {symbol, target_price, direction}
        "description": "Alert when stock reaches target price"
    },
    "time_based": {
        "enabled": True,
        "start_time": "09:35:00",  # 5 min after market open
        "stop_time": "15:55:00",   # 5 min before market close
        "description": "Only trade during specified hours"
    },
    "volatility_stop": {
        "enabled": False,
        "threshold": 5.0,  # 5% move in 5 minutes
        "description": "Stop trading if volatility exceeds threshold"
    },
    "max_daily_loss": {
        "enabled": True,
        "amount": 1000.00,  # $1000 max daily loss
        "description": "Stop all trading if daily loss exceeds amount"
    },
    "max_daily_gain": {
        "enabled": False,
        "amount": 2000.00,  # $2000 max daily gain
        "description": "Stop trading and lock in profits at target"
    }
}

def load_triggers():
    """Load trigger configuration"""
    if TRIGGERS_FILE.exists():
        with open(TRIGGERS_FILE) as f:
            return json.load(f)
    return DEFAULT_TRIGGERS.copy()

def save_triggers(triggers):
    """Save trigger configuration"""
    with open(TRIGGERS_FILE, 'w') as f:
        json.dump(triggers, f, indent=2)

def check_stop_loss_trigger(position, triggers):
    """Check if stop loss should trigger"""
    if not triggers['stop_loss']['enabled']:
        return False

    pl_pct = float(position.unrealized_plpc) * 100
    threshold = -triggers['stop_loss']['percentage']

    if pl_pct <= threshold:
        return True, f"Stop loss triggered at {pl_pct:.2f}% (threshold: {threshold}%)"

    return False, None

def check_take_profit_trigger(position, triggers):
    """Check if take profit should trigger"""
    if not triggers['take_profit']['enabled']:
        return False

    pl_pct = float(position.unrealized_plpc) * 100
    threshold = triggers['take_profit']['percentage']

    if pl_pct >= threshold:
        return True, f"Take profit triggered at {pl_pct:.2f}% (threshold: {threshold}%)"

    return False, None

def check_time_based_trigger(triggers):
    """Check if trading should be active based on time"""
    if not triggers['time_based']['enabled']:
        return True, None

    now = datetime.now().time()
    start_time = datetime.strptime(triggers['time_based']['start_time'], '%H:%M:%S').time()
    stop_time = datetime.strptime(triggers['time_based']['stop_time'], '%H:%M:%S').time()

    if now < start_time:
        return False, f"Trading not started yet (starts at {start_time})"

    if now > stop_time:
        return False, f"Trading stopped for the day (stopped at {stop_time})"

    return True, None

def check_daily_loss_trigger(account, triggers):
    """Check if max daily loss exceeded"""
    if not triggers['max_daily_loss']['enabled']:
        return False, None

    day_pl = float(account.equity) - float(account.last_equity)
    threshold = -triggers['max_daily_loss']['amount']

    if day_pl <= threshold:
        return True, f"Max daily loss exceeded: ${day_pl:.2f} (limit: ${threshold:.2f})"

    return False, None

def check_daily_gain_trigger(account, triggers):
    """Check if max daily gain reached"""
    if not triggers['max_daily_gain']['enabled']:
        return False, None

    day_pl = float(account.equity) - float(account.last_equity)
    threshold = triggers['max_daily_gain']['amount']

    if day_pl >= threshold:
        return True, f"Daily gain target reached: ${day_pl:.2f} (target: ${threshold:.2f})"

    return False, None

def check_price_alerts(triggers):
    """Check price alerts"""
    if not triggers['price_alerts']['enabled'] or not triggers['price_alerts']['alerts']:
        return []

    triggered_alerts = []

    for alert in triggers['price_alerts']['alerts']:
        try:
            ticker = yf.Ticker(alert['symbol'])
            current_price = ticker.history(period="1d")['Close'].iloc[-1]
            target_price = alert['target_price']
            direction = alert['direction']  # 'above' or 'below'

            if direction == 'above' and current_price >= target_price:
                triggered_alerts.append({
                    'symbol': alert['symbol'],
                    'message': f"{alert['symbol']} reached ${current_price:.2f} (target: ${target_price:.2f} above)",
                    'current_price': current_price
                })
            elif direction == 'below' and current_price <= target_price:
                triggered_alerts.append({
                    'symbol': alert['symbol'],
                    'message': f"{alert['symbol']} reached ${current_price:.2f} (target: ${target_price:.2f} below)",
                    'current_price': current_price
                })
        except Exception as e:
            print(f"Error checking alert for {alert['symbol']}: {e}")

    return triggered_alerts

def execute_sell_position(position, reason):
    """Execute sell order for a position"""
    try:
        order = MarketOrderRequest(
            symbol=position.symbol,
            qty=position.qty,
            side=OrderSide.SELL,
            time_in_force=TimeInForce.DAY
        )

        result = trading_client.submit_order(order)

        print(f"{Fore.GREEN}✓ SELL order executed for {position.symbol}{Style.RESET_ALL}")
        print(f"  Reason: {reason}")
        print(f"  Qty: {position.qty} shares")
        print(f"  Order ID: {result.id}")

        return True
    except Exception as e:
        print(f"{Fore.RED}✗ Failed to execute SELL order for {position.symbol}: {e}{Style.RESET_ALL}")
        return False

def monitor_triggers(duration_seconds=None, check_interval=10):
    """Monitor all triggers and execute actions"""

    print(Fore.CYAN + "=" * 90)
    print(Fore.CYAN + f"{'TRIGGER MONITORING SYSTEM':^90}")
    print(Fore.CYAN + f"{'Automated Start/Stop Trading':^90}")
    print(Fore.CYAN + f"{datetime.now().strftime('%Y-%m-%d %H:%M:%S'):^90}")
    print(Fore.CYAN + "=" * 90 + Style.RESET_ALL)

    # Load triggers
    triggers = load_triggers()

    # Display active triggers
    print(f"\n{Fore.WHITE + Back.BLUE} ACTIVE TRIGGERS {Style.RESET_ALL}")
    print("-" * 90)
    for trigger_name, config in triggers.items():
        if isinstance(config, dict) and config.get('enabled'):
            icon = "🟢" if config['enabled'] else "🔴"
            print(f"{icon} {trigger_name.replace('_', ' ').title()}: {config.get('description', 'N/A')}")
    print("-" * 90)

    iteration = 0
    start_time = time_module.time()
    trading_stopped = False

    try:
        while True:
            if duration_seconds and (time_module.time() - start_time) >= duration_seconds:
                print(f"\n{Fore.YELLOW}Monitoring duration completed{Style.RESET_ALL}")
                break

            iteration += 1

            print(f"\n{Fore.CYAN}{'=' * 90}")
            print(f"Iteration #{iteration} - {datetime.now().strftime('%H:%M:%S')}")
            print(f"{'=' * 90}{Style.RESET_ALL}")

            # Get account and positions
            account = trading_client.get_account()
            positions = trading_client.get_all_positions()

            # Check time-based trigger
            time_ok, time_msg = check_time_based_trigger(triggers)
            if not time_ok:
                print(f"{Fore.YELLOW}⏰ {time_msg}{Style.RESET_ALL}")
                trading_stopped = True
            else:
                trading_stopped = False

            # Check daily loss trigger
            loss_triggered, loss_msg = check_daily_loss_trigger(account, triggers)
            if loss_triggered:
                print(f"{Fore.RED}🛑 {loss_msg}{Style.RESET_ALL}")
                print(f"{Fore.RED}   All trading stopped for the day!{Style.RESET_ALL}")
                trading_stopped = True

            # Check daily gain trigger
            gain_triggered, gain_msg = check_daily_gain_trigger(account, triggers)
            if gain_triggered:
                print(f"{Fore.GREEN}🎯 {gain_msg}{Style.RESET_ALL}")
                print(f"{Fore.GREEN}   Locking in profits - stopping trading!{Style.RESET_ALL}")
                trading_stopped = True

            # Show account status
            day_pl = float(account.equity) - float(account.last_equity)
            day_pl_color = Fore.GREEN if day_pl >= 0 else Fore.RED

            print(f"\n💰 Account: Portfolio ${float(account.portfolio_value):,.2f} | "
                  f"Day P&L: {day_pl_color}${day_pl:+,.2f}{Style.RESET_ALL}")

            # Check position triggers
            if positions and not trading_stopped:
                print(f"\n📊 Checking {len(positions)} position(s)...")

                for position in positions:
                    pl_pct = float(position.unrealized_plpc) * 100
                    pl_color = Fore.GREEN if pl_pct >= 0 else Fore.RED

                    print(f"\n   {position.symbol}: {position.qty} shares @ ${float(position.current_price):.2f} "
                          f"({pl_color}{pl_pct:+.2f}%{Style.RESET_ALL})")

                    # Check stop loss
                    stop_loss, stop_msg = check_stop_loss_trigger(position, triggers)
                    if stop_loss:
                        print(f"   {Fore.RED}🔴 {stop_msg}{Style.RESET_ALL}")
                        execute_sell_position(position, stop_msg)
                        continue

                    # Check take profit
                    take_profit, profit_msg = check_take_profit_trigger(position, triggers)
                    if take_profit:
                        print(f"   {Fore.GREEN}🟢 {profit_msg}{Style.RESET_ALL}")
                        execute_sell_position(position, profit_msg)
                        continue

                    print("   ✓ No triggers")
            elif positions and trading_stopped:
                print(f"\n{Fore.YELLOW}📊 {len(positions)} position(s) held - monitoring paused{Style.RESET_ALL}")
            else:
                print(f"\n{Fore.YELLOW}📊 No open positions to monitor{Style.RESET_ALL}")

            # Check price alerts
            price_alerts = check_price_alerts(triggers)
            if price_alerts:
                print(f"\n{Fore.YELLOW}🔔 PRICE ALERTS:{Style.RESET_ALL}")
                for alert in price_alerts:
                    print(f"   {alert['message']}")

            # Next update
            print(f"\n{Fore.CYAN}Next check in {check_interval} seconds... (Press Ctrl+C to stop){Style.RESET_ALL}")
            time_module.sleep(check_interval)

    except KeyboardInterrupt:
        print(f"\n\n{Fore.CYAN}{'=' * 90}")
        print(f"{'TRIGGER MONITORING STOPPED':^90}")
        print(f"{'=' * 90}{Style.RESET_ALL}\n")

        # Final summary
        account = trading_client.get_account()
        positions = trading_client.get_all_positions()

        print("Final Status:")
        print(f"  Portfolio Value: ${float(account.portfolio_value):,.2f}")
        print(f"  Open Positions: {len(positions)}")
        print(f"  Total Iterations: {iteration}\n")

def configure_triggers_interactive():
    """Interactive trigger configuration"""
    triggers = load_triggers()

    print(Fore.CYAN + "=" * 90)
    print(Fore.CYAN + f"{'TRIGGER CONFIGURATION':^90}")
    print(Fore.CYAN + "=" * 90 + Style.RESET_ALL)

    print(f"\n{Fore.YELLOW}Current Trigger Settings:{Style.RESET_ALL}\n")

    for i, (name, config) in enumerate(triggers.items(), 1):
        if isinstance(config, dict):
            status = f"{Fore.GREEN}ON" if config.get('enabled') else f"{Fore.RED}OFF"
            print(f"{i}. {name.replace('_', ' ').title()}: {status}{Style.RESET_ALL}")
            print(f"   {config.get('description', 'N/A')}")

            if 'percentage' in config:
                print(f"   Threshold: {config['percentage']}%")
            if 'amount' in config:
                print(f"   Amount: ${config['amount']:,.2f}")
            print()

    print(f"\n{Fore.GREEN}✓ Configuration saved to {TRIGGERS_FILE}{Style.RESET_ALL}")
    print(f"\n{Fore.CYAN}To modify triggers, edit: {TRIGGERS_FILE}{Style.RESET_ALL}\n")

    save_triggers(triggers)

if __name__ == "__main__":
    import sys

    if len(sys.argv) > 1 and sys.argv[1] == "config":
        configure_triggers_interactive()
    else:
        print(f"\n{Fore.YELLOW}Starting trigger monitor...{Style.RESET_ALL}")
        print(f"{Fore.YELLOW}Run 'python trigger_system.py config' to configure triggers{Style.RESET_ALL}\n")
        time_module.sleep(2)
        monitor_triggers()
