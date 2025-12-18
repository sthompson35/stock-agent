"""
Test Market-Neutral & Hedge Strategies
Tests all 3 strategies: Pairs Trading, Statistical Arbitrage, Market-Neutral Long/Short
"""

import sys

sys.path.append('e:/stock-agent')

from unittest.mock import MagicMock

from alpaca_bot_squad.bots.market_neutral import MarketNeutral


def test_market_neutral():
    """Test all 3 market-neutral strategies"""

    # Mock client
    client = MagicMock()
    bot = MarketNeutral(client)

    print("\n" + "="*80)
    print(" MARKET-NEUTRAL & HEDGE BOT TEST ".center(80, "="))
    print("="*80)

    print("\n📊 Scanning for market-neutral opportunities...")
    print(f"   Pairs: {len(bot.pairs)} correlated pairs")
    print(f"   Watchlist: {len(bot.watchlist)} symbols")
    print("   Sample Pairs: AAPL/MSFT, JPM/BAC, XOM/CVX, KO/PEP...")

    # Run scan
    print("\n⏳ Analyzing correlations and spreads (this may take 45-60 seconds)...")
    signals = bot.scan(capital=10000)

    # Group signals by strategy
    strategy_groups = {}
    for signal in signals:
        strategy = signal.get('strategy', 'UNKNOWN')
        if strategy not in strategy_groups:
            strategy_groups[strategy] = []
        strategy_groups[strategy].append(signal)

    # Display results
    print(f"\n🎯 Total Signals Found: {len(signals)}\n")

    if not signals:
        print("❌ No signals found. Market may be in equilibrium.")
        print("\nStrategy Checklist:")
        print("  ⏹️ Pairs Trading: Needs |z-score| >2.0, correlation >0.6")
        print("  ⏹️ Statistical Arbitrage: Needs 3+ signals aligned (RSI, VWAP, volume)")
        print("  ⏹️ Market-Neutral L/S: Needs alpha >5% (long) or <-5% (short)")
        return

    # Sort strategies by priority
    strategy_order = [
        'PAIRS_TRADING',
        'STATISTICAL_ARBITRAGE',
        'MARKET_NEUTRAL_LONG_SHORT'
    ]

    for strategy_name in strategy_order:
        if strategy_name not in strategy_groups:
            continue

        group = strategy_groups[strategy_name]
        avg_confidence = sum(s.get('confidence', 0) for s in group) / len(group) * 100

        print(f"\n{'━'*80}")
        print(f"⚖️  Strategy: {strategy_name}")
        print(f"   Signals: {len(group)} | Avg Confidence: {avg_confidence:.1f}%")
        print(f"{'━'*80}")

        for i, signal in enumerate(group, 1):
            symbol = signal['symbol']
            conf = signal.get('confidence', 0) * 100

            print(f"\n{i}. {symbol}")
            print(f"   └─ Confidence: {conf:.1f}%")

            # Strategy-specific metrics
            if strategy_name == 'PAIRS_TRADING':
                long = signal.get('long')
                short = signal.get('short')
                long_price = signal.get('long_price', 0)
                short_price = signal.get('short_price', 0)
                correlation = signal.get('correlation', 0)
                z_score = signal.get('z_score', 0)

                print(f"   📊 Long: {long} @ ${long_price:.2f}")
                print(f"      Short: {short} @ ${short_price:.2f}")
                print(f"      Correlation: {correlation:.3f}")
                print(f"      Spread Z-Score: {z_score:.2f}")
                print("      Target: Mean reversion (z → 0)")
                print(f"      Stop: Z-score {signal.get('stop_loss_z', 0):.2f}")

            elif strategy_name == 'STATISTICAL_ARBITRAGE':
                action = signal.get('action')
                price = signal.get('price', 0)
                signal_count = signal.get('signal_count', 0)
                rsi = signal.get('rsi', 0)
                vwap_dev = signal.get('vwap_dev', 0)
                volume_ratio = signal.get('volume_ratio', 0)
                stop = signal.get('stop_loss', 0)
                target = signal.get('take_profit', 0)

                print(f"   📊 Action: {action}")
                print(f"      Price: ${price:.2f}")
                print(f"      Signals Aligned: {signal_count}/4")
                print(f"      RSI: {rsi:.1f}")
                print(f"      VWAP Dev: {vwap_dev:.2f}%")
                print(f"      Volume: {volume_ratio:.2f}x")
                print(f"      Stop: ${stop:.2f} ({((stop/price - 1) * 100):.1f}%)")
                print(f"      Target: ${target:.2f} ({((target/price - 1) * 100):.1f}%)")

            elif strategy_name == 'MARKET_NEUTRAL_LONG_SHORT':
                long = signal.get('long')
                short = signal.get('short')
                long_price = signal.get('long_price', 0)
                short_price = signal.get('short_price', 0)
                long_alpha = signal.get('long_alpha', 0)
                short_alpha = signal.get('short_alpha', 0)
                long_beta = signal.get('long_beta', 0)
                short_beta = signal.get('short_beta', 0)
                beta_ratio = signal.get('beta_ratio', 0)

                print(f"   📊 Long: {long} @ ${long_price:.2f}")
                print(f"      └─ Alpha: {long_alpha:.2f}% | Beta: {long_beta:.2f}")
                print(f"      Short: {short} @ ${short_price:.2f}")
                print(f"      └─ Alpha: {short_alpha:.2f}% | Beta: {short_beta:.2f}")
                print(f"      Beta Ratio (hedge): {beta_ratio:.2f}")
                print(f"      Target: {signal.get('take_profit', 0):.1f}% gain")
                print(f"      Stop: {signal.get('stop_loss', 0):.1f}% loss")

    # Summary statistics
    print(f"\n{'='*80}")
    print(" STRATEGY SUMMARY ".center(80, "="))
    print(f"{'='*80}\n")

    print(f"{'Strategy':<40} {'Signals':<10} {'Avg Conf':<12} {'Status'}")
    print("-" * 80)

    strategy_info = {
        'PAIRS_TRADING': '📊 Correlated pairs mean reversion',
        'STATISTICAL_ARBITRAGE': '🎯 Short-term inefficiencies',
        'MARKET_NEUTRAL_LONG_SHORT': '⚖️  Long strong / Short weak'
    }

    for strategy_name in strategy_order:
        count = len(strategy_groups.get(strategy_name, []))
        avg_conf = 0
        if count > 0:
            avg_conf = sum(s.get('confidence', 0) for s in strategy_groups[strategy_name]) / count * 100

        status = "✅ ACTIVE" if count > 0 else "⏹️  Waiting"
        desc = strategy_info.get(strategy_name, '')

        print(f"{desc:<40} {count:<10} {avg_conf:>6.1f}%     {status}")

    print("\n" + "="*80)
    print(f"Total Market-Neutral Opportunities: {len(signals)}")
    print("Market Risk: LOW (hedged positions)")
    print("="*80 + "\n")

    # Additional insights
    print("💡 Market-Neutral Benefits:")
    print("   • Reduced market risk (beta-neutral)")
    print("   • Profit in up, down, or sideways markets")
    print("   • Lower volatility vs directional strategies")
    print("   • Exploit relative value vs absolute returns")

if __name__ == "__main__":
    test_market_neutral()
