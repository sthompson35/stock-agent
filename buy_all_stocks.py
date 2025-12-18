#!/usr/bin/env python3
"""
ON-DEMAND STOCK BUYER - Buy all available stocks with smart allocation
Shuffle and deploy capital across entire watchlist instantly
"""

import os
import random
import time
from datetime import datetime

from alpaca.data.historical import StockHistoricalDataClient
from alpaca.data.requests import StockLatestQuoteRequest
from alpaca.trading.client import TradingClient
from alpaca.trading.enums import OrderSide, TimeInForce
from alpaca.trading.requests import MarketOrderRequest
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

# Comprehensive stock universe
STOCK_UNIVERSE = [
    # Tech Giants
    'AAPL', 'MSFT', 'GOOGL', 'AMZN', 'META', 'NVDA', 'TSLA',
    # Cloud & Software
    'CRM', 'ORCL', 'ADBE', 'NOW', 'SNOW', 'WDAY', 'ZS', 'DDOG',
    # Semiconductors
    'AMD', 'INTC', 'AVGO', 'QCOM', 'MU', 'AMAT',
    # Finance
    'JPM', 'BAC', 'GS', 'MS', 'C', 'V', 'MA', 'PYPL', 'SQ',
    # Healthcare
    'JNJ', 'UNH', 'PFE', 'ABBV', 'TMO', 'DHR', 'ABT',
    # Consumer
    'WMT', 'HD', 'NKE', 'SBUX', 'MCD', 'COST', 'TGT',
    # Energy
    'XOM', 'CVX', 'EOG', 'SLB', 'OXY', 'COP',
    # Industrial
    'GE', 'CAT', 'BA', 'MMM', 'HON',
    # ETFs
    'SPY', 'QQQ', 'VOO', 'VTI', 'IWM', 'VGT', 'VUG',
    # Dividend
    'SCHD', 'JEPI', 'JEPQ', 'O', 'QYLD', 'VNQ', 'IYR', 'XLRE',
    # Entertainment
    'DIS', 'NFLX', 'SPOT', 'RBLX',
    # Other
    'BRK.B', 'PG', 'KO', 'PEP', 'COIN', 'FTNT'
]

def get_current_positions():
    """Get currently held positions"""
    try:
        positions = trading_client.get_all_positions()
        return {pos.symbol: float(pos.qty) for pos in positions}
    except Exception as e:
        print(f"⚠️  Error getting positions: {e}")
        return {}

def get_stock_price(symbol):
    """Get current stock price"""
    try:
        request = StockLatestQuoteRequest(symbol_or_symbols=symbol)
        quotes = data_client.get_stock_latest_quote(request)
        if symbol in quotes:
            return float(quotes[symbol].ask_price)
    except:
        pass
    return None

def calculate_allocation(buying_power, num_stocks, strategy='equal'):
    """Calculate capital allocation per stock"""
    if strategy == 'equal':
        return buying_power / num_stocks
    elif strategy == 'conservative':
        return min(buying_power / num_stocks, 2000)  # Max $2K per stock
    elif strategy == 'aggressive':
        return buying_power / (num_stocks * 0.7)  # Use more capital
    else:
        return buying_power / num_stocks

def buy_stock(symbol, dollar_amount):
    """Place market order to buy stock"""
    try:
        market_order_data = MarketOrderRequest(
            symbol=symbol,
            notional=dollar_amount,
            side=OrderSide.BUY,
            time_in_force=TimeInForce.DAY
        )

        order = trading_client.submit_order(order_data=market_order_data)
        return order
    except Exception as e:
        print(f"❌ Error buying {symbol}: {e}")
        return None

