#!/usr/bin/env python3
"""
Daily Change & Interest Tracker
Tracks daily portfolio changes, dividends, and interest earned
"""

import json
import os
from datetime import datetime
from pathlib import Path

from colorama import Back, Fore, Style, init
from dotenv import load_dotenv

init(autoreset=True)
load_dotenv()

from alpaca.data.timeframe import TimeFrame
from alpaca.trading.client import TradingClient
from alpaca.trading.requests import GetPortfolioHistoryRequest

# Initialize client
api_key = os.getenv("ALPACA_PAPER_API_KEY")
api_secret = os.getenv("ALPACA_PAPER_API_SECRET")
trading_client = TradingClient(api_key, api_secret, paper=True)

# Data storage
DATA_FILE = Path("data/portfolio_tracking.json")
DATA_FILE.parent.mkdir(exist_ok=True)

def load_tracking_data():
    """Load historical tracking data"""
    if DATA_FILE.exists():
        with open(DATA_FILE) as f:
            return json.load(f)
    return {
        'daily_snapshots': [],
        'dividends': [],
        'interest': []
    }

def save_tracking_data(data):
    """Save tracking data"""
    with open(DATA_FILE, 'w') as f:
        json.dump(data, f, indent=2)

def get_account_info():
    """Get current account information"""
    account = trading_client.get_account()
    return {
        'equity': float(account.equity),
        'cash': float(account.cash),
        'portfolio_value': float(account.portfolio_value),
        'last_equity': float(account.last_equity),
        'buying_power': float(account.buying_power),
        'day_pl': float(account.equity) - float(account.last_equity),
        'day_pl_pct': ((float(account.equity) - float(account.last_equity)) / float(account.last_equity) * 100) if float(account.last_equity) > 0 else 0
    }

def get_portfolio_history(days=30):
    """Get portfolio history"""
    try:
        request_params = GetPortfolioHistoryRequest(
            period="1M",  # Last month
            timeframe=TimeFrame.Day
        )
        history = trading_client.get_portfolio_history(request_params)
        return history
    except Exception as e:
        print(f"Could not fetch portfolio history: {e}")
        return None

def calculate_daily_metrics(account, tracking_data):
    """Calculate daily performance metrics"""
    today = datetime.now().strftime('%Y-%m-%d')

    # Get previous snapshot
    previous_snapshots = tracking_data.get('daily_snapshots', [])
    previous_value = 100000.00  # Initial value

    if previous_snapshots:
        previous_value = previous_snapshots[-1].get('portfolio_value', 100000.00)

    # Calculate changes
    daily_change = account['portfolio_value'] - previous_value
    daily_change_pct = (daily_change / previous_value * 100) if previous_value > 0 else 0

    # Total change from start
    total_change = account['portfolio_value'] - 100000.00
    total_change_pct = (total_change / 100000.00 * 100)

    return {
        'date': today,
        'portfolio_value': account['portfolio_value'],
        'cash': account['cash'],
        'daily_change': daily_change,
        'daily_change_pct': daily_change_pct,
        'total_change': total_change,
        'total_change_pct': total_change_pct,
        'timestamp': datetime.now().isoformat()
    }

def get_dividends_and_interest():
    """Get dividend and interest information"""
    # Note: Alpaca provides this through activities API
    try:

        # Get activities from last 30 days
        activities = trading_client.get_activities()

        dividends = []
        interest = []

        for activity in activities:
            activity_type = str(activity.activity_type)

            if 'DIV' in activity_type.upper():
                dividends.append({
                    'date': str(activity.date),
                    'symbol': getattr(activity, 'symbol', 'N/A'),
                    'amount': float(getattr(activity, 'net_amount', 0)),
                    'type': activity_type
                })
            elif 'INT' in activity_type.upper():
                interest.append({
                    'date': str(activity.date),
                    'amount': float(getattr(activity, 'net_amount', 0)),
                    'type': activity_type
                })

        return dividends, interest
    except Exception as e:
        print(f"Could not fetch activities: {e}")
        return [], []

