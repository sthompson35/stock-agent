#!/usr/bin/env python3
"""
Trigger Control Panel
Easy interface to enable/disable and configure triggers
"""

import json
from pathlib import Path

from colorama import Fore, Style, init

init(autoreset=True)

TRIGGERS_FILE = Path("data/triggers.json")

def display_menu():
    """Display main menu"""
    print(Fore.CYAN + "\n" + "=" * 70)
    print(Fore.CYAN + f"{'TRIGGER CONTROL PANEL':^70}")
    print(Fore.CYAN + "=" * 70 + Style.RESET_ALL)
    print("\n1. View Current Triggers")
    print("2. Enable/Disable Stop Loss (3% default)")
    print("3. Enable/Disable Take Profit (6% default)")
    print("4. Set Max Daily Loss Limit")
    print("5. Set Max Daily Gain Target")
    print("6. Configure Trading Hours")
    print("7. Add Price Alert")
    print("8. Reset to Defaults")
    print("9. Start Monitoring")
    print("0. Exit")
    print("-" * 70)

def load_triggers():
    """Load trigger configuration"""
    if TRIGGERS_FILE.exists():
        with open(TRIGGERS_FILE) as f:
            return json.load(f)

    # Return defaults if file doesn't exist
    return {
        "stop_loss": {"enabled": True, "percentage": 3.0, "description": "Sell position if it drops 3% from entry"},
        "take_profit": {"enabled": True, "percentage": 6.0, "description": "Sell position if it gains 6% from entry"},
        "trailing_stop": {"enabled": False, "percentage": 2.0, "description": "Trailing stop loss"},
        "price_alerts": {"enabled": True, "alerts": [], "description": "Alert when stock reaches target price"},
        "time_based": {"enabled": True, "start_time": "09:35:00", "stop_time": "15:55:00", "description": "Only trade during specified hours"},
        "volatility_stop": {"enabled": False, "threshold": 5.0, "description": "Stop trading if volatility exceeds threshold"},
        "max_daily_loss": {"enabled": True, "amount": 1000.00, "description": "Stop all trading if daily loss exceeds amount"},
        "max_daily_gain": {"enabled": False, "amount": 2000.00, "description": "Stop trading and lock in profits at target"}
    }

def save_triggers(triggers):
    """Save trigger configuration"""
    TRIGGERS_FILE.parent.mkdir(exist_ok=True)
    with open(TRIGGERS_FILE, 'w') as f:
        json.dump(triggers, f, indent=2)
    print(f"\n{Fore.GREEN}✓ Configuration saved!{Style.RESET_ALL}")

def view_triggers(triggers):
    """Display current trigger configuration"""
    print(f"\n{Fore.CYAN}{'=' * 70}")
    print(f"{'CURRENT TRIGGER CONFIGURATION':^70}")
    print(f"{'=' * 70}{Style.RESET_ALL}\n")

    for name, config in triggers.items():
        if isinstance(config, dict):
            status_icon = "🟢" if config.get('enabled') else "🔴"
            status_text = f"{Fore.GREEN}ENABLED" if config.get('enabled') else f"{Fore.RED}DISABLED"

            print(f"{status_icon} {name.replace('_', ' ').title()}: {status_text}{Style.RESET_ALL}")
            print(f"   {config.get('description', '')}")

            if 'percentage' in config:
                print(f"   Threshold: {Fore.YELLOW}{config['percentage']}%{Style.RESET_ALL}")
            if 'amount' in config:
                print(f"   Amount: {Fore.YELLOW}${config['amount']:,.2f}{Style.RESET_ALL}")
            if name == 'time_based':
                print(f"   Hours: {Fore.YELLOW}{config['start_time']} - {config['stop_time']}{Style.RESET_ALL}")
            if name == 'price_alerts' and config.get('alerts'):
                print(f"   Active Alerts: {len(config['alerts'])}")
                for alert in config['alerts']:
                    print(f"     • {alert['symbol']}: ${alert['target_price']} ({alert['direction']})")
            print()

def toggle_stop_loss(triggers):
    """Toggle stop loss trigger"""
    current = triggers['stop_loss']['enabled']
    triggers['stop_loss']['enabled'] = not current

    if triggers['stop_loss']['enabled']:
        try:
            percent = float(input(f"\nEnter stop loss percentage (current: {triggers['stop_loss']['percentage']}%): ") or triggers['stop_loss']['percentage'])
            triggers['stop_loss']['percentage'] = percent
        except ValueError:
            print(f"{Fore.YELLOW}Using default: {triggers['stop_loss']['percentage']}%{Style.RESET_ALL}")

    status = "enabled" if triggers['stop_loss']['enabled'] else "disabled"
    print(f"\n{Fore.GREEN}✓ Stop Loss {status} at {triggers['stop_loss']['percentage']}%{Style.RESET_ALL}")
    return triggers

def toggle_take_profit(triggers):
    """Toggle take profit trigger"""
    current = triggers['take_profit']['enabled']
    triggers['take_profit']['enabled'] = not current

    if triggers['take_profit']['enabled']:
        try:
            percent = float(input(f"\nEnter take profit percentage (current: {triggers['take_profit']['percentage']}%): ") or triggers['take_profit']['percentage'])
            triggers['take_profit']['percentage'] = percent
        except ValueError:
            print(f"{Fore.YELLOW}Using default: {triggers['take_profit']['percentage']}%{Style.RESET_ALL}")

    status = "enabled" if triggers['take_profit']['enabled'] else "disabled"
    print(f"\n{Fore.GREEN}✓ Take Profit {status} at {triggers['take_profit']['percentage']}%{Style.RESET_ALL}")
    return triggers

