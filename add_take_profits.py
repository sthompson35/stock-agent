import os

from alpaca.trading.client import TradingClient
from alpaca.trading.enums import OrderSide, TimeInForce
from alpaca.trading.requests import LimitOrderRequest
from dotenv import load_dotenv

load_dotenv()

client = TradingClient(
    api_key=os.getenv('ALPACA_PAPER_API_KEY'),
    secret_key=os.getenv('ALPACA_PAPER_API_SECRET'),
    paper=True
)

print('\n' + '='*80)
print('🟢 ADDING TAKE PROFIT TRIGGERS (+6%) TO ALL POSITIONS')
print('='*80 + '\n')

positions = client.get_all_positions()
print(f'Found {len(positions)} positions\n')

success = 0
errors = 0

for pos in positions:
    symbol = pos.symbol
    qty = float(pos.qty)
    entry = float(pos.avg_entry_price)

    # Calculate 6% take profit
    tp_price = round(entry * 1.06, 2)

    try:
        # Take Profit Limit Order
        limit = LimitOrderRequest(
            symbol=symbol,
            qty=qty,
            side=OrderSide.SELL,
            limit_price=tp_price,
            time_in_force=TimeInForce.GTC
        )
        tp_order = client.submit_order(limit)

        print(f'✅ {symbol:<8} Entry: ${entry:<8.2f} TP: ${tp_price:<8.2f} (+6%)')
        success += 1
    except Exception as e:
        error_msg = str(e)
        if 'held_for_orders' in error_msg:
            print(f'⚠️  {symbol:<8} TP already exists (shares reserved)')
        else:
            print(f'❌ {symbol}: {error_msg[:60]}')
        errors += 1

print('\n' + '='*80)
print(f'📊 RESULTS: ✅ {success} TP Set | ❌ {errors} Errors/Skipped')
print('🛡️  FULL PROTECTION: STOP LOSS + TAKE PROFIT!')
print('='*80 + '\n')
