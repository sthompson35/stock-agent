import json

from alpaca.trading.client import TradingClient

# Use your actual API credentials
trading_client = TradingClient(
    'PKAEGUUPEG141U9THVUO',
    'P2uyAUFTVIrON2lPui03gigoNbFiKICj7Ck0lvex',
    paper=True  # Important: Use paper trading
)

# Get our account information
account = trading_client.get_account()

# Convert account object to dictionary format
account_data = {
    "account_blocked": account.account_blocked,
    "account_number": account.account_number,
    "buying_power": str(account.buying_power),
    "cash": str(account.cash),
    "created_at": account.created_at.isoformat() if hasattr(account.created_at, 'isoformat') else str(account.created_at),
    "currency": account.currency,
    "crypto_status": str(account.crypto_status),
    "non_marginable_buying_power": str(account.non_marginable_buying_power),
    "accrued_fees": str(account.accrued_fees),
    "pending_transfer_in": "0",  # May not be available in all account types
    "pending_transfer_out": "0",  # May not be available in all account types
    "daytrade_count": str(account.daytrade_count),
    "daytrading_buying_power": str(account.daytrading_buying_power),
    "equity": str(account.equity),
    "id": str(account.id),
    "initial_margin": str(account.initial_margin),
    "last_equity": str(account.last_equity),
    "last_maintenance_margin": str(account.last_maintenance_margin),
    "long_market_value": str(account.long_market_value),
    "maintenance_margin": str(account.maintenance_margin),
    "multiplier": str(account.multiplier),
    "pattern_day_trader": account.pattern_day_trader,
    "portfolio_value": str(account.portfolio_value),
    "regt_buying_power": str(account.regt_buying_power),
    "short_market_value": str(account.short_market_value),
    "shorting_enabled": account.shorting_enabled,
    "sma": str(account.sma),
    "status": str(account.status),
    "trade_suspended_by_user": account.trade_suspended_by_user,
    "trading_blocked": account.trading_blocked,
    "transfers_blocked": account.transfers_blocked
}

# Print formatted JSON
print(json.dumps(account_data, indent=2))
