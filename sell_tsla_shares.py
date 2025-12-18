#!/usr/bin/env python3
"""
Sell TSLA Shares - Place market sell order for specified quantity
"""

import os

from alpaca.trading.client import TradingClient
from alpaca.trading.enums import OrderSide, TimeInForce
from alpaca.trading.requests import MarketOrderRequest
from dotenv import load_dotenv

load_dotenv()

print("="*60)
print(" "*20 + "SELL TSLA SHARES")
print("="*60)

# Initialize Alpaca client
api_key = os.getenv("ALPACA_PAPER_API_KEY")
api_secret = os.getenv("ALPACA_PAPER_API_SECRET")
trading_client = TradingClient(api_key, api_secret, paper=True)

# Get account info
account = trading_client.get_account()
print(f"Account Buying Power: ${float(account.buying_power):,.2f}")

# Get current TSLA position
try:
    positions = trading_client.get_all_positions()
    tsla_position = next((p for p in positions if p.symbol == "TSLA"), None)
    if tsla_position:
        current_qty = int(tsla_position.qty)
        current_price = float(tsla_position.current_price)
        market_value = float(tsla_position.market_value)
        print(f"Current TSLA Position: {current_qty} shares @ ${current_price:.2f}")
        print(f"Market Value: ${market_value:.2f}")
    else:
        print("No TSLA position found")
        current_qty = 0
except Exception as e:
    print(f"Error getting TSLA position: {e}")
    current_qty = 0

# Sell parameters
symbol = "TSLA"
qty_to_sell = 20

if current_qty < qty_to_sell:
    print(f"❌ Error: You only have {current_qty} shares, cannot sell {qty_to_sell}")
    exit(1)

print(f"\nSelling {qty_to_sell} shares of {symbol}...")

try:
    # Create market sell order
    market_order_data = MarketOrderRequest(
        symbol=symbol,
        qty=qty_to_sell,
        side=OrderSide.SELL,
        time_in_force=TimeInForce.DAY
    )

    # Submit the order
    order = trading_client.submit_order(market_order_data)

    print("✅ Order submitted successfully!")
    print(f"Order ID: {order.id}")
    print(f"Symbol: {order.symbol}")
    print(f"Side: {order.side}")
    print(f"Quantity: {order.qty}")
    print(f"Type: {order.type}")
    print(f"Status: {order.status}")

    print(f"\nRemaining TSLA shares after sale: {current_qty - qty_to_sell}")

except Exception as e:
    print(f"❌ Error placing sell order: {e}")
