#!/usr/bin/env python3
"""
Portfolio Dashboard - Real-time monitoring with alerts
Tracks all positions with P&L, alerts, and performance metrics
"""

import os
import time
from datetime import datetime

import yfinance as yf
from colorama import Back, Fore, Style, init
from dotenv import load_dotenv

# Initialize colorama for Windows
init(autoreset=True)

load_dotenv()

from alpaca.data.historical import StockHistoricalDataClient
from alpaca.trading.client import TradingClient

# Initialize clients
api_key = os.getenv("ALPACA_PAPER_API_KEY")
api_secret = os.getenv("ALPACA_PAPER_API_SECRET")
trading_client = TradingClient(api_key, api_secret, paper=True)
data_client = StockHistoricalDataClient(api_key, api_secret)

# Alert Configuration
ALERT_CONFIG = {
    'stop_loss_pct': 0.03,      # 3% stop loss
    'take_profit_pct': 0.06,    # 6% take profit
    'warning_loss_pct': 0.02,   # 2% warning
    'warning_gain_pct': 0.04,   # 4% warning
}

# Track alerts to avoid duplicates
alerts_triggered = set()

def clear_screen():
    """Clear terminal screen"""
    os.system('cls' if os.name == 'nt' else 'clear')

def print_header():
    """Print dashboard header"""
    now = datetime.now().strftime('%Y-%m-%d %H:%M:%S')
    print(Fore.CYAN + "=" * 90)
    print(Fore.CYAN + f"{'PORTFOLIO DASHBOARD':^90}")
    print(Fore.CYAN + f"{'Real-Time Monitoring with Alerts':^90}")
    print(Fore.CYAN + f"{now:^90}")
    print(Fore.CYAN + "=" * 90 + Style.RESET_ALL)

def get_account_summary():
    """Get account information"""
    account = trading_client.get_account()
    return {
        'equity': float(account.equity),
        'cash': float(account.cash),
        'buying_power': float(account.buying_power),
        'portfolio_value': float(account.portfolio_value),
        'last_equity': float(account.last_equity),
        'day_pl': float(account.equity) - float(account.last_equity),
        'day_pl_pct': ((float(account.equity) - float(account.last_equity)) / float(account.last_equity) * 100) if float(account.last_equity) > 0 else 0
    }

def get_positions_data():
    """Get all positions with current data"""
    positions = trading_client.get_all_positions()

    positions_data = []
    for pos in positions:
        current_price = float(pos.current_price)
        avg_entry = float(pos.avg_entry_price)
        qty = float(pos.qty)
        market_value = float(pos.market_value)
        unrealized_pl = float(pos.unrealized_pl)
        unrealized_plpc = float(pos.unrealized_plpc)

        # Get additional data from yfinance
        try:
            ticker = yf.Ticker(pos.symbol)
            hist = ticker.history(period="1d")
            if not hist.empty:
                day_open = hist['Open'].iloc[0]
                day_change = ((current_price - day_open) / day_open * 100)
            else:
                day_change = 0
        except:
            day_change = 0

        positions_data.append({
            'symbol': pos.symbol,
            'qty': qty,
            'avg_entry': avg_entry,
            'current_price': current_price,
            'market_value': market_value,
            'unrealized_pl': unrealized_pl,
            'unrealized_plpc': unrealized_plpc,
            'day_change': day_change,
            'cost_basis': qty * avg_entry
        })

    return positions_data

def check_alerts(positions_data):
    """Check for alert conditions and display warnings"""
    alerts = []

    for pos in positions_data:
        symbol = pos['symbol']
        pl_pct = pos['unrealized_plpc']

        # Stop Loss Alert
        if pl_pct <= -ALERT_CONFIG['stop_loss_pct']:
            alert_key = f"{symbol}_stop_loss"
            if alert_key not in alerts_triggered:
                alerts.append({
                    'type': 'STOP LOSS',
                    'severity': 'CRITICAL',
                    'symbol': symbol,
                    'message': f"Position down {pl_pct*100:.2f}% - STOP LOSS TRIGGERED!",
                    'color': Fore.RED + Back.WHITE
                })
                alerts_triggered.add(alert_key)

        # Take Profit Alert
        elif pl_pct >= ALERT_CONFIG['take_profit_pct']:
            alert_key = f"{symbol}_take_profit"
            if alert_key not in alerts_triggered:
                alerts.append({
                    'type': 'TAKE PROFIT',
                    'severity': 'SUCCESS',
                    'symbol': symbol,
                    'message': f"Position up {pl_pct*100:.2f}% - TAKE PROFIT TRIGGERED!",
                    'color': Fore.GREEN + Back.WHITE
                })
                alerts_triggered.add(alert_key)

        # Warning Alerts
        elif pl_pct <= -ALERT_CONFIG['warning_loss_pct']:
            alerts.append({
                'type': 'WARNING',
                'severity': 'MEDIUM',
                'symbol': symbol,
                'message': f"Position down {pl_pct*100:.2f}% - Approaching stop loss",
                'color': Fore.YELLOW
            })

        elif pl_pct >= ALERT_CONFIG['warning_gain_pct']:
            alerts.append({
                'type': 'INFO',
                'severity': 'LOW',
                'symbol': symbol,
                'message': f"Position up {pl_pct*100:.2f}% - Approaching take profit",
                'color': Fore.CYAN
            })

    return alerts

