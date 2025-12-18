#!/usr/bin/env python3
"""
Check Order Status and Positions
"""

import os
import sys
from typing import List

# Add src to path for imports
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', 'src'))

from alpaca.trading.enums import QueryOrderStatus
from alpaca.trading.requests import GetOrdersRequest
from utils.helpers import APIError, get_logger, get_trading_client, safe_api_call

logger = get_logger(__name__)


def display_account_status(account) -> None:
    """Display account status information"""
    print(f"Account Status: {account.status}")
    print(f"Buying Power: ${float(account.buying_power):,.2f}")
    print(f"Cash: ${float(account.cash):,.2f}")
    print(f"Portfolio Value: ${float(account.portfolio_value):,.2f}")


def display_recent_orders(orders: List, limit: int = 20) -> None:
    """Display recent orders"""
    print("\n" + "="*70)
    print("RECENT ORDERS (Last 20)")
    print("="*70)

    if not orders:
        print("No recent orders found.")
        return

    for i, order in enumerate(orders[:limit], 1):
        status_icon = "✓" if order.status.value == "filled" else "⏳" if order.status.value in ["accepted", "pending_new", "new"] else "✗"
        print(f"\n{i}. {status_icon} {order.symbol} - {order.side.value.upper()}")
        print(f"   Qty: {order.qty} | Type: {order.type.value}")
        print(f"   Status: {order.status.value}")
        print(f"   Submitted: {order.submitted_at}")


def display_account_status(account) -> None:
    """Display account status information"""
    print(f"Account Status: {account.status}")
    print(f"Buying Power: ${float(account.buying_power):,.2f}")
    print(f"Cash: ${float(account.cash):,.2f}")
    print(f"Portfolio Value: ${float(account.portfolio_value):,.2f}")


def display_recent_orders(orders: List, limit: int = 20) -> None:
    """Display recent orders"""
    print("\n" + "="*70)
    print("RECENT ORDERS (Last 20)")
    print("="*70)

    if not orders:
        print("No recent orders found.")
        return

    for i, order in enumerate(orders[:limit], 1):
        status_icon = "✓" if order.status.value == "filled" else "⏳" if order.status.value in ["accepted", "pending_new", "new"] else "✗"
        print(f"\n{i}. {status_icon} {order.symbol} - {order.side.value.upper()}")
        print(f"   Qty: {order.qty} | Type: {order.type.value}")
        print(f"   Status: {order.status.value}")
        print(f"   Submitted: {order.submitted_at}")
        if order.filled_at:
            print(f"   Filled: {order.filled_at} @ ${float(order.filled_avg_price):.2f}")
        if order.canceled_at:
            print(f"   Canceled: {order.canceled_at}")


def display_positions(positions: List) -> None:
    """Display current positions"""
    print("\n" + "="*70)
    print("CURRENT POSITIONS")
    print("="*70)

    if not positions:
        print("\nNo open positions")
        return

    total_value = 0.0
    for pos in positions:
        print(f"\n📊 {pos.symbol}")
        print(f"   Qty: {pos.qty} shares")
        print(f"   Avg Entry: ${float(pos.avg_entry_price):.2f}")
        print(f"   Current Price: ${float(pos.current_price):.2f}")
        print(f"   Market Value: ${float(pos.market_value):,.2f}")
        print(f"   P/L: ${float(pos.unrealized_pl):,.2f} ({float(pos.unrealized_plpc)*100:+.2f}%)")
        total_value += float(pos.market_value)

    print(f"\n{'='*70}")
    print(f"Total Position Value: ${total_value:,.2f}")


def main() -> None:
    """Main function to check trading status"""
    try:
        trading_client = get_trading_client()

        print("="*70)
        print(" "*20 + "ORDER & POSITION STATUS")
        print("="*70)

        # Get account with retry logic
        account = safe_api_call(trading_client.get_account)
        display_account_status(account)

        # Get all recent orders with retry logic
        request_params = GetOrdersRequest(
            status=QueryOrderStatus.ALL,
            limit=20
        )
        orders = safe_api_call(trading_client.get_orders, filter=request_params)
        display_recent_orders(orders)

        # Get positions with retry logic
        positions = safe_api_call(trading_client.get_all_positions)
        display_positions(positions)

        print("\n" + "="*70)

    except APIError as e:
        logger.error(f"API error checking status: {str(e)}")
        print(f"API Error: {str(e)}")
    except Exception as e:
        logger.error(f"Unexpected error checking status: {str(e)}")
        print(f"Unexpected Error: {str(e)}")


if __name__ == "__main__":
    main()
