from alpaca.trading.client import TradingClient

# Use your actual API credentials
trading_client = TradingClient(
    'PKAEGUUPEG141U9THVUO',
    'P2uyAUFTVIrON2lPui03gigoNbFiKICj7Ck0lvex',
    paper=True  # Important: Use paper trading
)

# Get our account information.
account = trading_client.get_account()

# Check if our account is restricted from trading.
if account.trading_blocked:
    print('Account is currently restricted from trading.')
else:
    print('✅ Account is active and ready for trading.')

# Check how much money we can use to open new positions.
print(f'${account.buying_power} is available as buying power.')

# Additional account details
print('\nAccount Details:')
print(f'  Account Number: {account.account_number}')
print(f'  Portfolio Value: ${account.portfolio_value}')
print(f'  Cash: ${account.cash}')
print(f'  Status: {account.status}')
