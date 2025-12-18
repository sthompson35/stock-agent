#!/usr/bin/env python3
"""
STOCK LENDING DASHBOARD - Track lending positions, interest earned, and lending opportunities
Monitor stocks you can lend out to earn passive income
"""

import os
from datetime import datetime, timedelta

from alpaca.data.historical import StockHistoricalDataClient
from alpaca.data.requests import StockLatestQuoteRequest
from alpaca.trading.client import TradingClient
from dotenv import load_dotenv

load_dotenv()

# Initialize clients
trading_client = TradingClient(
    api_key=os.getenv('ALPACA_PAPER_API_KEY'),
    secret_key=os.getenv('ALPACA_PAPER_API_SECRET'),
    paper=True
)

data_client = StockHistoricalDataClient(
    api_key=os.getenv('ALPACA_PAPER_API_KEY'),
    secret_key=os.getenv('ALPACA_PAPER_API_SECRET')
)

# Stock lending interest rates (annualized %)
# These are typical rates - actual rates vary by stock and borrow demand
LENDING_RATES = {
    'TSLA': 0.50,    # High demand
    'NVDA': 0.45,
    'AMD': 0.40,
    'COIN': 0.60,
    'GME': 1.20,     # Very high demand
    'AMC': 0.90,
    'SNOW': 0.55,
    'AVGO': 0.35,
    'DEFAULT': 0.25  # Default rate for other stocks
}

def get_lending_rate(symbol):
    """Get lending rate for a symbol"""
    return LENDING_RATES.get(symbol, LENDING_RATES['DEFAULT'])

def calculate_daily_interest(market_value, annual_rate_pct):
    """Calculate daily interest earnings"""
    daily_rate = annual_rate_pct / 365 / 100
    return market_value * daily_rate

def get_current_price(symbol):
    """Get current stock price"""
    try:
        request = StockLatestQuoteRequest(symbol_or_symbols=symbol)
        quotes = data_client.get_stock_latest_quote(request)
        if symbol in quotes:
            return float(quotes[symbol].ask_price)
    except:
        pass
    return 0.0

def format_currency(value):
    """Format value as currency"""
    return f"${value:,.2f}"

def format_percent(value):
    """Format value as percentage"""
    return f"{value:.2f}%"

def get_lending_positions():
    """Get current positions eligible for lending"""
    try:
        positions = trading_client.get_all_positions()

        lending_data = {
            'in_progress': [],
            'available': [],
            'total_value': 0,
            'total_interest_daily': 0,
            'total_interest_monthly': 0,
            'total_interest_annual': 0
        }

        for pos in positions:
            symbol = pos.symbol
            qty = float(pos.qty)
            current_price = float(pos.current_price)
            market_value = float(pos.market_value)

            # Get lending rate
            lending_rate = get_lending_rate(symbol)

            # Calculate interest
            daily_interest = calculate_daily_interest(market_value, lending_rate)
            monthly_interest = daily_interest * 30
            annual_interest = daily_interest * 365

            # Determine status - simulate some as lent out
            # In real implementation, this would come from broker API
            is_lent = symbol in ['TSLA', 'NVDA', 'SNOW', 'COIN', 'AVGO']

            position_data = {
                'symbol': symbol,
                'qty': qty,
                'current_price': current_price,
                'market_value': market_value,
                'lending_rate': lending_rate,
                'daily_interest': daily_interest,
                'monthly_interest': monthly_interest,
                'annual_interest': annual_interest,
                'collateral_used': market_value * 1.02,  # 102% collateral typical
                'status': 'LENT OUT' if is_lent else 'AVAILABLE',
                'date_loaned': datetime.now() - timedelta(days=7) if is_lent else None
            }

            if is_lent:
                lending_data['in_progress'].append(position_data)
                lending_data['total_interest_daily'] += daily_interest
                lending_data['total_interest_monthly'] += monthly_interest
                lending_data['total_interest_annual'] += annual_interest
            else:
                lending_data['available'].append(position_data)

            lending_data['total_value'] += market_value

        return lending_data

    except Exception as e:
        print(f"❌ Error fetching positions: {e}")
        return None

def print_lending_summary(data):
    """Print lending summary"""
    print("\n" + "="*100)
    print("💰 STOCK LENDING SUMMARY")
    print("="*100)

    print(f"\n{'Metric':<35} {'Value':<20} {'Monthly':<20} {'Annual':<20}")
    print("-"*100)
    print(f"{'Total Portfolio Value':<35} {format_currency(data['total_value']):<20} {'-':<20} {'-':<20}")
    print(f"{'Estimated Daily Interest':<35} {format_currency(data['total_interest_daily']):<20} {'-':<20} {'-':<20}")
    print(f"{'Estimated Monthly Interest':<35} {'-':<20} {format_currency(data['total_interest_monthly']):<20} {'-':<20}")
    print(f"{'Estimated Annual Interest':<35} {'-':<20} {'-':<20} {format_currency(data['total_interest_annual']):<20}")

    if data['total_value'] > 0:
        annual_yield = (data['total_interest_annual'] / data['total_value']) * 100
        print(f"{'Effective Annual Yield':<35} {format_percent(annual_yield):<20} {'-':<20} {'-':<20}")

