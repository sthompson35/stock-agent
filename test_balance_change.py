from alpaca.trading.client import TradingClient

# Use your actual API credentials
trading_client = TradingClient(
    'PKAEGUUPEG141U9THVUO',
    'P2uyAUFTVIrON2lPui03gigoNbFiKICj7Ck0lvex',
    paper=True  # Important: Use paper trading
)

# Get our account information.
account = trading_client.get_account()

# Check our current balance vs. our balance at the last market close
balance_change = float(account.equity) - float(account.last_equity)
print(f'Today\'s portfolio balance change: ${balance_change}')

# Additional details
print('\nPortfolio Details:')
print(f'  Current Equity: ${account.equity}')
print(f'  Last Equity: ${account.last_equity}')
print(f'  Change: ${balance_change:+,.2f}')
print(f'  Change %: {(balance_change / float(account.last_equity) * 100):+.2f}%' if float(account.last_equity) > 0 else '  Change %: N/A')
