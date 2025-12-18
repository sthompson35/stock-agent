import json

from alpaca.trading.client import TradingClient

# Use your actual API credentials
trading_client = TradingClient(
    'PKAEGUUPEG141U9THVUO',
    'P2uyAUFTVIrON2lPui03gigoNbFiKICj7Ck0lvex',
    paper=True
)

# Get account information
account = trading_client.get_account()

# Define attribute descriptions
descriptions = {
    "id": "Account ID",
    "account_number": "Account number",
    "status": "Account status",
    "crypto_status": "Crypto enablement status",
    "currency": "Account currency",
    "cash": "Cash balance",
    "portfolio_value": "Total value of cash + holding positions",
    "non_marginable_buying_power": "Current available non-margin dollar buying power",
    "accrued_fees": "Fees collected",
    "pending_transfer_in": "Cash pending transfer in",
    "pending_transfer_out": "Cash pending transfer out",
    "pattern_day_trader": "Pattern day trader flag",
    "trade_suspended_by_user": "User-set trading suspension",
    "trading_blocked": "Trading blocked by system",
    "transfers_blocked": "Transfers blocked",
    "account_blocked": "Account activity prohibited",
    "created_at": "Account creation timestamp",
    "shorting_enabled": "Short selling permission",
    "long_market_value": "Real-time MtM value of all long positions",
    "short_market_value": "Real-time MtM value of all short positions",
    "equity": "cash + long_market_value + short_market_value",
    "last_equity": "Equity as of previous trading day at 16:00:00 ET",
    "multiplier": "Buying power multiplier (1=limited, 2=reg T, 4=PDT)",
    "buying_power": "Current available $ buying power",
    "initial_margin": "Reg T initial margin requirement",
    "maintenance_margin": "Maintenance margin requirement",
    "sma": "Special memorandum account value",
    "daytrade_count": "Number of daytrades in last 5 trading days",
    "last_maintenance_margin": "Maintenance margin requirement on previous day",
    "daytrading_buying_power": "Buying power for day trades",
    "regt_buying_power": "Buying power under Regulation T"
}

print("=" * 80)
print("ALPACA ACCOUNT DETAILS")
print("=" * 80)

# Display each attribute with its description
attributes = [
    ("id", account.id),
    ("account_number", account.account_number),
    ("status", account.status),
    ("crypto_status", account.crypto_status),
    ("currency", account.currency),
    ("cash", f"${float(account.cash):,.2f}"),
    ("portfolio_value", f"${float(account.portfolio_value):,.2f}"),
    ("non_marginable_buying_power", f"${float(account.non_marginable_buying_power):,.2f}"),
    ("accrued_fees", f"${float(account.accrued_fees):,.2f}"),
    ("pattern_day_trader", account.pattern_day_trader),
    ("trade_suspended_by_user", account.trade_suspended_by_user),
    ("trading_blocked", account.trading_blocked),
    ("transfers_blocked", account.transfers_blocked),
    ("account_blocked", account.account_blocked),
    ("created_at", account.created_at),
    ("shorting_enabled", account.shorting_enabled),
    ("long_market_value", f"${float(account.long_market_value):,.2f}"),
    ("short_market_value", f"${float(account.short_market_value):,.2f}"),
    ("equity", f"${float(account.equity):,.2f}"),
    ("last_equity", f"${float(account.last_equity):,.2f}"),
    ("multiplier", account.multiplier),
    ("buying_power", f"${float(account.buying_power):,.2f}"),
    ("initial_margin", f"${float(account.initial_margin):,.2f}"),
    ("maintenance_margin", f"${float(account.maintenance_margin):,.2f}"),
    ("sma", f"${float(account.sma):,.2f}"),
    ("daytrade_count", account.daytrade_count),
    ("last_maintenance_margin", f"${float(account.last_maintenance_margin):,.2f}"),
    ("daytrading_buying_power", f"${float(account.daytrading_buying_power):,.2f}"),
    ("regt_buying_power", f"${float(account.regt_buying_power):,.2f}"),
]

for attr_name, value in attributes:
    desc = descriptions.get(attr_name, "")
    print(f"\n{attr_name}:")
    print(f"  Value: {value}")
    print(f"  Description: {desc}")

print("\n" + "=" * 80)

# Also output as JSON for easy integration
print("\nJSON OUTPUT:")
print("=" * 80)
account_dict = {
    "id": str(account.id),
    "account_number": account.account_number,
    "status": str(account.status),
    "crypto_status": str(account.crypto_status),
    "currency": account.currency,
    "cash": str(account.cash),
    "portfolio_value": str(account.portfolio_value),
    "non_marginable_buying_power": str(account.non_marginable_buying_power),
    "accrued_fees": str(account.accrued_fees),
    "pending_transfer_in": "0",
    "pending_transfer_out": "0",
    "pattern_day_trader": account.pattern_day_trader,
    "trade_suspended_by_user": account.trade_suspended_by_user,
    "trading_blocked": account.trading_blocked,
    "transfers_blocked": account.transfers_blocked,
    "account_blocked": account.account_blocked,
    "created_at": account.created_at.isoformat() if hasattr(account.created_at, 'isoformat') else str(account.created_at),
    "shorting_enabled": account.shorting_enabled,
    "long_market_value": str(account.long_market_value),
    "short_market_value": str(account.short_market_value),
    "equity": str(account.equity),
    "last_equity": str(account.last_equity),
    "multiplier": str(account.multiplier),
    "buying_power": str(account.buying_power),
    "initial_margin": str(account.initial_margin),
    "maintenance_margin": str(account.maintenance_margin),
    "sma": str(account.sma),
    "daytrade_count": account.daytrade_count,
    "last_maintenance_margin": str(account.last_maintenance_margin),
    "daytrading_buying_power": str(account.daytrading_buying_power),
    "regt_buying_power": str(account.regt_buying_power),
}

print(json.dumps(account_dict, indent=2))