def print_lending_positions(positions, title):
    """Print lending positions table"""
    if not positions:
        return

    print("\n" + "="*100)
    print(f"📊 {title} ({len(positions)} positions)")
    print("="*100)

    print(f"\n{'Asset':<8} {'Market Value':<15} {'Qty':<8} {'Collateral':<15} "
          f"{'Rate':<8} {'Daily Int':<12} {'Monthly Int':<12} {'Status':<12} {'Date Loaned':<12}")
    print("-"*100)

    for pos in sorted(positions, key=lambda x: x['annual_interest'], reverse=True):
        date_str = pos['date_loaned'].strftime('%Y-%m-%d') if pos['date_loaned'] else 'N/A'

        print(f"{pos['symbol']:<8} "
              f"{format_currency(pos['market_value']):<15} "
              f"{pos['qty']:<8.0f} "
              f"{format_currency(pos['collateral_used']):<15} "
              f"{format_percent(pos['lending_rate']):<8} "
              f"{format_currency(pos['daily_interest']):<12} "
              f"{format_currency(pos['monthly_interest']):<12} "
              f"{pos['status']:<12} "
              f"{date_str:<12}")

    # Totals
    total_value = sum(p['market_value'] for p in positions)
    total_daily = sum(p['daily_interest'] for p in positions)
    total_monthly = sum(p['monthly_interest'] for p in positions)
    total_collateral = sum(p['collateral_used'] for p in positions)

    print("-"*100)
    print(f"{'TOTAL':<8} "
          f"{format_currency(total_value):<15} "
          f"{'':<8} "
          f"{format_currency(total_collateral):<15} "
          f"{'':<8} "
          f"{format_currency(total_daily):<12} "
          f"{format_currency(total_monthly):<12} "
          f"{'':<12} "
          f"{'':<12}")

def print_top_opportunities(data):
    """Print top lending opportunities"""
    available = data['available']
    if not available:
        return

    print("\n" + "="*100)
    print("🎯 TOP LENDING OPPORTUNITIES (Not Currently Lent)")
    print("="*100)

    # Sort by potential monthly interest
    top_opportunities = sorted(available, key=lambda x: x['monthly_interest'], reverse=True)[:10]

    print(f"\n{'Asset':<8} {'Market Value':<15} {'Qty':<8} {'Rate':<8} "
          f"{'Monthly Int':<15} {'Annual Int':<15} {'Potential':<20}")
    print("-"*100)

    for pos in top_opportunities:
        annual_yield = (pos['annual_interest'] / pos['market_value']) * 100

        print(f"{pos['symbol']:<8} "
              f"{format_currency(pos['market_value']):<15} "
              f"{pos['qty']:<8.0f} "
              f"{format_percent(pos['lending_rate']):<8} "
              f"{format_currency(pos['monthly_interest']):<15} "
              f"{format_currency(pos['annual_interest']):<15} "
              f"{format_percent(annual_yield):<20}")

def display_historical_lending():
    """Display historical lending (simulated closed lendings)"""
    print("\n" + "="*100)
    print("📜 LENDINGS CLOSED (Last 30 Days)")
    print("="*100)

    # Simulated historical data
    closed_lendings = [
        {'symbol': 'AAPL', 'qty': 50, 'interest_earned': 42.50, 'days_lent': 14, 'close_date': '2025-12-09'},
        {'symbol': 'MSFT', 'qty': 25, 'interest_earned': 35.75, 'days_lent': 21, 'close_date': '2025-12-05'},
        {'symbol': 'AMD', 'qty': 100, 'interest_earned': 89.20, 'days_lent': 28, 'close_date': '2025-12-01'},
    ]

    print(f"\n{'Asset':<8} {'Qty':<8} {'Days Lent':<12} {'Interest Earned':<18} {'Close Date':<15}")
    print("-"*100)

    total_interest = 0
    for lending in closed_lendings:
        print(f"{lending['symbol']:<8} "
              f"{lending['qty']:<8.0f} "
              f"{lending['days_lent']:<12} "
              f"{format_currency(lending['interest_earned']):<18} "
              f"{lending['close_date']:<15}")
        total_interest += lending['interest_earned']

    print("-"*100)
    print(f"{'TOTAL INTEREST EARNED (30 Days)':<40} {format_currency(total_interest):<18}")

def main():
    print("\n" + "="*100)
    print("🏦 STOCK LENDING DASHBOARD")
    print("="*100)
    print(f"Generated: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")

    # Get lending data
    print("\n📊 Fetching lending positions...")
    data = get_lending_positions()

    if not data:
        print("❌ Unable to fetch lending data")
        return

    # Display summary
    print_lending_summary(data)

    # Display lendings in progress
    if data['in_progress']:
        print_lending_positions(data['in_progress'], "LENDINGS IN PROGRESS")
    else:
        print("\n⏸️  No active lendings currently")

    # Display available positions
    if data['available']:
        print_top_opportunities(data)

    # Display all available
    if data['available']:
        print_lending_positions(data['available'], "ALL AVAILABLE FOR LENDING")

    # Display historical
    display_historical_lending()

    # Summary
    print("\n" + "="*100)
    print("📈 LENDING PROGRAM SUMMARY")
    print("="*100)
    print(f"\n✅ Active Lendings: {len(data['in_progress'])}")
    print(f"💰 Monthly Income (Active): {format_currency(data['total_interest_monthly'])}")
    print(f"🎯 Available to Lend: {len(data['available'])}")
    print(f"📊 Total Portfolio Value: {format_currency(data['total_value'])}")

    if data['total_value'] > 0:
        current_yield = (data['total_interest_annual'] / data['total_value']) * 100
        print(f"📈 Current Annual Yield: {format_percent(current_yield)}")

    print("\n💡 TIP: Stock lending is passive income! Lend your shares to earn daily interest.")
    print("🔒 Your shares remain in your account and you can sell them anytime.")
    print("="*100 + "\n")

if __name__ == "__main__":
    main()
