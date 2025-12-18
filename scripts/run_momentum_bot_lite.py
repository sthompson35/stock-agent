#!/usr/bin/env python3
"""
Lightweight Momentum Trading Bot
Fast startup without heavy ML dependencies - focused on technical analysis only
"""

import os
import time
from datetime import datetime

from dotenv import load_dotenv

# Load environment
load_dotenv()

print("="*70)
print(" "*20 + "MOMENTUM TRADING BOT")
print("="*70)
print(f"Started: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n")

import yfinance as yf
from alpaca.data.historical import StockHistoricalDataClient

# Setup
from alpaca.trading.client import TradingClient
from alpaca.trading.enums import OrderSide, TimeInForce
from alpaca.trading.requests import MarketOrderRequest

# Initialize clients
api_key = os.getenv("ALPACA_PAPER_API_KEY")
api_secret = os.getenv("ALPACA_PAPER_API_SECRET")

trading_client = TradingClient(api_key, api_secret, paper=True)
data_client = StockHistoricalDataClient(api_key, api_secret)

# Configuration
SYMBOLS = ["AAPL", "MSFT", "GOOGL", "NVDA", "TSLA"]
LOOKBACK_PERIOD = 20
ROC_THRESHOLD = 2.0  # Rate of change threshold (%)
MA_PERIOD = 50
MAX_POSITION_SIZE = 1000.0
STOP_LOSS_PCT = 0.03
TAKE_PROFIT_PCT = 0.06
UPDATE_INTERVAL = 300  # 5 minutes

print(f"Trading Symbols: {', '.join(SYMBOLS)}")
print(f"Max Position Size: ${MAX_POSITION_SIZE:,.2f}")
print(f"Stop Loss: {STOP_LOSS_PCT*100}% | Take Profit: {TAKE_PROFIT_PCT*100}%")
print(f"Update Interval: {UPDATE_INTERVAL}s")
print("="*70)

def get_account_info():
    """Get account information"""
    account = trading_client.get_account()
    return {
        'buying_power': float(account.buying_power),
        'cash': float(account.cash),
        'portfolio_value': float(account.portfolio_value)
    }

def get_positions():
    """Get current positions"""
    positions = trading_client.get_all_positions()
    return {pos.symbol: {
        'qty': float(pos.qty),
        'avg_entry': float(pos.avg_entry_price),
        'current_price': float(pos.current_price),
        'market_value': float(pos.market_value),
        'unrealized_pl': float(pos.unrealized_pl),
        'unrealized_plpc': float(pos.unrealized_plpc)
    } for pos in positions}

def calculate_momentum_signal(symbol):
    """Calculate momentum signal for a symbol"""
    try:
        # Fetch historical data
        ticker = yf.Ticker(symbol)
        hist = ticker.history(period=f"{LOOKBACK_PERIOD+MA_PERIOD}d")

        if len(hist) < MA_PERIOD:
            return None, "Insufficient data"

        # Calculate indicators
        current_price = hist['Close'].iloc[-1]
        past_price = hist['Close'].iloc[-LOOKBACK_PERIOD]
        roc = ((current_price - past_price) / past_price) * 100

        # Moving average
        ma = hist['Close'].rolling(window=MA_PERIOD).mean().iloc[-1]

        # Volume trend
        avg_volume = hist['Volume'].mean()
        current_volume = hist['Volume'].iloc[-1]
        volume_ratio = current_volume / avg_volume

        # Generate signal
        signal = None
        reason = ""

        if roc > ROC_THRESHOLD and current_price > ma and volume_ratio > 1.2:
            signal = "BUY"
            reason = f"Strong momentum: ROC={roc:.2f}%, Price > MA({MA_PERIOD}), Volume up {volume_ratio:.1f}x"
        elif roc < -ROC_THRESHOLD and current_price < ma:
            signal = "SELL"
            reason = f"Weak momentum: ROC={roc:.2f}%, Price < MA({MA_PERIOD})"
        else:
            reason = f"Neutral: ROC={roc:.2f}%, MA={ma:.2f}, Vol={volume_ratio:.1f}x"

        return {
            'signal': signal,
            'price': current_price,
            'roc': roc,
            'ma': ma,
            'volume_ratio': volume_ratio,
            'reason': reason
        }, None

    except Exception as e:
        return None, str(e)

