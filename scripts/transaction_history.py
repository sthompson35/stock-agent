#!/usr/bin/env python3
"""
TRANSACTION HISTORY - Complete view of all trades, orders, and account activities
"""

import os
from collections import defaultdict
from datetime import datetime, timedelta

from alpaca.trading.client import TradingClient
from alpaca.trading.enums import ActivityType, QueryOrderStatus
from dotenv import load_dotenv

load_dotenv()

# Initialize client
trading_client = TradingClient(
    api_key=os.getenv('ALPACA_PAPER_API_KEY'),
    secret_key=os.getenv('ALPACA_PAPER_API_SECRET'),
    paper=True
)

def get_all_orders(days_back=30):
    """Get all orders from the last N days"""
    try:
        after = datetime.now() - timedelta(days=days_back)

        # Get all orders (filled, canceled, rejected, etc.)
        orders = trading_client.get_orders(
            status=QueryOrderStatus.ALL,
            after=after,
            limit=500
        )

        return orders
    except Exception as e:
        print(f"❌ Error fetching orders: {e}")
        return []

def get_account_activities(days_back=30):
    """Get all account activities (fills, dividends, transfers, etc.)"""
    try:
        after = datetime.now() - timedelta(days=days_back)

        activities = trading_client.get_activities(
            activity_types=[
                ActivityType.FILL,
                ActivityType.DIV,
                ActivityType.DIVIDEND,
                ActivityType.FEE,
                ActivityType.INT
            ],
            after=after
        )

        return activities
    except Exception as e:
        print(f"❌ Error fetching activities: {e}")
        return []

def analyze_transactions(orders, activities):
    """Analyze and categorize all transactions"""
    stats = {
        'total_orders': len(orders),
        'filled_orders': 0,
        'canceled_orders': 0,
        'rejected_orders': 0,
        'total_fills': 0,
        'buy_volume': 0,
        'sell_volume': 0,
        'total_fees': 0,
        'by_symbol': defaultdict(lambda: {'buys': 0, 'sells': 0, 'volume': 0}),
        'total_value_traded': 0
    }

    # Process orders
    for order in orders:
        if order.status == 'filled':
            stats['filled_orders'] += 1
            stats['total_fills'] += 1

            qty = float(order.filled_qty) if order.filled_qty else 0
            price = float(order.filled_avg_price) if order.filled_avg_price else 0
            value = qty * price

            stats['total_value_traded'] += value

            if order.side.value == 'buy':
                stats['buy_volume'] += value
                stats['by_symbol'][order.symbol]['buys'] += 1
            else:
                stats['sell_volume'] += value
                stats['by_symbol'][order.symbol]['sells'] += 1

            stats['by_symbol'][order.symbol]['volume'] += value

        elif order.status == 'canceled':
            stats['canceled_orders'] += 1
        elif order.status in ['rejected', 'expired']:
            stats['rejected_orders'] += 1

    return stats

def print_transaction_summary(stats, days_back):
    """Print transaction summary statistics"""
    print("\n" + "="*100)
    print(f"📊 TRANSACTION SUMMARY - Last {days_back} Days")
    print("="*100)

    print(f"\n{'Metric':<40} {'Count':<20} {'Value':<20}")
    print("-"*100)
    print(f"{'Total Orders Placed':<40} {stats['total_orders']:<20} {'-':<20}")
    print(f"{'Filled Orders':<40} {stats['filled_orders']:<20} ${stats['total_value_traded']:,.2f}")
    print(f"{'Canceled Orders':<40} {stats['canceled_orders']:<20} {'-':<20}")
    print(f"{'Rejected/Expired Orders':<40} {stats['rejected_orders']:<20} {'-':<20}")
    print(f"{'Buy Volume':<40} {'-':<20} ${stats['buy_volume']:,.2f}")
    print(f"{'Sell Volume':<40} {'-':<20} ${stats['sell_volume']:,.2f}")

    fill_rate = (stats['filled_orders'] / stats['total_orders'] * 100) if stats['total_orders'] > 0 else 0
    print(f"{'Fill Rate':<40} {fill_rate:.1f}%{'':<16} {'-':<20}")

def print_order_history(orders, limit=50):
    """Print detailed order history"""
    print("\n" + "="*100)
    print(f"📝 ORDER HISTORY - Last {limit} Orders")
    print("="*100)

    print(f"\n{'Date/Time':<20} {'Symbol':<8} {'Side':<6} {'Qty':<8} {'Price':<12} "
          f"{'Value':<12} {'Status':<12}")
    print("-"*100)

    for _i, order in enumerate(orders[:limit]):
        timestamp = order.filled_at if order.filled_at else order.created_at
        dt_str = timestamp.strftime('%Y-%m-%d %H:%M') if timestamp else 'N/A'

        qty = float(order.filled_qty) if order.filled_qty else float(order.qty)
        price = float(order.filled_avg_price) if order.filled_avg_price else 0
        value = qty * price

        status_emoji = '✅' if order.status == 'filled' else '❌' if order.status == 'canceled' else '⏸️'

        print(f"{dt_str:<20} {order.symbol:<8} {order.side.value.upper():<6} "
              f"{qty:<8.0f} ${price:<11,.2f} ${value:<11,.2f} "
              f"{status_emoji} {order.status:<10}")

