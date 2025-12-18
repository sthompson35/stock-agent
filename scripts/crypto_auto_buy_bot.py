#!/usr/bin/env python3
"""
CRYPTO AUTO-BUY BOT - Automatically buys crypto when momentum turns positive
Monitors crypto markets and triggers buy orders when momentum flips green
"""

import os
import time
from collections import defaultdict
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

# Configuration
CRYPTO_WATCHLIST = [
    'BTC/USD', 'ETH/USD', 'SOL/USD', 'DOGE/USD',
    'AVAX/USD', 'LTC/USD', 'BCH/USD', 'LINK/USD',
    'UNI/USD', 'AAVE/USD', 'SHIB/USD'
]

CONFIG = {
    'scan_interval_seconds': 300,  # 5 minutes
    'momentum_threshold_pct': 0.5,  # Buy when momentum > 0.5%
    'momentum_lookback_hours': 6,   # Calculate momentum over 6 hours
    'allocation_per_crypto': 1000,  # $1000 per crypto
    'max_positions': 8,              # Max 8 crypto positions
    'min_volume_threshold': 50,     # Minimum volume to trade
    'cooldown_minutes': 60,         # Wait 60 min between buys of same crypto
}

# Track momentum history and last buy times
momentum_history = defaultdict(list)
last_buy_time = {}
bought_symbols = set()

def get_crypto_momentum(symbol, hours=6):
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
                'momentum': momentum_pct,
                'volume': volume,
                'first_price': first_price,
                'timestamp': datetime.now()
            }
    except Exception as e:
        print(f"⚠️  Error getting data for {symbol}: {e}")

    return None

def get_current_positions():
    """Get current crypto positions"""
    try:
        positions = trading_client.get_all_positions()
        crypto_positions = [p for p in positions if 'USD' in p.symbol and len(p.symbol) <= 7]
        return len(crypto_positions)
    except Exception as e:
        print(f"⚠️  Error getting positions: {e}")
        return 0

def check_cooldown(symbol):
    """Check if symbol is in cooldown period"""
    if symbol not in last_buy_time:
        return True

    time_since_buy = datetime.now() - last_buy_time[symbol]
    cooldown_period = timedelta(minutes=CONFIG['cooldown_minutes'])

    return time_since_buy > cooldown_period

def buy_crypto(symbol, dollar_amount):
    """Place market order to buy crypto"""
    try:
        base_symbol = symbol.replace('/USD', 'USD')

        market_order_data = MarketOrderRequest(
            symbol=base_symbol,
            notional=dollar_amount,
            side=OrderSide.BUY,
            time_in_force=TimeInForce.GTC
        )

        order = trading_client.submit_order(order_data=market_order_data)
        last_buy_time[symbol] = datetime.now()
        bought_symbols.add(symbol)

        return order
    except Exception as e:
        print(f"❌ Error buying {symbol}: {e}")
        return None

def detect_momentum_flip(symbol, current_momentum):
    """Detect if momentum has flipped from negative to positive"""
    history = momentum_history[symbol]

    # Need at least 2 data points
    if len(history) < 1:
        momentum_history[symbol].append(current_momentum)
        return False

    # Check if previous was negative and current is positive
    previous_momentum = history[-1]

    # Keep only last 10 readings
    if len(history) >= 10:
        momentum_history[symbol] = history[-9:]

    momentum_history[symbol].append(current_momentum)

    # Momentum flip detected: was negative, now positive and above threshold
    if (previous_momentum < 0 and
        current_momentum > CONFIG['momentum_threshold_pct']):
        return True

    return False

