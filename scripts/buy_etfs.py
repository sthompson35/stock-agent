#!/usr/bin/env python3
"""
Buy ETFs - VOO, VTI, and other popular ETFs
"""

import os

import yfinance as yf
from alpaca.trading.client import TradingClient
from alpaca.trading.enums import OrderSide, TimeInForce
from alpaca.trading.requests import MarketOrderRequest
from dotenv import load_dotenv

load_dotenv()

print("="*70)
print(" "*20 + "BUY ETFs & INDEX FUNDS")
print("="*70)

# Initialize Alpaca client
api_key = os.getenv("ALPACA_PAPER_API_KEY")
api_secret = os.getenv("ALPACA_PAPER_API_SECRET")
trading_client = TradingClient(api_key, api_secret, paper=True)

# ETFs to buy with allocations
ETF_PORTFOLIO = {
    # Broad Market ETFs
    "VOO": 2000,    # Vanguard S&P 500 ETF - $2000
    "VTI": 2000,    # Vanguard Total Stock Market ETF - $2000

    # Other Popular ETFs
    "SPY": 1500,    # SPDR S&P 500 ETF Trust - $1500
    "QQQ": 1500,    # Invesco QQQ (Nasdaq-100) - $1500
    "IWM": 1000,    # iShares Russell 2000 (Small Cap) - $1000
    "VGT": 1000,    # Vanguard Information Technology ETF - $1000
    "VUG": 1000,    # Vanguard Growth ETF - $1000
    "SCHD": 1000,   # Schwab US Dividend Equity ETF - $1000
}

print("\n📊 ETF Portfolio Strategy:")
print("-" * 70)
print("Broad Market Exposure:")
print("  • VOO:  S&P 500 (Large Cap) - $2,000")
print("  • VTI:  Total US Stock Market - $2,000")
print("\nDiversification:")
print("  • SPY:  S&P 500 Alternative - $1,500")
print("  • QQQ:  Tech-Heavy Nasdaq 100 - $1,500")
print("  • IWM:  Small Cap Exposure - $1,000")
print("  • VGT:  Technology Sector - $1,000")
print("  • VUG:  Growth Stocks - $1,000")
print("  • SCHD: Dividend Focus - $1,000")
print("-" * 70)

# Get account info
account = trading_client.get_account()
print(f"\nAccount Buying Power: ${float(account.buying_power):,.2f}\n")

total_allocation = sum(ETF_PORTFOLIO.values())
print(f"Total Planned Investment: ${total_allocation:,.2f}\n")

if float(account.buying_power) < total_allocation:
    print("⚠️  Warning: Insufficient buying power for full allocation")
    print(f"   Available: ${float(account.buying_power):,.2f}")
    print(f"   Needed: ${total_allocation:,.2f}\n")

orders_placed = []

print("Placing Orders:")
print("=" * 70)

for symbol, allocation in ETF_PORTFOLIO.items():
    try:
        # Get current price
        ticker = yf.Ticker(symbol)
        current_price = ticker.history(period="1d")['Close'].iloc[-1]

        # Calculate quantity
        qty = int(allocation / current_price)

        if qty > 0:
            print(f"\n🟢 {symbol}: ${current_price:.2f}")

            # Get ETF info
            info = ticker.info
            etf_name = info.get('longName', 'N/A')
            print(f"   Name: {etf_name}")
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
            print(f"   Status: {order.status}")

            orders_placed.append({
                'symbol': symbol,
                'name': etf_name,
                'qty': qty,
                'price': current_price,
                'order_id': order.id
            })
        else:
            print(f"\n⚠️  {symbol}: Quantity too low at ${current_price:.2f}")

    except Exception as e:
        print(f"\n✗ {symbol}: Failed - {e}")

# Summary
print("\n" + "="*70)
print(" "*25 + "ORDER SUMMARY")
print("="*70)

if orders_placed:
    total_invested = sum(o['qty'] * o['price'] for o in orders_placed)
    print(f"\n✓ Successfully placed {len(orders_placed)} ETF orders:\n")
    for order in orders_placed:
        print(f"  • {order['symbol']}: {order['qty']} shares @ ${order['price']:.2f}")
        print(f"    {order['name'][:60]}")

    print(f"\n{'='*70}")
    print(f"Total ETF Investment: ${total_invested:,.2f}")

    # Updated account info
    account = trading_client.get_account()
    print(f"Remaining Buying Power: ${float(account.buying_power):,.2f}")
    print(f"Portfolio Value: ${float(account.portfolio_value):,.2f}")

    print("\n📈 Portfolio Diversification:")
    print("   • Individual Stocks: AAPL, MSFT, GOOGL, NVDA, TSLA")
    print(f"   • ETFs/Index Funds: {len(orders_placed)} different ETFs")
    print(f"   • Total Diversity: ~{len(orders_placed) + 5} positions")
else:
    print("\n⚠️  No orders were placed")

print("\n" + "="*70)
print("💡 Note: Mutual funds are not available through Alpaca.")
print("   ETFs provide similar diversification with better liquidity.")
print("\n📊 Monitor at: https://app.alpaca.markets/paper/dashboard")
print("="*70)