def print_activity_log(activities, limit=30):
    """Print account activity log"""
    print("\n" + "="*100)
    print(f"📋 ACCOUNT ACTIVITIES - Last {limit} Activities")
    print("="*100)

    if not activities:
        print("\nℹ️  No activities found")
        return

    print(f"\n{'Date/Time':<20} {'Type':<15} {'Symbol':<8} {'Qty':<8} "
          f"{'Price':<12} {'Amount':<12}")
    print("-"*100)

    for activity in activities[:limit]:
        dt_str = activity.transaction_time.strftime('%Y-%m-%d %H:%M')

        if hasattr(activity, 'symbol'):
            symbol = activity.symbol
            qty = float(activity.qty) if hasattr(activity, 'qty') else 0
            price = float(activity.price) if hasattr(activity, 'price') else 0
            amount = qty * price
        else:
            symbol = 'N/A'
            qty = 0
            price = 0
            amount = float(activity.net_amount) if hasattr(activity, 'net_amount') else 0

        activity_type = activity.activity_type if hasattr(activity, 'activity_type') else 'Unknown'

        print(f"{dt_str:<20} {str(activity_type):<15} {symbol:<8} {qty:<8.0f} "
              f"${price:<11,.2f} ${amount:<11,.2f}")

def print_by_symbol_analysis(stats):
    """Print trading analysis by symbol"""
    print("\n" + "="*100)
    print("🎯 TRADING ACTIVITY BY SYMBOL")
    print("="*100)

    # Sort by volume
    sorted_symbols = sorted(stats['by_symbol'].items(),
                           key=lambda x: x[1]['volume'], reverse=True)

    print(f"\n{'Symbol':<10} {'Buys':<10} {'Sells':<10} {'Total Volume':<15} {'Net Position':<15}")
    print("-"*100)

    for symbol, data in sorted_symbols[:30]:
        net_position = data['buys'] - data['sells']
        net_str = f"+{net_position}" if net_position > 0 else str(net_position)

        print(f"{symbol:<10} {data['buys']:<10} {data['sells']:<10} "
              f"${data['volume']:<14,.2f} {net_str:<15}")

def export_to_csv(orders, filename='transactions.csv'):
    """Export transactions to CSV file"""
    try:
        import csv

        with open(filename, 'w', newline='') as f:
            writer = csv.writer(f)
            writer.writerow(['Date', 'Symbol', 'Side', 'Quantity', 'Price', 'Value', 'Status', 'Order ID'])

            for order in orders:
                timestamp = order.filled_at if order.filled_at else order.created_at
                dt_str = timestamp.strftime('%Y-%m-%d %H:%M:%S') if timestamp else 'N/A'

                qty = float(order.filled_qty) if order.filled_qty else float(order.qty)
                price = float(order.filled_avg_price) if order.filled_avg_price else 0
                value = qty * price

                writer.writerow([
                    dt_str,
                    order.symbol,
                    order.side.value.upper(),
                    qty,
                    price,
                    value,
                    order.status,
                    order.id
                ])

        print(f"\n✅ Exported {len(orders)} transactions to {filename}")
        return True
    except Exception as e:
        print(f"❌ Error exporting to CSV: {e}")
        return False

def main():
    print("\n" + "="*100)
    print("📊 COMPLETE TRANSACTION HISTORY REPORT")
    print("="*100)
    print(f"Generated: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n")

    # Get account info
    account = trading_client.get_account()
    print(f"Account: {account.account_number}")
    print(f"Portfolio Value: ${float(account.portfolio_value):,.2f}")
    print(f"Buying Power: ${float(account.buying_power):,.2f}")

    # Get transactions
    days_back = 30
    print(f"\n⏳ Fetching transactions from last {days_back} days...")

    orders = get_all_orders(days_back)
    activities = get_account_activities(days_back)

    print(f"✅ Found {len(orders)} orders")
    print(f"✅ Found {len(activities)} account activities")

    # Analyze
    stats = analyze_transactions(orders, activities)

    # Display reports
    print_transaction_summary(stats, days_back)
    print_order_history(orders, limit=50)
    print_activity_log(activities, limit=30)
    print_by_symbol_analysis(stats)

    # Export option
    print("\n" + "="*100)
    export = input("💾 Export full transaction history to CSV? (y/n): ").strip().lower()
    if export == 'y':
        export_to_csv(orders)

    print("\n" + "="*100)
    print("✅ TRANSACTION HISTORY REPORT COMPLETE")
    print("="*100 + "\n")

if __name__ == "__main__":
    main()
