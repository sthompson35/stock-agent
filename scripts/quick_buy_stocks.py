#!/usr/bin/env python3
"""
Quick Buy Stocks - Place market orders for multiple stocks
"""

import os

import yfinance as yf
from alpaca.trading.client import TradingClient
from alpaca.trading.enums import OrderSide, TimeInForce
from alpaca.trading.requests import MarketOrderRequest
from dotenv import load_dotenv

load_dotenv()

print("="*70)
print(" "*20 + "QUICK BUY STOCKS")
print("="*70)

# Initialize Alpaca client
api_key = os.getenv("ALPACA_PAPER_API_KEY")
api_secret = os.getenv("ALPACA_PAPER_API_SECRET")
trading_client = TradingClient(api_key, api_secret, paper=True)

# Stocks to buy
STOCKS = {
    "AAPL": 1000,   # $1000 worth
    "MSFT": 1000,   # $1000 worth
    "GOOGL": 1000,  # $1000 worth
    "NVDA": 1000    # $1000 worth
}

print(f"\nBuying {len(STOCKS)} stocks...")
print("Allocation: $1,000 per stock\n")

# Get account info
account = trading_client.get_account()
print(f"Account Buying Power: ${float(account.buying_power):,.2f}\n")

orders_placed = []

for symbol, allocation in STOCKS.items():
    try:
        # Get current price
        ticker = yf.Ticker(symbol)
        current_price = ticker.history(period="1d")['Close'].iloc[-1]

        # Calculate quantity
        qty = int(allocation / current_price)

        if qty > 0:
            print(f"🟢 {symbol}: ${current_price:.2f}")
            print(f"   Buying {qty} shares (≈${qty * current_price:.2f})...")

            # Place market order
            order_request = MarketOrderRequest(
                symbol=symbol,
                qty=qty,
                side=OrderSide.BUY,
                time_in_force=TimeInForce.DAY
            )

            order = trading_client.submit_order(order_request)

            print(f"   ✓ Order placed! Order ID: {order.id}")
            print(f"   Status: {order.status}\n")

            orders_placed.append({
                'symbol': symbol,
                'qty': qty,
                'price': current_price,
                'order_id': order.id
            })
        else:
            print(f"⚠ {symbol}: Quantity too low at ${current_price:.2f}\n")

    except Exception as e:
        print(f"✗ {symbol}: Failed - {e}\n")

# Summary
print("="*70)
print(" "*25 + "ORDER SUMMARY")
print("="*70)

if orders_placed:
    total_invested = sum(o['qty'] * o['price'] for o in orders_placed)
    print(f"\n✓ Successfully placed {len(orders_placed)} orders:")
    for order in orders_placed:
        print(f"  • {order['symbol']}: {order['qty']} shares @ ${order['price']:.2f}")

    print(f"\nTotal Investment: ${total_invested:,.2f}")

    # Updated account info
    account = trading_client.get_account()
    print(f"Remaining Buying Power: ${float(account.buying_power):,.2f}")
    print(f"Portfolio Value: ${float(account.portfolio_value):,.2f}")
else:
    print("\n⚠ No orders were placed")

print("\n" + "="*70)
print("Check your positions at: https://app.alpaca.markets/paper/dashboard")
print("="*70)