def main():
    print("\n" + "="*100)
    print("🚀 ON-DEMAND STOCK BUYER - DEPLOY CAPITAL ACROSS ALL STOCKS")
    print("="*100)
    print(f"Generated: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n")

    # Get account info
    account = trading_client.get_account()
    buying_power = float(account.buying_power)
    portfolio_value = float(account.portfolio_value)

    print(f"💰 Portfolio Value: ${portfolio_value:,.2f}")
    print(f"💵 Buying Power: ${buying_power:,.2f}")

    if buying_power < 100:
        print("\n⚠️  Insufficient buying power (need at least $100)")
        return

    # Get current positions
    current_positions = get_current_positions()
    print(f"📊 Current Positions: {len(current_positions)}")

    # Filter available stocks (not currently held)
    available_stocks = [s for s in STOCK_UNIVERSE if s not in current_positions]

    print(f"🎯 Available Stocks: {len(available_stocks)}")
    print(f"📋 Total Stock Universe: {len(STOCK_UNIVERSE)}")

    # User selection
    print("\n" + "="*100)
    print("📊 DEPLOYMENT OPTIONS")
    print("="*100)
    print("\n1. Buy ALL available stocks (equal allocation)")
    print("2. Buy TOP 10 stocks (shuffled randomly)")
    print("3. Buy TOP 20 stocks (shuffled randomly)")
    print("4. Buy TOP 30 stocks (shuffled randomly)")
    print("5. Buy CUSTOM number of stocks")
    print("6. Buy stocks from specific sector")

    choice = input("\nSelect option (1-6): ").strip()

    # Determine stocks to buy
    stocks_to_buy = []

    if choice == '1':
        stocks_to_buy = available_stocks
    elif choice == '2':
        stocks_to_buy = random.sample(available_stocks, min(10, len(available_stocks)))
    elif choice == '3':
        stocks_to_buy = random.sample(available_stocks, min(20, len(available_stocks)))
    elif choice == '4':
        stocks_to_buy = random.sample(available_stocks, min(30, len(available_stocks)))
    elif choice == '5':
        num = int(input("How many stocks to buy? "))
        stocks_to_buy = random.sample(available_stocks, min(num, len(available_stocks)))
    elif choice == '6':
        print("\nSectors:")
        print("1. Tech  2. Finance  3. Healthcare  4. Consumer  5. Energy  6. ETFs")
        sector_choice = input("Select sector (1-6): ").strip()

        sector_map = {
            '1': ['AAPL', 'MSFT', 'GOOGL', 'AMZN', 'META', 'NVDA', 'TSLA', 'CRM', 'ORCL'],
            '2': ['JPM', 'BAC', 'GS', 'MS', 'C', 'V', 'MA', 'PYPL'],
            '3': ['JNJ', 'UNH', 'PFE', 'ABBV', 'TMO', 'DHR', 'ABT'],
            '4': ['WMT', 'HD', 'NKE', 'SBUX', 'MCD', 'COST'],
            '5': ['XOM', 'CVX', 'EOG', 'SLB', 'OXY', 'COP'],
            '6': ['SPY', 'QQQ', 'VOO', 'VTI', 'IWM', 'VGT', 'SCHD', 'JEPI']
        }

        sector_stocks = sector_map.get(sector_choice, [])
        stocks_to_buy = [s for s in sector_stocks if s in available_stocks]
    else:
        print("Invalid choice!")
        return

    if not stocks_to_buy:
        print("\n⚠️  No stocks selected or all already owned!")
        return

    # Allocation strategy
    print("\n" + "="*100)
    print("ALLOCATION STRATEGY")
    print("="*100)
    print("\n1. Equal allocation (divide equally)")
    print("2. Conservative ($2K max per stock)")
    print("3. Aggressive (use more capital)")

    alloc_choice = input("\nSelect strategy (1-3): ").strip()
    strategy_map = {'1': 'equal', '2': 'conservative', '3': 'aggressive'}
    strategy = strategy_map.get(alloc_choice, 'equal')

    # Calculate capital deployment
    max_to_deploy = min(buying_power * 0.95, 50000)  # Use 95% or max $50K
    per_stock = calculate_allocation(max_to_deploy, len(stocks_to_buy), strategy)

    print("\n📊 Deployment Plan:")
    print(f"   Stocks to Buy: {len(stocks_to_buy)}")
    print(f"   Capital to Deploy: ${max_to_deploy:,.2f}")
    print(f"   Per Stock: ${per_stock:,.2f}")
    print(f"   Strategy: {strategy.upper()}")

    # Confirm
    print("\n" + "="*100)
    confirm = input(f"🚀 Deploy ${max_to_deploy:,.2f} across {len(stocks_to_buy)} stocks? (yes/no): ").strip().lower()

    if confirm != 'yes':
        print("\n❌ Deployment canceled")
        return

    # Execute buys
    print("\n" + "="*100)
    print("💰 EXECUTING BUY ORDERS")
    print("="*100 + "\n")

    successful_orders = []
    failed_orders = []

    for i, symbol in enumerate(stocks_to_buy, 1):
        print(f"[{i}/{len(stocks_to_buy)}] Buying {symbol}...")

        # Get current price
        price = get_stock_price(symbol)
        if price:
            shares = int(per_stock / price)
            if shares > 0:
                print(f"   Price: ${price:.2f} | Shares: {shares} | Value: ${shares * price:,.2f}")

                order = buy_stock(symbol, per_stock)

                if order:
                    print(f"   ✅ Order placed - ID: {order.id}")
                    successful_orders.append({
                        'symbol': symbol,
                        'amount': per_stock,
                        'order_id': order.id
                    })
                else:
                    print("   ❌ Order failed")
                    failed_orders.append(symbol)
            else:
                print("   ⚠️  Skipped (insufficient allocation)")
                failed_orders.append(symbol)
        else:
            print("   ❌ Unable to get price")
            failed_orders.append(symbol)

        time.sleep(0.3)  # Rate limiting

    # Summary
    print("\n" + "="*100)
    print("📊 DEPLOYMENT SUMMARY")
    print("="*100)
    print(f"\n✅ Successful Orders: {len(successful_orders)}")
    print(f"❌ Failed Orders: {len(failed_orders)}")

    if successful_orders:
        total_deployed = sum(o['amount'] for o in successful_orders)
        print(f"💰 Total Capital Deployed: ${total_deployed:,.2f}")

        print("\n📋 Successful Purchases:")
        for order in successful_orders:
            print(f"   {order['symbol']:<8} ${order['amount']:>8,.2f}")

    if failed_orders:
        print(f"\n⚠️  Failed: {', '.join(failed_orders)}")

    print("\n" + "="*100)
    print("🎯 DEPLOYMENT COMPLETE - CHECK YOUR PORTFOLIO!")
    print("="*100 + "\n")

if __name__ == "__main__":
    main()
