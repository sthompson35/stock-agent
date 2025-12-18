#!/usr/bin/env python3
import os

from alpaca.trading.client import TradingClient
from dotenv import load_dotenv

load_dotenv()

client = TradingClient(
    os.getenv("ALPACA_PAPER_API_KEY"),
    os.getenv("ALPACA_PAPER_API_SECRET"),
    paper=True
)

account = client.get_account()
print(f"Buying Power: ${float(account.buying_power):,.2f}")
print(f"Portfolio Value: ${float(account.portfolio_value):,.2f}")
print(f"Cash: ${float(account.cash):,.2f}")

positions = client.get_all_positions()
print(f"Number of positions: {len(positions)}")

total_risk = 0
for pos in positions:
    pnl_pct = float(pos.unrealized_plpc)
    total_risk += abs(pnl_pct)
    if abs(pnl_pct) > 0.05:  # Show positions with >5% P&L
        print(f"  {pos.symbol}: {pos.qty} shares @ ${float(pos.avg_entry_price):.2f} "
              f"(PnL: ${float(pos.unrealized_pl):.2f} / {pnl_pct:.1%})")

print(f"Total portfolio risk: {total_risk:.1%}")
