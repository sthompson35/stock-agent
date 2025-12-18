"""
Test Volatility & Event-Driven Strategies
Tests all 5 strategies: Earnings Momentum, PEAD, Vol Expansion, News Catalyst, ORB
"""

import sys

sys.path.append('e:/stock-agent')

from unittest.mock import MagicMock

from alpaca_bot_squad.bots.volatility_momentum import VolatilityMomentum


def test_volatility_events():
    """Test all 5 volatility & event-driven strategies"""

    # Mock client
    client = MagicMock()
    bot = VolatilityMomentum(client)

    print("\n" + "="*80)
    print(" VOLATILITY & EVENT-DRIVEN BOT TEST ".center(80, "="))
    print("="*80)

    print(f"\n📊 Scanning {len(bot.watchlist)} symbols for event-driven opportunities...")
    print(f"   Watchlist: {', '.join(bot.watchlist[:10])}...")

    # Run scan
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
        print("❌ No signals found. Market may be quiet or thresholds need adjustment.")
        print("\nStrategy Checklist:")
        print("  ⏹️ Earnings Momentum: Needs 5%+ gap with 2x volume")
        print("  ⏹️ Post-Earnings Drift: Needs recent earnings (1-5 days) + drift >0.8%/day")
        print("  ⏹️ Volatility Expansion: Needs BB squeeze + 2%+ breakout + 1.5x volume")
        print("  ⏹️ News Catalyst: Needs 3x+ volume surge with 3%+ price move")
        print("  ⏹️ Opening Range Breakout: Needs intraday data + break of 60-min range")
        return

    # Sort strategies by priority
    strategy_order = [
        'EARNINGS_MOMENTUM',
        'POST_EARNINGS_DRIFT',
        'VOLATILITY_EXPANSION',
        'NEWS_CATALYST',
        'OPENING_RANGE_BREAKOUT'
    ]

    for strategy_name in strategy_order:
        if strategy_name not in strategy_groups:
            continue

        group = strategy_groups[strategy_name]
        avg_confidence = sum(s.get('confidence', 0) for s in group) / len(group) * 100

        print(f"\n{'━'*80}")
        print(f"📈 Strategy: {strategy_name}")
        print(f"   Signals: {len(group)} | Avg Confidence: {avg_confidence:.1f}%")
        print(f"{'━'*80}")

        for i, signal in enumerate(group, 1):
            symbol = signal['symbol']
            price = signal['price']
            conf = signal.get('confidence', 0) * 100
            stop = signal.get('stop_loss', 0)
            target = signal.get('take_profit', 0)
            risk_reward = (target - price) / (price - stop) if (price - stop) > 0 else 0

            print(f"\n{i}. {symbol} @ ${price:.2f}")
            print(f"   ├─ Confidence: {conf:.1f}% | R:R = 1:{risk_reward:.2f}")
            print(f"   ├─ Stop: ${stop:.2f} ({((stop/price - 1) * 100):.1f}%)")
            print(f"   └─ Target: ${target:.2f} ({((target/price - 1) * 100):.1f}%)")

            # Strategy-specific metrics
            if strategy_name == 'EARNINGS_MOMENTUM':
                print(f"   📊 Earnings Gap: {signal.get('earnings_gap', 0):.2f}%")
                print(f"      Volume Surge: {signal.get('volume_ratio', 0):.2f}x")

            elif strategy_name == 'POST_EARNINGS_DRIFT':
                print(f"   📊 Days Since Earnings: {signal.get('days_since_earnings', 0)}")
                print(f"      Drift Per Day: {signal.get('drift_per_day', 0):.2f}%")
                print(f"      Total Drift: {signal.get('total_drift', 0):.2f}%")

            elif strategy_name == 'VOLATILITY_EXPANSION':
                print(f"   📊 BB Width: {signal.get('bb_width', 0):.2f}%")
                print(f"      Vol Expansion: {signal.get('vol_expansion', 0):.2f}%")
                print(f"      Price Breakout: {signal.get('price_breakout', 0):.2f}%")

            elif strategy_name == 'NEWS_CATALYST':
                print(f"   📊 Catalyst Type: {signal.get('catalyst_type', 'UNKNOWN')}")
                print(f"      Volume Surge: {signal.get('volume_surge', 0):.2f}x")
                print(f"      Price Move: {signal.get('price_move', 0):.2f}%")

            elif strategy_name == 'OPENING_RANGE_BREAKOUT':
                print(f"   📊 OR Range: ${signal.get('or_low', 0):.2f} - ${signal.get('or_high', 0):.2f}")
                print(f"      Range Size: {signal.get('or_range_pct', 0):.2f}%")
                print(f"      Breakout: {signal.get('breakout_pct', 0):.2f}%")

    # Summary statistics
    print(f"\n{'='*80}")
    print(" STRATEGY SUMMARY ".center(80, "="))
    print(f"{'='*80}\n")

    print(f"{'Strategy':<30} {'Signals':<10} {'Avg Conf':<12} {'Status'}")
    print("-" * 80)

    strategy_info = {
        'EARNINGS_MOMENTUM': '🚀 Post-earnings breakout',
        'POST_EARNINGS_DRIFT': '📈 Multi-week drift',
        'VOLATILITY_EXPANSION': '💥 Squeeze expansion',
        'NEWS_CATALYST': '📰 Catalyst-driven',
        'OPENING_RANGE_BREAKOUT': '⏰ Intraday breakout'
    }

    for strategy_name in strategy_order:
        count = len(strategy_groups.get(strategy_name, []))
        avg_conf = 0
        if count > 0:
            avg_conf = sum(s.get('confidence', 0) for s in strategy_groups[strategy_name]) / count * 100

        status = "✅ ACTIVE" if count > 0 else "⏹️  Waiting"
        desc = strategy_info.get(strategy_name, '')

        print(f"{desc:<30} {count:<10} {avg_conf:>6.1f}%     {status}")

    print("\n" + "="*80)
    print(f"Total Event-Driven Opportunities: {len(signals)}")
    print("="*80 + "\n")

if __name__ == "__main__":
    test_volatility_events()