def scan_and_trade():
    """Scan crypto markets and execute trades on momentum flips"""
    print(f"\n{'='*80}")
    print(f"🔍 CRYPTO MOMENTUM SCAN - {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    print(f"{'='*80}\n")

    # Get account status
    account = trading_client.get_account()
    buying_power = float(account.buying_power)
    current_positions = get_current_positions()

    print(f"💰 Buying Power: ${buying_power:,.2f}")
    print(f"📊 Current Crypto Positions: {current_positions}/{CONFIG['max_positions']}")
    print(f"🎯 Momentum Threshold: >{CONFIG['momentum_threshold_pct']}%")
    print(f"⏱️  Lookback Period: {CONFIG['momentum_lookback_hours']} hours\n")

    if current_positions >= CONFIG['max_positions']:
        print(f"⚠️  Max positions reached ({CONFIG['max_positions']})")
        return

    if buying_power < CONFIG['allocation_per_crypto']:
        print(f"⚠️  Insufficient buying power (need ${CONFIG['allocation_per_crypto']})")
        return

    # Scan all cryptos
    opportunities = []

    print(f"{'SYMBOL':<12} {'PRICE':<12} {'MOMENTUM':<12} {'VOLUME':<12} {'STATUS':<20}")
    print("-"*80)

    for symbol in CRYPTO_WATCHLIST:
        data = get_crypto_momentum(symbol, CONFIG['momentum_lookback_hours'])

        if not data:
            print(f"{symbol:<12} {'N/A':<12} {'N/A':<12} {'N/A':<12} {'No data':<20}")
            continue

        momentum = data['momentum']
        price = data['current_price']
        volume = data['volume']

        # Determine status
        status = ""
        if symbol in bought_symbols:
            status = "✅ Already bought"
        elif not check_cooldown(symbol):
            mins_left = CONFIG['cooldown_minutes'] - int((datetime.now() - last_buy_time[symbol]).seconds / 60)
            status = f"⏳ Cooldown ({mins_left}m)"
        elif momentum > CONFIG['momentum_threshold_pct']:
            if detect_momentum_flip(symbol, momentum):
                status = "🚀 MOMENTUM FLIP!"
                opportunities.append(data)
            else:
                status = "📈 Positive (watching)"
        else:
            status = "⏸️  Negative"

        # Color code momentum
        mom_str = f"{momentum:+.2f}%"

        print(f"{symbol:<12} ${price:<11,.2f} {mom_str:<12} {volume:<12,.0f} {status:<20}")

    # Execute buys on momentum flips
    if opportunities:
        print(f"\n{'='*80}")
        print(f"🎯 DETECTED {len(opportunities)} MOMENTUM FLIP(S) - EXECUTING BUYS")
        print(f"{'='*80}\n")

        for data in opportunities:
            if current_positions >= CONFIG['max_positions']:
                print("⚠️  Max positions reached, skipping remaining opportunities")
                break

            if buying_power < CONFIG['allocation_per_crypto']:
                print("⚠️  Insufficient buying power, skipping remaining opportunities")
                break

            symbol = data['symbol']
            print(f"💎 Buying {symbol}")
            print(f"   Price: ${data['current_price']:,.2f}")
            print(f"   Momentum: {data['momentum']:+.2f}%")
            print(f"   Amount: ${CONFIG['allocation_per_crypto']:,.2f}")

            order = buy_crypto(symbol, CONFIG['allocation_per_crypto'])

            if order:
                print(f"   ✅ Order placed - ID: {order.id}\n")
                current_positions += 1
                buying_power -= CONFIG['allocation_per_crypto']
            else:
                print("   ❌ Order failed\n")

            time.sleep(0.5)
    else:
        print("\n⏸️  No momentum flips detected - continuing to monitor...")

def main():
    print("\n" + "="*80)
    print("🤖 CRYPTO AUTO-BUY BOT STARTING")
    print("="*80)
    print("\n⚙️  Configuration:")
    print(f"   Scan Interval: {CONFIG['scan_interval_seconds']}s ({CONFIG['scan_interval_seconds']//60} minutes)")
    print(f"   Momentum Threshold: >{CONFIG['momentum_threshold_pct']}%")
    print(f"   Lookback Period: {CONFIG['momentum_lookback_hours']} hours")
    print(f"   Allocation Per Crypto: ${CONFIG['allocation_per_crypto']:,.2f}")
    print(f"   Max Positions: {CONFIG['max_positions']}")
    print(f"   Cooldown Period: {CONFIG['cooldown_minutes']} minutes")
    print(f"\n📡 Monitoring {len(CRYPTO_WATCHLIST)} cryptocurrencies...")
    print("🎯 Auto-buying when momentum flips from negative to positive!")
    print("\n⏸️  Press Ctrl+C to stop\n")

    iteration = 0

    try:
        while True:
            iteration += 1
            print(f"\n{'#'*80}")
            print(f"# ITERATION {iteration}")
            print(f"{'#'*80}")

            scan_and_trade()

            print(f"\n⏳ Next scan in {CONFIG['scan_interval_seconds']}s...")
            print(f"{'='*80}")

            time.sleep(CONFIG['scan_interval_seconds'])

    except KeyboardInterrupt:
        print("\n\n" + "="*80)
        print("🛑 CRYPTO AUTO-BUY BOT STOPPED")
        print("="*80)

        if bought_symbols:
            print(f"\n✅ Bought {len(bought_symbols)} crypto(s) during this session:")
            for symbol in bought_symbols:
                print(f"   • {symbol}")
        else:
            print("\nℹ️  No purchases made during this session")

        print("\n👋 Bot terminated successfully\n")

if __name__ == "__main__":
    main()
