#!/usr/bin/env python3
"""
Buy NVDA Shares - Place market buy order for specified quantity
"""

import os

import yfinance as yf
from alpaca.trading.client import TradingClient
from alpaca.trading.enums import OrderSide, TimeInForce
from alpaca.trading.requests import MarketOrderRequest
from dotenv import load_dotenv

load_dotenv()

print("="*60)
print(" "*20 + "BUY NVDA SHARES")
print("="*60)

# Initialize Alpaca client
api_key = os.getenv("ALPACA_PAPER_API_KEY")
api_secret = os.getenv("ALPACA_PAPER_API_SECRET")
trading_client = TradingClient(api_key, api_secret, paper=True)

# Get account info
account = trading_client.get_account()
print(f"Account Buying Power: ${float(account.buying_power):,.2f}")
print(f"Portfolio Value: ${float(account.portfolio_value):,.2f}")

# Get current NVDA position
try:
    positions = trading_client.get_all_positions()
    nvda_position = next((p for p in positions if p.symbol == "NVDA"), None)
    if nvda_position:
        current_qty = int(nvda_position.qty)
        current_price = float(nvda_position.current_price)
        market_value = float(nvda_position.market_value)
        print(f"Current NVDA Position: {current_qty} shares @ ${current_price:.2f}")
        print(f"Market Value: ${market_value:.2f}")
    else:
        print("No current NVDA position")
        current_qty = 0
except Exception as e:
    print(f"Error getting NVDA position: {e}")
    current_qty = 0

# Buy parameters
symbol = "NVDA"
qty_to_buy = 50

print(f"\nBuying {qty_to_buy} shares of {symbol}...")

try:
    # Get current price from yfinance
    ticker = yf.Ticker(symbol)
    current_price = ticker.history(period="1d")['Close'].iloc[-1]
    estimated_cost = qty_to_buy * current_price

    print(f"Current {symbol} price: ${current_price:.2f}")
    print(f"Estimated cost: ${estimated_cost:,.2f}")

    if estimated_cost > float(account.buying_power):
        print(f"❌ Insufficient buying power! Need ${estimated_cost:,.2f}, have ${float(account.buying_power):,.2f}")
        exit(1)

    # Create market buy order
    market_order_data = MarketOrderRequest(
        symbol=symbol,
        qty=qty_to_buy,
        side=OrderSide.BUY,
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

    print(f"\nTotal NVDA shares after purchase: {current_qty + qty_to_buy}")
    print(f"Estimated new position value: ${(current_qty + qty_to_buy) * current_price:,.2f}")

except Exception as e:
    print(f"❌ Error placing buy order: {e}")