def check_stop_loss_take_profit(positions):
    """Check positions for stop loss or take profit"""
    for symbol, pos in positions.items():
        pl_pct = pos['unrealized_plpc']

        if pl_pct <= -STOP_LOSS_PCT:
            print(f"\n🔴 STOP LOSS triggered for {symbol}: {pl_pct*100:.2f}%")
            print(f"   Selling {pos['qty']} shares...")
            try:
                order = MarketOrderRequest(
                    symbol=symbol,
                    qty=pos['qty'],
                    side=OrderSide.SELL,
                    time_in_force=TimeInForce.DAY
                )
                trading_client.submit_order(order)
                print("   ✓ Stop loss order placed")
            except Exception as e:
                print(f"   ✗ Error: {e}")

        elif pl_pct >= TAKE_PROFIT_PCT:
            print(f"\n🟢 TAKE PROFIT triggered for {symbol}: {pl_pct*100:.2f}%")
            print(f"   Selling {pos['qty']} shares...")
            try:
                order = MarketOrderRequest(
                    symbol=symbol,
                    qty=pos['qty'],
                    side=OrderSide.SELL,
                    time_in_force=TimeInForce.DAY
                )
                trading_client.submit_order(order)
                print("   ✓ Take profit order placed")
            except Exception as e:
                print(f"   ✗ Error: {e}")

def run_strategy():
    """Run the momentum trading strategy"""
    iteration = 0

    while True:
        iteration += 1
        print(f"\n{'='*70}")
        print(f"Iteration #{iteration} - {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
        print(f"{'='*70}")

        # Get account info
        account = get_account_info()
        print(f"\nAccount: Cash=${account['cash']:,.2f} | "
              f"Portfolio=${account['portfolio_value']:,.2f} | "
              f"Buying Power=${account['buying_power']:,.2f}")

        # Get current positions
        positions = get_positions()
        if positions:
            print(f"\nOpen Positions: {len(positions)}")
            for symbol, pos in positions.items():
                print(f"  • {symbol}: {pos['qty']} shares @ ${pos['avg_entry']:.2f} "
                      f"→ ${pos['current_price']:.2f} "
                      f"({pos['unrealized_plpc']*100:+.2f}%)")
        else:
            print("\nNo open positions")

        # Check stop loss / take profit
        if positions:
            check_stop_loss_take_profit(positions)

        # Analyze symbols
        print(f"\nAnalyzing {len(SYMBOLS)} symbols...")
        for symbol in SYMBOLS:
            analysis, error = calculate_momentum_signal(symbol)

            if error:
                print(f"  ✗ {symbol}: {error}")
                continue

            signal = analysis['signal']
            price = analysis['price']
            reason = analysis['reason']

            if signal == "BUY":
                # Check if we already have a position
                if symbol in positions:
                    print(f"  ⊙ {symbol} ${price:.2f}: {reason} (already holding)")
                else:
                    print(f"  🟢 {symbol} ${price:.2f}: {reason}")

                    # Calculate position size
                    qty = int(MAX_POSITION_SIZE / price)
                    if qty > 0 and qty * price <= account['buying_power']:
                        print(f"     → Placing BUY order for {qty} shares...")
                        try:
                            order = MarketOrderRequest(
                                symbol=symbol,
                                qty=qty,
                                side=OrderSide.BUY,
                                time_in_force=TimeInForce.DAY
                            )
                            trading_client.submit_order(order)
                            print("     ✓ Order placed successfully")
                        except Exception as e:
                            print(f"     ✗ Order failed: {e}")
                    else:
                        print("     ⊗ Insufficient buying power")

            elif signal == "SELL" and symbol in positions:
                print(f"  🔴 {symbol} ${price:.2f}: {reason}")
                print(f"     → Selling {positions[symbol]['qty']} shares...")
                try:
                    order = MarketOrderRequest(
                        symbol=symbol,
                        qty=positions[symbol]['qty'],
                        side=OrderSide.SELL,
                        time_in_force=TimeInForce.DAY
                    )
                    trading_client.submit_order(order)
                    print("     ✓ SELL order placed")
                except Exception as e:
                    print(f"     ✗ Order failed: {e}")

            else:
                print(f"  ⊙ {symbol} ${price:.2f}: {reason}")

        # Wait for next iteration
        print(f"\nNext update in {UPDATE_INTERVAL} seconds...")
        print("Press Ctrl+C to stop the bot")

        try:
            time.sleep(UPDATE_INTERVAL)
        except KeyboardInterrupt:
            print("\n\n" + "="*70)
            print(" "*25 + "BOT STOPPED")
            print("="*70)

            # Final summary
            account = get_account_info()
            positions = get_positions()

            print("\nFinal Account Status:")
            print(f"  Cash: ${account['cash']:,.2f}")
            print(f"  Portfolio Value: ${account['portfolio_value']:,.2f}")

            if positions:
                print(f"\n  Open Positions: {len(positions)}")
                for symbol, pos in positions.items():
                    print(f"    • {symbol}: {pos['qty']} shares "
                          f"(P/L: ${pos['unrealized_pl']:,.2f})")

            print("\nThank you for using Momentum Trading Bot!")
            print("="*70)
            break

# Run the bot
if __name__ == "__main__":
    try:
        run_strategy()
    except Exception as e:
        print(f"\n✗ Fatal error: {e}")
        import traceback
        traceback.print_exc()
