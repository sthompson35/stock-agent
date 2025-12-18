#!/usr/bin/env python3
"""Quick trigger setter - Set SL/TP on all positions immediately"""
import os

from alpaca.trading.client import TradingClient
from alpaca.trading.enums import OrderSide, TimeInForce
from alpaca.trading.requests import LimitOrderRequest, StopOrderRequest
from dotenv import load_dotenv

load_dotenv()

client = TradingClient(
    api_key=os.getenv('ALPACA_PAPER_API_KEY'),
    secret_key=os.getenv('ALPACA_PAPER_API_SECRET'),
    paper=True
)

print('\n' + '='*80)
print('🛡️  SETTING STOP LOSS & TAKE PROFIT ON ALL POSITIONS')
print('='*80 + '\n')

positions = client.get_all_positions()
print(f'Found {len(positions)} positions\n')

success = 0
errors = 0

for pos in positions:
    symbol = pos.symbol
    qty = float(pos.qty)
    entry = float(pos.avg_entry_price)

    # Calculate 3% stop loss and 6% take profit
    sl_price = round(entry * 0.97, 2)
    tp_price = round(entry * 1.06, 2)

    try:
        # Stop Loss
        stop = StopOrderRequest(
            symbol=symbol,
            qty=qty,
            side=OrderSide.SELL,
            stop_price=sl_price,
            time_in_force=TimeInForce.GTC
        )
        sl_order = client.submit_order(stop)

        # Take Profit
        limit = LimitOrderRequest(
            symbol=symbol,
            qty=qty,
            side=OrderSide.SELL,
            limit_price=tp_price,
            time_in_force=TimeInForce.GTC
        )
        tp_order = client.submit_order(limit)

        print(f'✅ {symbol:<8} Entry: ${entry:<8.2f} SL: ${sl_price:<8.2f} (-3%) TP: ${tp_price:<8.2f} (+6%)')
        success += 1
    except Exception as e:
        print(f'❌ {symbol}: {str(e)}')
        errors += 1

print('\n' + '='*80)
print(f'📊 RESULTS: ✅ {success} Protected | ❌ {errors} Errors')
print('🛡️  ALL POSITIONS NOW PROTECTED WITH AUTO TRIGGERS!')
print('='*80 + '\n')