def display_account_summary(account):
    """Display account summary section"""
    print(f"\n{Fore.WHITE + Back.BLUE} ACCOUNT SUMMARY {Style.RESET_ALL}")
    print(f"{'-' * 90}")

    # Portfolio value and P&L
    pl_color = Fore.GREEN if account['day_pl'] >= 0 else Fore.RED
    print(f"Portfolio Value:  {Fore.YELLOW}${account['portfolio_value']:,.2f}{Style.RESET_ALL}  |  "
          f"Today's P&L: {pl_color}{account['day_pl']:+,.2f} ({account['day_pl_pct']:+.2f}%){Style.RESET_ALL}")

    print(f"Cash:            {Fore.GREEN}${account['cash']:,.2f}{Style.RESET_ALL}  |  "
          f"Buying Power: {Fore.CYAN}${account['buying_power']:,.2f}{Style.RESET_ALL}")
    print(f"{'-' * 90}")

def display_positions(positions_data):
    """Display positions table"""
    if not positions_data:
        print(f"\n{Fore.YELLOW}No open positions{Style.RESET_ALL}")
        return

    print(f"\n{Fore.WHITE + Back.BLUE} POSITIONS ({len(positions_data)}) {Style.RESET_ALL}")
    print(f"{'-' * 90}")

    # Table header
    print(f"{Fore.WHITE}{'SYMBOL':<8} {'QTY':>6} {'ENTRY':>10} {'CURRENT':>10} {'VALUE':>12} "
          f"{'DAY CHG':>10} {'P/L':>12} {'P/L %':>10}{Style.RESET_ALL}")
    print(f"{'-' * 90}")

    total_value = 0
    total_pl = 0
    total_cost = 0

    for pos in positions_data:
        # Color coding
        pl_color = Fore.GREEN if pos['unrealized_pl'] >= 0 else Fore.RED
        day_color = Fore.GREEN if pos['day_change'] >= 0 else Fore.RED

        # Highlight if approaching alerts
        row_color = ""
        if pos['unrealized_plpc'] <= -ALERT_CONFIG['warning_loss_pct']:
            row_color = Fore.YELLOW
        elif pos['unrealized_plpc'] >= ALERT_CONFIG['warning_gain_pct']:
            row_color = Fore.CYAN

        print(f"{row_color}{pos['symbol']:<8} "
              f"{pos['qty']:>6.0f} "
              f"${pos['avg_entry']:>9.2f} "
              f"${pos['current_price']:>9.2f} "
              f"${pos['market_value']:>11,.2f} "
              f"{day_color}{pos['day_change']:>9.2f}%{Style.RESET_ALL} "
              f"{pl_color}${pos['unrealized_pl']:>11,.2f} "
              f"{pos['unrealized_plpc']*100:>9.2f}%{Style.RESET_ALL}")

        total_value += pos['market_value']
        total_pl += pos['unrealized_pl']
        total_cost += pos['cost_basis']

    # Totals
    print(f"{'-' * 90}")
    total_pl_pct = (total_pl / total_cost * 100) if total_cost > 0 else 0
    total_color = Fore.GREEN if total_pl >= 0 else Fore.RED

    print(f"{Fore.WHITE}{'TOTAL':<8} {'':<6} {'':<10} {'':<10} "
          f"${total_value:>11,.2f} {'':<10} "
          f"{total_color}${total_pl:>11,.2f} {total_pl_pct:>9.2f}%{Style.RESET_ALL}")
    print(f"{'-' * 90}")

def display_alerts(alerts):
    """Display alerts section"""
    if not alerts:
        return

    print(f"\n{Fore.WHITE + Back.RED} ALERTS {Style.RESET_ALL}")
    print(f"{'-' * 90}")

    for alert in alerts:
        icon = "🚨" if alert['severity'] == 'CRITICAL' else "⚠️" if alert['severity'] == 'MEDIUM' else "📊"
        print(f"{alert['color']}{icon} [{alert['type']}] {alert['symbol']}: {alert['message']}{Style.RESET_ALL}")

    print(f"{'-' * 90}")

