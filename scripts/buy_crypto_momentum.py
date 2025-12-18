#!/usr/bin/env python3
"""
CRYPTO MOMENTUM BUYER - Deploy capital into high-moving cryptocurrencies
"""

import os
import time
from datetime import datetime, timedelta

from alpaca.data.historical import CryptoHistoricalDataClient
from alpaca.data.requests import CryptoBarsRequest
from alpaca.data.timeframe import TimeFrame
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

crypto_client = CryptoHistoricalDataClient()

# Top crypto assets to scan
CRYPTO_SYMBOLS = [
    'BTC/USD', 'ETH/USD', 'DOGE/USD', 'SHIB/USD',
    'MATIC/USD', 'AVAX/USD', 'SOL/USD', 'LTC/USD',
    'BCH/USD', 'LINK/USD', 'UNI/USD', 'AAVE/USD'
]

def get_crypto_momentum(symbol, hours=24):
    """Calculate momentum for crypto over specified hours"""
    try:
        end = datetime.now()
        start = end - timedelta(hours=hours)

        request_params = CryptoBarsRequest(
            symbol_or_symbols=symbol,
            timeframe=TimeFrame.Hour,
            start=start,
            end=end
        )

        bars = crypto_client.get_crypto_bars(request_params)

        if symbol in bars.data and len(bars.data[symbol]) >= 2:
            data = bars.data[symbol]
            first_price = float(data[0].close)
            last_price = float(data[-1].close)
            volume = sum(float(bar.volume) for bar in data)

            momentum_pct = ((last_price - first_price) / first_price) * 100

            return {
                'symbol': symbol,
                'current_price': last_price,
                'momentum_24h': momentum_pct,
                'volume_24h': volume,
                'first_price': first_price
            }
    except Exception as e:
        print(f"⚠️  Error getting data for {symbol}: {e}")

    return None

def buy_crypto(symbol, dollar_amount):
    """Place market order to buy crypto"""
    try:
        # Remove /USD suffix for order
        base_symbol = symbol.replace('/USD', 'USD')

        market_order_data = MarketOrderRequest(
            symbol=base_symbol,
            notional=dollar_amount,  # Dollar amount to spend
            side=OrderSide.BUY,
            time_in_force=TimeInForce.GTC
        )

        order = trading_client.submit_order(order_data=market_order_data)
        print(f"✅ BOUGHT ${dollar_amount} of {symbol} - Order ID: {order.id}")
        return order
    except Exception as e:
        print(f"❌ Error buying {symbol}: {e}")
        return None

def main():
    print("\n" + "="*80)
    print("🚀 CRYPTO MOMENTUM SCANNER - DEPLOYING CAPITAL")
    print("="*80 + "\n")

    # Get account info
    account = trading_client.get_account()
    buying_power = float(account.buying_power)

    print(f"💰 Buying Power: ${buying_power:,.2f}\n")

    if buying_power < 500:
        print("⚠️  Insufficient buying power for crypto trades")
        return

    # Scan all crypto for momentum
    print("📊 Scanning crypto momentum (24h)...\n")

    momentum_data = []
    for symbol in CRYPTO_SYMBOLS:
        print(f"   Scanning {symbol}...", end=' ')
        data = get_crypto_momentum(symbol)
        if data:
            momentum_data.append(data)
            print(f"✓ {data['momentum_24h']:+.2f}%")
        else:
            print("✗")
        time.sleep(0.2)  # Rate limiting

    if not momentum_data:
        print("\n❌ No crypto data available")
        return

    # Sort by momentum
    momentum_data.sort(key=lambda x: x['momentum_24h'], reverse=True)

    print("\n" + "="*80)
    print("🔥 TOP CRYPTO MOVERS (24H)")
    print("="*80)
    print(f"{'SYMBOL':<12} {'PRICE':<12} {'MOMENTUM':<12} {'VOLUME':<15}")
    print("-"*80)

    for data in momentum_data:
        print(f"{data['symbol']:<12} ${data['current_price']:<11,.2f} "
              f"{data['momentum_24h']:>+10.2f}% {data['volume_24h']:>14,.0f}")

    # Select top performers (positive momentum only)
    top_movers = [d for d in momentum_data if d['momentum_24h'] > 0][:5]

    if not top_movers:
        print("\n⚠️  No positive momentum cryptos found")
        return

    print("\n" + "="*80)
    print(f"💎 BUYING TOP {len(top_movers)} MOMENTUM CRYPTOS")
    print("="*80 + "\n")

    # Calculate allocation per crypto
    total_allocation = min(buying_power * 0.20, 10000)  # Use 20% or max $10k
    per_crypto = total_allocation / len(top_movers)

    print(f"📈 Total Allocation: ${total_allocation:,.2f}")
    print(f"💵 Per Crypto: ${per_crypto:,.2f}\n")

    # Execute buys
    successful_orders = []
    for data in top_movers:
        print(f"🎯 Buying {data['symbol']} - Momentum: {data['momentum_24h']:+.2f}%")
        order = buy_crypto(data['symbol'], per_crypto)
        if order:
            successful_orders.append({
                'symbol': data['symbol'],
                'amount': per_crypto,
                'momentum': data['momentum_24h'],
                'order_id': order.id
            })
        time.sleep(0.5)

    # Summary
    print("\n" + "="*80)
    print(f"✅ CRYPTO DEPLOYMENT COMPLETE - {len(successful_orders)}/{len(top_movers)} ORDERS FILLED")
    print("="*80 + "\n")

    if successful_orders:
        total_deployed = sum(o['amount'] for o in successful_orders)
        print(f"💰 Total Deployed: ${total_deployed:,.2f}\n")
        print("📊 Position Summary:")
        for order in successful_orders:
            print(f"   {order['symbol']:<12} ${order['amount']:>8,.2f}  ({order['momentum']:+.2f}% momentum)")

    print("\n🚀 CRYPTO POSITIONS ACTIVE - LET'S RIDE! 🌙\n")

if __name__ == "__main__":
    main()
