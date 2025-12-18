#!/usr/bin/env python3
"""
Portfolio Rebalancing - Sell underperformers, buy winners
"""

import os

import yfinance as yf
from alpaca.trading.client import TradingClient
from alpaca.trading.enums import OrderSide, QueryOrderStatus, TimeInForce
from alpaca.trading.requests import GetOrdersRequest, MarketOrderRequest
from dotenv import load_dotenv

load_dotenv()

print("="*80)
print(" "*25 + "PORTFOLIO REBALANCING")
print("="*80)

# Initialize Alpaca client
api_key = os.getenv("ALPACA_PAPER_API_KEY")
api_secret = os.getenv("ALPACA_PAPER_API_SECRET")
trading_client = TradingClient(api_key, api_secret, paper=True)

# Get account info
account = trading_client.get_account()
print(f"Account Buying Power: ${float(account.buying_power):,.2f}")
print(f"Portfolio Value: ${float(account.portfolio_value):,.2f}")

# Get current positions
positions = trading_client.get_all_positions()

# Analyze positions and categorize
underperformers = []
winners = []
neutral = []

for pos in positions:
    pl_pct = float(pos.unrealized_plpc) * 100
    symbol = pos.symbol
    qty = int(pos.qty)
    current_price = float(pos.current_price)

    if pl_pct < -1.0:
        underperformers.append((symbol, qty, pl_pct, current_price))
    elif pl_pct > 1.0:
        winners.append((symbol, qty, pl_pct, current_price))
    else:
        neutral.append((symbol, qty, pl_pct, current_price))

print("\n📊 Portfolio Analysis:")
print(f"Underperformers (< -1%): {len(underperformers)} stocks")
print(f"Winners (> +1%): {len(winners)} stocks")
print(f"Neutral (-1% to +1%): {len(neutral)} stocks")

# Display underperformers
print("\n🔴 UNDERPERFORMERS TO SELL:")
total_sell_value = 0
for symbol, qty, pl_pct, price in sorted(underperformers, key=lambda x: x[2]):
    value = qty * price
    total_sell_value += value
    print(f"  {symbol}: {qty} shares @ ${price:.2f} = ${value:,.0f} (P/L: {pl_pct:+.2f}%)")

# Display winners
print("\n🟢 WINNERS TO ADD TO:")
for symbol, qty, pl_pct, price in sorted(winners, key=lambda x: x[2], reverse=True):
    value = qty * price
    print(f"  {symbol}: {qty} shares @ ${price:.2f} = ${value:,.0f} (P/L: {pl_pct:+.2f}%)")

print(f"\n💰 Total portfolio value in winners: ${sum(qty * price for _, qty, _, price in winners):,.0f}")
# Strategy: Sell bottom 5 underperformers, buy top 3 winners + some new high-flyers
sell_targets = sorted(underperformers, key=lambda x: x[2])[:5]  # Bottom 5
buy_targets = [
    ("SNOW", 2000),  # Add to Snowflake (top performer)
    ("TSLA", 2000),  # Add to Tesla (strong momentum)
    ("META", 1500),  # Add to Meta (AI growth)
    ("AVGO", 1500),  # Add to Broadcom (semiconductor)
    ("AMD", 1500),   # Add to AMD (chip maker)
    ("ORCL", 1000),  # Add to Oracle (cloud)
    ("NOW", 1000),   # Add to ServiceNow (enterprise software)
]

print("\n🎯 REBALANCING STRATEGY:")
print(f"Sell {len(sell_targets)} underperforming stocks")
print(f"Buy/add to {len(buy_targets)} high-performing stocks")

# Execute sells
print("\n📤 EXECUTING SELLS:")
total_proceeds = 0

for symbol, qty, pl_pct, price in sell_targets:
    print(f"Selling {qty} shares of {symbol} @ ${price:.2f} (P/L: {pl_pct:+.2f}%)")

    try:
        # Cancel any pending orders first
        request_params = GetOrdersRequest(
            status=QueryOrderStatus.OPEN,
            symbols=[symbol]
        )
        orders = trading_client.get_orders(filter=request_params)
        for order in orders:
            if order.symbol == symbol:
                trading_client.cancel_order_by_id(order.id)
                print(f"  Canceled pending order: {order.id}")

        # Place sell order
        market_order_data = MarketOrderRequest(
            symbol=symbol,
            qty=qty,
            side=OrderSide.SELL,
            time_in_force=TimeInForce.DAY
        )

        order = trading_client.submit_order(market_order_data)
        proceeds = qty * price
        total_proceeds += proceeds
        print(f"  ✅ Sell order placed: {order.id} (${proceeds:,.0f} proceeds)")

    except Exception as e:
        print(f"  ❌ Error selling {symbol}: {e}")

print(f"\n💰 Expected proceeds from sales: ${total_proceeds:,.0f}")

# Execute buys
print("\n📥 EXECUTING BUYS:")
total_invested = 0

for symbol, allocation in buy_targets:
    try:
        # Get current price
        ticker = yf.Ticker(symbol)
        current_price = ticker.history(period="1d")['Close'].iloc[-1]
        qty = int(allocation / current_price)

        if qty > 0:
            print(f"Buying {qty} shares of {symbol} @ ${current_price:.2f} (${allocation} allocation)")

            market_order_data = MarketOrderRequest(
                symbol=symbol,
                qty=qty,
                side=OrderSide.BUY,
                time_in_force=TimeInForce.DAY
            )

            order = trading_client.submit_order(market_order_data)
            total_invested += allocation
            print(f"  ✅ Buy order placed: {order.id}")
        else:
            print(f"  ⚠️  Insufficient allocation for {symbol}")

    except Exception as e:
        print(f"  ❌ Error buying {symbol}: {e}")

print(f"\n💸 Total invested in new positions: ${total_invested:,.0f}")
net_impact = total_proceeds - total_invested
print(f"Net cash impact: ${net_impact:,.0f}")

print("\n✅ PORTFOLIO REBALANCING COMPLETE!")
print("Strategy: Sold underperformers, invested in high-growth tech stocks")
print("Expected result: Improved portfolio momentum and reduced downside risk")
