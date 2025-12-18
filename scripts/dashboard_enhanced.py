#!/usr/bin/env python3
"""
Enhanced Portfolio Dashboard - Works with pending orders too
Shows pending orders and simulates positions
"""

import os
import time
from datetime import datetime

import yfinance as yf
from colorama import Back, Fore, Style, init
from dotenv import load_dotenv

init(autoreset=True)
load_dotenv()

from alpaca.trading.client import TradingClient
from alpaca.trading.enums import QueryOrderStatus
from alpaca.trading.requests import GetOrdersRequest

api_key = os.getenv("ALPACA_PAPER_API_KEY")
api_secret = os.getenv("ALPACA_PAPER_API_SECRET")
trading_client = TradingClient(api_key, api_secret, paper=True)

ALERT_CONFIG = {
    'stop_loss_pct': 0.03,
    'take_profit_pct': 0.06,
    'warning_loss_pct': 0.02,
    'warning_gain_pct': 0.04,
}

def clear_screen():
    os.system('cls' if os.name == 'nt' else 'clear')

def is_market_open():
    """Check if market is currently open"""
    now = datetime.now()
    # Market is closed on weekends
    if now.weekday() >= 5:  # Saturday = 5, Sunday = 6
        return False
    # Market hours: 9:30 AM - 4:00 PM ET (simplified check)
    return True  # For demo purposes

def get_pending_orders():
    """Get pending orders"""
    request_params = GetOrdersRequest(
        status=QueryOrderStatus.OPEN,
        limit=50
    )
    return trading_client.get_orders(filter=request_params)

def get_current_prices(symbols):
    """Get current prices for symbols"""
    prices = {}
    for symbol in symbols:
        try:
            ticker = yf.Ticker(symbol)
            hist = ticker.history(period="1d")
            if not hist.empty:
                prices[symbol] = hist['Close'].iloc[-1]
        except:
            prices[symbol] = 0
    return prices