def display_alert_config():
    """Display alert configuration"""
    print(f"\n{Fore.WHITE + Back.MAGENTA} ALERT SETTINGS {Style.RESET_ALL}")
    print(f"{'-' * 90}")
    print(f"🔴 Stop Loss:      {ALERT_CONFIG['stop_loss_pct']*100:.1f}%  |  "
          f"⚠️  Warning Loss:  {ALERT_CONFIG['warning_loss_pct']*100:.1f}%")
    print(f"🟢 Take Profit:    {ALERT_CONFIG['take_profit_pct']*100:.1f}%  |  "
          f"📊 Warning Gain:  {ALERT_CONFIG['warning_gain_pct']*100:.1f}%")
    print(f"{'-' * 90}")

def display_performance_metrics(positions_data, account):
    """Display performance metrics"""
    if not positions_data:
        return

    print(f"\n{Fore.WHITE + Back.GREEN} PERFORMANCE METRICS {Style.RESET_ALL}")
    print(f"{'-' * 90}")

    # Calculate metrics
    winners = [p for p in positions_data if p['unrealized_pl'] > 0]
    losers = [p for p in positions_data if p['unrealized_pl'] < 0]

    win_rate = (len(winners) / len(positions_data) * 100) if positions_data else 0

    avg_gain = sum(p['unrealized_plpc'] for p in winners) / len(winners) * 100 if winners else 0
    avg_loss = sum(p['unrealized_plpc'] for p in losers) / len(losers) * 100 if losers else 0

    best_performer = max(positions_data, key=lambda x: x['unrealized_plpc']) if positions_data else None
    worst_performer = min(positions_data, key=lambda x: x['unrealized_plpc']) if positions_data else None

    print(f"Win Rate: {Fore.GREEN}{win_rate:.1f}%{Style.RESET_ALL} "
          f"({len(winners)} winners, {len(losers)} losers)")

    if winners:
        print(f"Average Gain: {Fore.GREEN}{avg_gain:+.2f}%{Style.RESET_ALL}")
    if losers:
        print(f"Average Loss: {Fore.RED}{avg_loss:+.2f}%{Style.RESET_ALL}")

    if best_performer:
        print(f"Best: {Fore.GREEN}{best_performer['symbol']} "
              f"({best_performer['unrealized_plpc']*100:+.2f}%){Style.RESET_ALL}")
    if worst_performer:
        print(f"Worst: {Fore.RED}{worst_performer['symbol']} "
              f"({worst_performer['unrealized_plpc']*100:+.2f}%){Style.RESET_ALL}")

    print(f"{'-' * 90}")

def run_dashboard():
    """Run the live dashboard"""
    refresh_interval = 10  # seconds
    iteration = 0

    print(f"\n{Fore.CYAN}Starting Portfolio Dashboard...{Style.RESET_ALL}")
    print(f"{Fore.YELLOW}Refresh interval: {refresh_interval} seconds{Style.RESET_ALL}")
    print(f"{Fore.YELLOW}Press Ctrl+C to exit{Style.RESET_ALL}\n")
    time.sleep(2)

    try:
        while True:
            iteration += 1

            # Clear screen for clean display
            clear_screen()

            # Get data
            account = get_account_summary()
            positions_data = get_positions_data()
            alerts = check_alerts(positions_data)

            # Display dashboard
            print_header()

            # Display alerts first if any
            if alerts:
                display_alerts(alerts)

            display_account_summary(account)
            display_positions(positions_data)
            display_performance_metrics(positions_data, account)
            display_alert_config()

            # Footer
            print(f"\n{Fore.CYAN}{'=' * 90}")
            print(f"Iteration #{iteration} | Next refresh in {refresh_interval}s | Press Ctrl+C to exit")
            print(f"{'=' * 90}{Style.RESET_ALL}\n")

            time.sleep(refresh_interval)

    except KeyboardInterrupt:
        print(f"\n\n{Fore.CYAN}{'=' * 90}")
        print("Dashboard stopped by user")
        print(f"{'=' * 90}{Style.RESET_ALL}\n")

        # Final summary
        account = get_account_summary()
        positions_data = get_positions_data()

        print(f"{Fore.YELLOW}Final Summary:{Style.RESET_ALL}")
        print(f"Portfolio Value: ${account['portfolio_value']:,.2f}")
        print(f"Today's P&L: {account['day_pl']:+,.2f} ({account['day_pl_pct']:+.2f}%)")
        print(f"Open Positions: {len(positions_data)}")

        if positions_data:
            total_pl = sum(p['unrealized_pl'] for p in positions_data)
            print(f"Total Unrealized P&L: ${total_pl:,.2f}\n")

if __name__ == "__main__":
    run_dashboard()
