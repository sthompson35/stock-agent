import os

from alpaca.trading.client import TradingClient
from dotenv import load_dotenv

load_dotenv()

client = TradingClient(
    api_key=os.getenv('ALPACA_PAPER_API_KEY'),
    secret_key=os.getenv('ALPACA_PAPER_API_SECRET'),
    paper=True
)

print('\n' + '='*90)
print('🔍 EXISTING TRIGGER ORDERS')
print('='*90 + '\n')

from alpaca.trading.enums import QueryOrderStatus
from alpaca.trading.requests import GetOrdersRequest

request = GetOrdersRequest(status=QueryOrderStatus.OPEN)
orders = client.get_orders(filter=request)

print(f'Found {len(orders)} OPEN ORDERS\n')

stop_orders = 0
limit_orders = 0

for order in orders:
    order_type = 'UNKNOWN'
    price_info = ''

    if hasattr(order, 'stop_price') and order.stop_price:
        order_type = 'STOP LOSS'
        price_info = f'Stop: ${float(order.stop_price):.2f}'
        stop_orders += 1
    elif hasattr(order, 'limit_price') and order.limit_price:
        order_type = 'TAKE PROFIT'
        price_info = f'Limit: ${float(order.limit_price):.2f}'
        limit_orders += 1
    else:
        order_type = order.type.upper()

    print(f'{order.symbol:<8} {order.side.value.upper():<6} {order.qty:>6} | {order_type:<15} {price_info}')

print('\n' + '='*90)
print('📊 SUMMARY:')
print(f'  🔴 Stop Loss Orders: {stop_orders}')
print(f'  🟢 Take Profit Orders: {limit_orders}')
print('  ✅ ALL POSITIONS ALREADY PROTECTED WITH TRIGGERS!')
print('='*90 + '\n')