def display_daily_report():
    """Display comprehensive daily change and interest report"""
    print(Fore.CYAN + "=" * 90)
    print(Fore.CYAN + f"{'DAILY CHANGE & INTEREST REPORT':^90}")
    print(Fore.CYAN + f"{datetime.now().strftime('%Y-%m-%d %H:%M:%S'):^90}")
    print(Fore.CYAN + "=" * 90 + Style.RESET_ALL)

    # Get current account info
    account = get_account_info()

    # Load tracking data
    tracking_data = load_tracking_data()

    # Calculate metrics
    metrics = calculate_daily_metrics(account, tracking_data)

    # Display current portfolio status
    print(f"\n{Fore.WHITE + Back.BLUE} CURRENT PORTFOLIO STATUS {Style.RESET_ALL}")
    print("-" * 90)
    print(f"Portfolio Value:  {Fore.YELLOW}${account['portfolio_value']:,.2f}{Style.RESET_ALL}")
    print(f"Cash Balance:     {Fore.GREEN}${account['cash']:,.2f}{Style.RESET_ALL}")
    print(f"Buying Power:     {Fore.CYAN}${account['buying_power']:,.2f}{Style.RESET_ALL}")
    print("-" * 90)

    # Display today's performance
    print(f"\n{Fore.WHITE + Back.GREEN} TODAY'S PERFORMANCE {Style.RESET_ALL}")
    print("-" * 90)

    day_pl_color = Fore.GREEN if account['day_pl'] >= 0 else Fore.RED
    print(f"Day P&L:          {day_pl_color}${account['day_pl']:+,.2f} ({account['day_pl_pct']:+.2f}%){Style.RESET_ALL}")

    daily_change_color = Fore.GREEN if metrics['daily_change'] >= 0 else Fore.RED
    print(f"Daily Change:     {daily_change_color}${metrics['daily_change']:+,.2f} ({metrics['daily_change_pct']:+.2f}%){Style.RESET_ALL}")
    print("-" * 90)

    # Display total performance
    print(f"\n{Fore.WHITE + Back.MAGENTA} TOTAL PERFORMANCE {Style.RESET_ALL}")
    print("-" * 90)

    total_color = Fore.GREEN if metrics['total_change'] >= 0 else Fore.RED
    print(f"Starting Value:   ${100000.00:,.2f}")
    print(f"Current Value:    {Fore.YELLOW}${account['portfolio_value']:,.2f}{Style.RESET_ALL}")
    print(f"Total Change:     {total_color}${metrics['total_change']:+,.2f} ({metrics['total_change_pct']:+.2f}%){Style.RESET_ALL}")
    print("-" * 90)

    # Get and display dividends
    dividends, interest = get_dividends_and_interest()

    if dividends or interest:
        print(f"\n{Fore.WHITE + Back.GREEN} INCOME RECEIVED {Style.RESET_ALL}")
        print("-" * 90)

        if dividends:
            total_dividends = sum(d['amount'] for d in dividends)
            print(f"\n💰 Dividends ({len(dividends)} payments):")
            for div in dividends[-5:]:  # Show last 5
                print(f"   {div['date']}: {div['symbol']} - {Fore.GREEN}${div['amount']:,.2f}{Style.RESET_ALL}")
            if len(dividends) > 5:
                print(f"   ... and {len(dividends) - 5} more")
            print(f"   {Fore.GREEN}Total Dividends: ${total_dividends:,.2f}{Style.RESET_ALL}")

        if interest:
            total_interest = sum(i['amount'] for i in interest)
            print(f"\n💵 Interest ({len(interest)} payments):")
            for int_pay in interest[-5:]:  # Show last 5
                print(f"   {int_pay['date']}: {Fore.GREEN}${int_pay['amount']:,.2f}{Style.RESET_ALL}")
            if len(interest) > 5:
                print(f"   ... and {len(interest) - 5} more")
            print(f"   {Fore.GREEN}Total Interest: ${total_interest:,.2f}{Style.RESET_ALL}")

        print("-" * 90)
    else:
        print(f"\n{Fore.YELLOW}ℹ️  No dividends or interest received yet{Style.RESET_ALL}")
        print(f"{Fore.CYAN}   Note: Dividends are paid quarterly by most stocks/ETFs{Style.RESET_ALL}")
        print(f"{Fore.CYAN}   Interest accrues on cash balances (typically monthly){Style.RESET_ALL}")

    # Display historical performance
    if tracking_data.get('daily_snapshots'):
        print(f"\n{Fore.WHITE + Back.CYAN} HISTORICAL PERFORMANCE (Last 7 Days) {Style.RESET_ALL}")
        print("-" * 90)
        print(f"{'Date':<12} {'Portfolio Value':>18} {'Daily Change':>18} {'Change %':>12}")
        print("-" * 90)

        for snapshot in tracking_data['daily_snapshots'][-7:]:
            change_color = Fore.GREEN if snapshot.get('daily_change', 0) >= 0 else Fore.RED
            print(f"{snapshot['date']:<12} "
                  f"${snapshot['portfolio_value']:>17,.2f} "
                  f"{change_color}${snapshot.get('daily_change', 0):>17,.2f} "
                  f"{snapshot.get('daily_change_pct', 0):>11.2f}%{Style.RESET_ALL}")
        print("-" * 90)

    # Estimated annual interest (if applicable)
    print(f"\n{Fore.WHITE + Back.YELLOW} PROJECTIONS {Style.RESET_ALL}")
    print("-" * 90)

    # Cash interest (assuming 4.5% APY on cash - typical for Alpaca)
    cash_interest_rate = 0.045  # 4.5% APY
    monthly_cash_interest = (account['cash'] * cash_interest_rate) / 12
    annual_cash_interest = account['cash'] * cash_interest_rate

    print(f"Cash Balance:              ${account['cash']:,.2f}")
    print(f"Estimated Interest Rate:   {cash_interest_rate * 100:.2f}% APY")
    print(f"Projected Monthly Interest: {Fore.GREEN}${monthly_cash_interest:,.2f}{Style.RESET_ALL}")
    print(f"Projected Annual Interest:  {Fore.GREEN}${annual_cash_interest:,.2f}{Style.RESET_ALL}")

    # Dividend projections (rough estimate based on typical yields)
    print("\n💡 Dividend Estimates (based on typical yields):")
    print("   ETF Average Yield: ~2.0% annually")
    print("   Tech Stocks Yield: ~0.5% annually")
    print("   Note: Actual dividends vary by holding and are paid quarterly")
    print("-" * 90)

    # Save today's snapshot
    tracking_data['daily_snapshots'].append(metrics)
    # Keep only last 90 days
    tracking_data['daily_snapshots'] = tracking_data['daily_snapshots'][-90:]
    save_tracking_data(tracking_data)

    print(f"\n{Fore.GREEN}✓ Daily snapshot saved to {DATA_FILE}{Style.RESET_ALL}")

    # Summary
    print(f"\n{Fore.CYAN}{'=' * 90}")
    print("Report generated successfully")
    print("Next update: Tomorrow at market close")
    print(f"{'=' * 90}{Style.RESET_ALL}\n")

if __name__ == "__main__":
    display_daily_report()