def display_dashboard():
    """Display enhanced dashboard"""
    clear_screen()

    # Header
    now = datetime.now().strftime('%Y-%m-%d %H:%M:%S')
    print(Fore.CYAN + "=" * 90)
    print(Fore.CYAN + f"{'ENHANCED PORTFOLIO DASHBOARD':^90}")
    print(Fore.CYAN + f"{'Real-Time Monitoring with Pending Orders':^90}")
    print(Fore.CYAN + f"{now:^90}")
    print(Fore.CYAN + "=" * 90 + Style.RESET_ALL)

    # Account info
    account = trading_client.get_account()

    market_status = "🟢 OPEN" if is_market_open() else "🔴 CLOSED"
    print(f"\n{Fore.WHITE + Back.BLUE} ACCOUNT SUMMARY {Style.RESET_ALL}  Market: {market_status}")
    print(f"{'-' * 90}")
    print(f"Portfolio Value:  {Fore.YELLOW}${float(account.portfolio_value):,.2f}{Style.RESET_ALL}  |  "
          f"Cash: {Fore.GREEN}${float(account.cash):,.2f}{Style.RESET_ALL}")
    print(f"Buying Power:     {Fore.CYAN}${float(account.buying_power):,.2f}{Style.RESET_ALL}")
    print(f"{'-' * 90}")

    # Get positions
    positions = trading_client.get_all_positions()

    if positions:
        print(f"\n{Fore.WHITE + Back.GREEN} OPEN POSITIONS ({len(positions)}) {Style.RESET_ALL}")
        print(f"{'-' * 90}")
        print(f"{Fore.WHITE}{'SYMBOL':<8} {'QTY':>6} {'ENTRY':>10} {'CURRENT':>10} {'VALUE':>12} "
              f"{'P/L':>12} {'P/L %':>10}{Style.RESET_ALL}")
        print(f"{'-' * 90}")

        total_value = 0
        total_pl = 0

        for pos in positions:
            pl_color = Fore.GREEN if float(pos.unrealized_pl) >= 0 else Fore.RED

            print(f"{pos.symbol:<8} "
                  f"{float(pos.qty):>6.0f} "
                  f"${float(pos.avg_entry_price):>9.2f} "
                  f"${float(pos.current_price):>9.2f} "
                  f"${float(pos.market_value):>11,.2f} "
                  f"{pl_color}${float(pos.unrealized_pl):>11,.2f} "
                  f"{float(pos.unrealized_plpc)*100:>9.2f}%{Style.RESET_ALL}")

            total_value += float(pos.market_value)
            total_pl += float(pos.unrealized_pl)

        print(f"{'-' * 90}")
        total_color = Fore.GREEN if total_pl >= 0 else Fore.RED
        print(f"{Fore.WHITE}{'TOTAL':<8} {'':<6} {'':<10} {'':<10} "
              f"${total_value:>11,.2f} "
              f"{total_color}${total_pl:>11,.2f}{Style.RESET_ALL}")
        print(f"{'-' * 90}")

    # Get pending orders
    pending_orders = get_pending_orders()

    if pending_orders:
        print(f"\n{Fore.WHITE + Back.YELLOW} PENDING ORDERS ({len(pending_orders)}) {Style.RESET_ALL}")
        print(f"{'-' * 90}")

        # Get current prices for pending orders
        symbols = list({order.symbol for order in pending_orders})
        current_prices = get_current_prices(symbols)

        print(f"{Fore.WHITE}{'SYMBOL':<8} {'SIDE':<6} {'QTY':>6} {'TYPE':<10} {'CURRENT':>10} "
              f"{'EST. VALUE':>12} {'STATUS':<15}{Style.RESET_ALL}")
        print(f"{'-' * 90}")

        total_pending_value = 0

        for order in pending_orders:
            current_price = current_prices.get(order.symbol, 0)
            est_value = float(order.qty) * current_price if current_price > 0 else 0

            side_color = Fore.GREEN if order.side.value == "buy" else Fore.RED

            print(f"{order.symbol:<8} "
                  f"{side_color}{order.side.value.upper():<6}{Style.RESET_ALL} "
                  f"{float(order.qty):>6.0f} "
                  f"{order.type.value:<10} "
                  f"${current_price:>9.2f} "
                  f"${est_value:>11,.2f} "
                  f"{order.status.value:<15}")

            if order.side.value == "buy":
                total_pending_value += est_value

        print(f"{'-' * 90}")
        print(f"{Fore.YELLOW}Estimated Total Buy Value: ${total_pending_value:,.2f}{Style.RESET_ALL}")
        print(f"{Fore.CYAN}Note: Orders will fill when market opens (Mon-Fri 9:30 AM - 4:00 PM ET){Style.RESET_ALL}")
        print(f"{'-' * 90}")

    # Alert settings
    print(f"\n{Fore.WHITE + Back.MAGENTA} ALERT SETTINGS {Style.RESET_ALL}")
    print(f"{'-' * 90}")
    print(f"🔴 Stop Loss:      {ALERT_CONFIG['stop_loss_pct']*100:.1f}%  |  "
          f"⚠️  Warning Loss:  {ALERT_CONFIG['warning_loss_pct']*100:.1f}%")
    print(f"🟢 Take Profit:    {ALERT_CONFIG['take_profit_pct']*100:.1f}%  |  "
          f"📊 Warning Gain:  {ALERT_CONFIG['warning_gain_pct']*100:.1f}%")
    print(f"{'-' * 90}")

def run_enhanced_dashboard():
    """Run the enhanced dashboard"""
    refresh_interval = 15
    iteration = 0

    print(f"\n{Fore.CYAN}Starting Enhanced Portfolio Dashboard...{Style.RESET_ALL}")
    print(f"{Fore.YELLOW}Refresh interval: {refresh_interval} seconds{Style.RESET_ALL}")
    print(f"{Fore.YELLOW}Press Ctrl+C to exit{Style.RESET_ALL}\n")
    time.sleep(2)

    try:
        while True:
            iteration += 1
            display_dashboard()

            print(f"\n{Fore.CYAN}{'=' * 90}")
            print(f"Iteration #{iteration} | Next refresh in {refresh_interval}s | Press Ctrl+C to exit")
            print(f"{'=' * 90}{Style.RESET_ALL}\n")

            time.sleep(refresh_interval)

    except KeyboardInterrupt:
        print(f"\n\n{Fore.CYAN}{'=' * 90}")
        print("Dashboard stopped by user")
        print(f"{'=' * 90}{Style.RESET_ALL}\n")

if __name__ == "__main__":
    run_enhanced_dashboard()
