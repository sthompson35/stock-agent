#!/usr/bin/env python3
"""
Cancel all TSLA orders to free up shares
"""

import os

from alpaca.trading.client import TradingClient
from alpaca.trading.enums import QueryOrderStatus
from alpaca.trading.requests import GetOrdersRequest
from dotenv import load_dotenv

load_dotenv()

print("="*60)
print(" "*20 + "CANCEL TSLA ORDERS")
print("="*60)

# Initialize Alpaca client
api_key = os.getenv("ALPACA_PAPER_API_KEY")
api_secret = os.getenv("ALPACA_PAPER_API_SECRET")
trading_client = TradingClient(api_key, api_secret, paper=True)

# Get all open TSLA orders
request_params = GetOrdersRequest(
    status=QueryOrderStatus.OPEN,
    symbols=['TSLA']
)

orders = trading_client.get_orders(filter=request_params)
tsla_orders = [o for o in orders if o.symbol == 'TSLA']

print(f"Found {len(tsla_orders)} open TSLA orders")

if not tsla_orders:
    print("No open TSLA orders to cancel")
else:
    for order in tsla_orders:
        try:
            print(f"Cancelling order {order.id} for {order.qty} {order.symbol} {order.side.value}")
            trading_client.cancel_order_by_id(order.id)
            print("✅ Order cancelled successfully")
        except Exception as e:
            print(f"❌ Error cancelling order {order.id}: {e}")

print("\nDone!")
