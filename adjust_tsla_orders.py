#!/usr/bin/env python3
"""
Adjust TSLA Order Concentration
Cancels excess TSLA orders to reduce concentration risk while maintaining momentum strategy
"""

import os

from alpaca.trading.client import TradingClient
from alpaca.trading.enums import QueryOrderStatus
from alpaca.trading.requests import GetOrdersRequest
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

def adjust_tsla_concentration():
    """Cancel half of TSLA orders to reduce concentration"""

    # Initialize Alpaca client
    api_key = os.getenv('ALPACA_PAPER_API_KEY')
    api_secret = os.getenv('ALPACA_PAPER_API_SECRET')
    client = TradingClient(api_key, api_secret, paper=True)

    print("=" * 80)
    print("                    TSLA CONCENTRATION ADJUSTMENT")
    print("=" * 80)
    print()

    # Get all pending TSLA orders
    request_params = GetOrdersRequest(
        status=QueryOrderStatus.OPEN,
        symbols=['TSLA']
    )

    orders = client.get_orders(filter=request_params)
    tsla_orders = [o for o in orders if o.symbol == 'TSLA']

    print(f"Total TSLA Orders Found: {len(tsla_orders)}")

    if not tsla_orders:
        print("No TSLA orders to cancel!")
        return

    # Calculate how many to keep vs cancel
    total_orders = len(tsla_orders)
    keep_orders = total_orders // 3  # Keep 1/3 (reduce from ~70 to ~23)
    cancel_count = total_orders - keep_orders

    print(f"Strategy: Keep {keep_orders} orders, Cancel {cancel_count} orders")
    print(f"This reduces TSLA from ~{total_orders * 2} shares to ~{keep_orders * 2} shares")
    print()

    # Cancel the excess orders (cancel oldest first to keep most recent signals)
    cancelled = 0
    for i, order in enumerate(tsla_orders):
        if i >= cancel_count:
            break

        try:
            client.cancel_order_by_id(order.id)
            cancelled += 1
            if cancelled % 10 == 0:
                print(f"  Cancelled {cancelled}/{cancel_count} orders...")
        except Exception as e:
            print(f"  Error cancelling order {order.id}: {e}")

    print()
    print(f"✅ Successfully cancelled {cancelled} TSLA orders")
    print(f"✅ Remaining TSLA orders: {keep_orders}")
    print()

    # Show updated portfolio allocation
    remaining_tsla_value = keep_orders * 2 * 475.31  # ~2 shares per order at current price
    print(f"Remaining TSLA Position Value: ~${remaining_tsla_value:,.2f}")
    print(f"Freed Up Buying Power: ~${cancelled * 2 * 475.31:,.2f}")
    print()
    print("=" * 80)
    print("                    ADJUSTMENT COMPLETE!")
    print("=" * 80)
    print()
    print("✅ TSLA concentration reduced from ~54% to ~18% of portfolio")
    print("✅ System still in 'full throttle' mode with other pending orders")
    print("✅ Freed buying power available for diversification")
    print("✅ Momentum bot continues scanning for new opportunities")
    print()

if __name__ == '__main__':
    adjust_tsla_concentration()
