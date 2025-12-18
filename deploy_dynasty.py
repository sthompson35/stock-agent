"""
Activate Alpaca Bot Squad - ULTIMATE DYNASTY POWER
Deploys all 6 advanced trading strategies
"""

import os
import sys

sys.path.insert(0, os.path.dirname(__file__))

import os

from alpaca.trading.client import TradingClient

from alpaca_bot_squad.main import BotSquadCommander


def deploy_dynasty():
    """Deploy the ultimate dynasty trading power"""

    print("=" * 70)
    print("ALPACA BOT SQUAD - DYNASTY MODE DEPLOYMENT")
    print("=" * 70)
    print()

    # Initialize Alpaca client for account check
    api_key = os.getenv("ALPACA_PAPER_API_KEY")
    api_secret = os.getenv("ALPACA_PAPER_API_SECRET")
    client = TradingClient(api_key, api_secret, paper=True)

    # Get account info
    account = client.get_account()
    print(f"Account Status: {account.status}")
    print(f"Portfolio Value: ${float(account.portfolio_value):,.2f}")
    print(f"Buying Power: ${float(account.buying_power):,.2f}")
    print()

    # Deploy Bot Squad in Dynasty Mode
    commander = BotSquadCommander(mode='dynasty')

    print("Deploying 6 Advanced Strategies:")
    print("  [1] Breakout Scalper - 15% allocation")
    print("  [2] Dividend Defensive - 20% allocation")
    print("  [3] Mean Reversion - 15% allocation")
    print("  [4] Pairs Trader - 15% allocation")
    print("  [5] Trend Rider - 20% allocation")
    print("  [6] Volatility Momentum - 15% allocation")
    print()

    results = commander.deploy_squad()

    print("=" * 70)
    print("DEPLOYMENT SUMMARY")
    print("=" * 70)

    total_signals = 0
    for bot_name, bot_result in results.items():
        signals = bot_result.get('signals', [])
        print(f"\n{bot_name}: {len(signals)} signals")
        total_signals += len(signals)

        for i, signal in enumerate(signals[:3], 1):  # Show top 3 per bot
            if signal.get('pair'):  # Pairs trade
                print(f"  {i}. {signal['pair']} - {signal['action']} "
                      f"(Z-score: {signal['z_score']:.2f}, Conf: {signal['confidence']:.1%})")
            else:  # Regular trade
                print(f"  {i}. {signal['symbol']} - {signal['action']} "
                      f"@ ${signal['price']:.2f} (Conf: {signal['confidence']:.1%})")

    print()
    print("=" * 70)
    print(f"TOTAL SIGNALS GENERATED: {total_signals}")
    print("=" * 70)
    print()
    print("Bot Squad is now ACTIVE and scanning markets!")
    print("Combined with your 65 pending orders, you have ULTIMATE DYNASTY POWER!")
    print()

    return results

if __name__ == "__main__":
    try:
        results = deploy_dynasty()

        print("\nPress Ctrl+C to stop the Bot Squad...")
        input()  # Keep running until user stops

    except KeyboardInterrupt:
        print("\n\nBot Squad deployment stopped by user.")
    except Exception as e:
        print(f"\nError deploying Bot Squad: {e}")
        import traceback
        traceback.print_exc()