def set_max_daily_loss(triggers):
    """Set max daily loss"""
    triggers['max_daily_loss']['enabled'] = True

    try:
        amount = float(input(f"\nEnter max daily loss amount in $ (current: ${triggers['max_daily_loss']['amount']}): ") or triggers['max_daily_loss']['amount'])
        triggers['max_daily_loss']['amount'] = amount
        print(f"\n{Fore.GREEN}✓ Max daily loss set to ${amount:,.2f}{Style.RESET_ALL}")
    except ValueError:
        print(f"{Fore.RED}Invalid amount{Style.RESET_ALL}")

    return triggers

def set_max_daily_gain(triggers):
    """Set max daily gain target"""
    triggers['max_daily_gain']['enabled'] = True

    try:
        amount = float(input(f"\nEnter daily gain target in $ (current: ${triggers['max_daily_gain']['amount']}): ") or triggers['max_daily_gain']['amount'])
        triggers['max_daily_gain']['amount'] = amount
        print(f"\n{Fore.GREEN}✓ Daily gain target set to ${amount:,.2f}{Style.RESET_ALL}")
    except ValueError:
        print(f"{Fore.RED}Invalid amount{Style.RESET_ALL}")

    return triggers

def configure_trading_hours(triggers):
    """Configure trading hours"""
    print(f"\nCurrent trading hours: {triggers['time_based']['start_time']} - {triggers['time_based']['stop_time']}")

    start = input("Enter start time (HH:MM:SS) or press Enter to keep current: ").strip()
    if start:
        triggers['time_based']['start_time'] = start

    stop = input("Enter stop time (HH:MM:SS) or press Enter to keep current: ").strip()
    if stop:
        triggers['time_based']['stop_time'] = stop

    triggers['time_based']['enabled'] = True
    print(f"\n{Fore.GREEN}✓ Trading hours set to {triggers['time_based']['start_time']} - {triggers['time_based']['stop_time']}{Style.RESET_ALL}")

    return triggers

def add_price_alert(triggers):
    """Add price alert"""
    print(f"\n{Fore.CYAN}Add Price Alert{Style.RESET_ALL}")

    symbol = input("Enter symbol (e.g., AAPL): ").strip().upper()
    if not symbol:
        print(f"{Fore.RED}Symbol required{Style.RESET_ALL}")
        return triggers

    try:
        target_price = float(input("Enter target price: "))
    except ValueError:
        print(f"{Fore.RED}Invalid price{Style.RESET_ALL}")
        return triggers

    direction = input("Alert when price goes (above/below): ").strip().lower()
    if direction not in ['above', 'below']:
        print(f"{Fore.RED}Invalid direction{Style.RESET_ALL}")
        return triggers

    if 'alerts' not in triggers['price_alerts']:
        triggers['price_alerts']['alerts'] = []

    triggers['price_alerts']['alerts'].append({
        'symbol': symbol,
        'target_price': target_price,
        'direction': direction
    })
    triggers['price_alerts']['enabled'] = True

    print(f"\n{Fore.GREEN}✓ Alert added: {symbol} @ ${target_price} ({direction}){Style.RESET_ALL}")

    return triggers

def reset_to_defaults(triggers):
    """Reset all triggers to defaults"""
    confirm = input(f"\n{Fore.YELLOW}Reset all triggers to defaults? (yes/no): {Style.RESET_ALL}").strip().lower()

    if confirm == 'yes':
        triggers = load_triggers()  # This will return defaults
        triggers['price_alerts']['alerts'] = []  # Clear any alerts
        print(f"\n{Fore.GREEN}✓ Triggers reset to defaults{Style.RESET_ALL}")

    return triggers

def main():
    """Main control panel loop"""
    triggers = load_triggers()

    while True:
        display_menu()

        try:
            choice = input(f"\n{Fore.CYAN}Select option: {Style.RESET_ALL}").strip()

            if choice == '1':
                view_triggers(triggers)
            elif choice == '2':
                triggers = toggle_stop_loss(triggers)
                save_triggers(triggers)
            elif choice == '3':
                triggers = toggle_take_profit(triggers)
                save_triggers(triggers)
            elif choice == '4':
                triggers = set_max_daily_loss(triggers)
                save_triggers(triggers)
            elif choice == '5':
                triggers = set_max_daily_gain(triggers)
                save_triggers(triggers)
            elif choice == '6':
                triggers = configure_trading_hours(triggers)
                save_triggers(triggers)
            elif choice == '7':
                triggers = add_price_alert(triggers)
                save_triggers(triggers)
            elif choice == '8':
                triggers = reset_to_defaults(triggers)
                save_triggers(triggers)
            elif choice == '9':
                print(f"\n{Fore.GREEN}Starting trigger monitoring...{Style.RESET_ALL}")
                print(f"{Fore.YELLOW}Run: python trigger_system.py{Style.RESET_ALL}\n")
                break
            elif choice == '0':
                print(f"\n{Fore.GREEN}Goodbye!{Style.RESET_ALL}\n")
                break
            else:
                print(f"\n{Fore.RED}Invalid option{Style.RESET_ALL}")

            input(f"\n{Fore.CYAN}Press Enter to continue...{Style.RESET_ALL}")

        except KeyboardInterrupt:
            print(f"\n\n{Fore.GREEN}Goodbye!{Style.RESET_ALL}\n")
            break

if __name__ == "__main__":
    main()
