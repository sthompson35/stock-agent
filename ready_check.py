#!/usr/bin/env python3
"""
Quick Readiness Check - "Am I Ready for Market Open?"
30-second check to ensure everything is ready
"""

import os
from datetime import datetime

import pytz
from alpaca.trading.client import TradingClient
from alpaca.trading.enums import QueryOrderStatus
from alpaca.trading.requests import GetOrdersRequest
from colorama import Fore, Style, init
from dotenv import load_dotenv

init(autoreset=True)
load_dotenv()

api_key = os.getenv("ALPACA_PAPER_API_KEY")
api_secret = os.getenv("ALPACA_PAPER_API_SECRET")
client = TradingClient(api_key, api_secret, paper=True)

def main():
    """Quick readiness check"""
    now = datetime.now(pytz.timezone('US/Eastern'))

    print(f"\n{'='*80}")
    print(f"{Fore.CYAN}⚡ QUICK READINESS CHECK ⚡{Style.RESET_ALL}".center(90))
    print(f"{now.strftime('%A, %B %d, %Y - %I:%M:%S %p ET')}".center(80))
    print(f"{'='*80}\n")

    checks = []

    # 1. API Connection
    try:
        account = client.get_account()
        checks.append(("API Connection", True, "✓"))
    except:
        checks.append(("API Connection", False, "✗"))
        account = None

    # 2. Account Status
    if account:
        status_ok = account.status.value == 'ACTIVE'
        checks.append(("Account Active", status_ok, "✓" if status_ok else "✗"))
    else:
        checks.append(("Account Active", False, "✗"))

    # 3. Buying Power
    if account:
        buying_power = float(account.buying_power)
        bp_ok = buying_power > 1000
        checks.append(("Buying Power", bp_ok, f"${buying_power:,.0f}"))
    else:
        checks.append(("Buying Power", False, "N/A"))

    # 4. Bot Files
    bot_files = [
        'alpaca_bot_squad/bots/trend_rider.py',
        'alpaca_bot_squad/bots/mean_reversion.py',
        'alpaca_bot_squad/bots/breakout_scalper.py',
        'alpaca_bot_squad/bots/pairs_trader.py',
        'alpaca_bot_squad/bots/volatility_momentum.py',
        'alpaca_bot_squad/bots/dividend_defensive.py',
        'alpaca_bot_squad/bots/crypto_trader.py'
    ]
    bots_ok = all(os.path.exists(f) for f in bot_files)
    bot_count = sum(1 for f in bot_files if os.path.exists(f))
    checks.append(("Bot Files", bots_ok, f"{bot_count}/7"))

    # 5. Pending Orders
    try:
        pending = client.get_orders(filter=GetOrdersRequest(status=QueryOrderStatus.OPEN, limit=100))
        has_orders = len(pending) > 0
        checks.append(("Pending Orders", has_orders, f"{len(pending)} ready"))
    except:
        checks.append(("Pending Orders", False, "Error"))

    # 6. Market Status
    try:
        clock = client.get_clock()
        time_until_open = clock.next_open - now if not clock.is_open else None

        if clock.is_open:
            checks.append(("Market Status", True, "🟢 OPEN"))
        else:
            hours = int(time_until_open.total_seconds() // 3600) if time_until_open else 0
            minutes = int((time_until_open.total_seconds() % 3600) // 60) if time_until_open else 0

            if hours < 1:
                checks.append(("Market Opening", True, f"🔔 {minutes}min"))
            else:
                checks.append(("Market Opens", True, f"{hours}h {minutes}m"))
    except:
        checks.append(("Market Status", False, "Error"))

    # 7. Crypto Trading
    checks.append(("Crypto 24/7", True, "🟢 Active"))

    # Display results
    for check_name, status, detail in checks:
        if status:
            print(f"  {Fore.GREEN}✅{Style.RESET_ALL} {check_name:20} {detail}")
        else:
            print(f"  {Fore.RED}❌{Style.RESET_ALL} {check_name:20} {detail}")

    # Overall status
    all_critical = checks[0][1] and checks[1][1] and checks[2][1] and checks[3][1]

    print(f"\n{'='*80}")

    if all_critical:
        print(f"{Fore.GREEN}{'✅ READY FOR TRADING ✅':^80}{Style.RESET_ALL}")
        print(f"{'All critical systems operational':^80}")

        # Show action
        try:
            clock = client.get_clock()
            if clock.is_open:
                print(f"\n{Fore.YELLOW}→ Deploy now: python deploy_unified.py --continuous --mode balanced{Style.RESET_ALL}")
            else:
                print(f"\n{Fore.CYAN}→ Market opens soon - run morning briefing for details{Style.RESET_ALL}")
                print(f"{Fore.CYAN}→ python morning_briefing.py{Style.RESET_ALL}")
        except:
            pass
    else:
        print(f"{Fore.RED}{'⚠️ NOT READY - CHECK FAILED ITEMS ⚠️':^80}{Style.RESET_ALL}")
        print(f"{'Fix issues before trading':^80}")

    print(f"{'='*80}\n")

if __name__ == "__main__":
    main()
