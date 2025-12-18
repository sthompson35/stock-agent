"""
Test Value & Fundamental Strategies
Tests all 5 strategies: Value Investing, Quality Factor, Dividend Yield, Multi-Factor, Sector Rotation
"""

import sys

sys.path.append('e:/stock-agent')

from unittest.mock import MagicMock

from alpaca_bot_squad.bots.value_fundamental import ValueFundamental


def test_value_fundamental():
    """Test all 5 value & fundamental strategies"""

    # Mock client
    client = MagicMock()
    bot = ValueFundamental(client)

    print("\n" + "="*80)
    print(" VALUE & FUNDAMENTAL BOT TEST ".center(80, "="))
    print("="*80)

    print(f"\n📊 Scanning {len(bot.watchlist)} symbols for fundamental opportunities...")
    print("   Coverage: Value, Quality, Dividends, Multi-Factor, Sector Rotation")
    print(f"   Watchlist: {', '.join(bot.watchlist[:15])}...")

    # Run scan
    print("\n⏳ Fetching fundamental data (this may take 30-60 seconds)...")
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
        print("❌ No signals found. Market may be fairly valued or data unavailable.")
        print("\nStrategy Checklist:")
        print("  ⏹️ Value Investing: Needs P/E <20, P/B <4, P/S <3, discount >15%")
        print("  ⏹️ Quality Factor: Needs ROE >15%, debt <80%, margin >10%")
        print("  ⏹️ Dividend Yield: Needs yield >2.5%, payout <75%, ROE >10%")
        print("  ⏹️ Multi-Factor: Needs composite score >65 across value/momentum/quality")
        print("  ⏹️ Sector Rotation: Needs sector score >60 based on fundamentals")
        return

    # Sort strategies by priority
    strategy_order = [
        'VALUE_INVESTING',
        'QUALITY_FACTOR',
        'DIVIDEND_YIELD',
        'MULTI_FACTOR',
        'SECTOR_ROTATION'
    ]

    for strategy_name in strategy_order:
        if strategy_name not in strategy_groups:
            continue

        group = strategy_groups[strategy_name]
        avg_confidence = sum(s.get('confidence', 0) for s in group) / len(group) * 100

        print(f"\n{'━'*80}")
        print(f"💰 Strategy: {strategy_name}")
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
            if strategy_name == 'VALUE_INVESTING':
                print(f"   📊 P/E Ratio: {signal.get('pe_ratio', 0):.2f}")
                print(f"      P/B Ratio: {signal.get('pb_ratio', 0):.2f}")
                print(f"      P/S Ratio: {signal.get('ps_ratio', 0):.2f}")
                print(f"      Avg Discount: {signal.get('avg_discount', 0):.1f}%")
                print(f"      ROE: {signal.get('roe', 0):.1f}%")

            elif strategy_name == 'QUALITY_FACTOR':
                print(f"   📊 ROE: {signal.get('roe', 0):.1f}%")
                print(f"      Debt/Equity: {signal.get('debt_to_equity', 0):.1f}")
                print(f"      Profit Margin: {signal.get('profit_margin', 0):.1f}%")
                print(f"      Current Ratio: {signal.get('current_ratio', 0):.2f}")
                print(f"      Quality Metrics: {signal.get('quality_count', 0)}/4")

            elif strategy_name == 'DIVIDEND_YIELD':
                print(f"   📊 Dividend Yield: {signal.get('dividend_yield', 0):.2f}%")
                print(f"      Payout Ratio: {signal.get('payout_ratio', 0):.1f}%")
                print(f"      ROE: {signal.get('roe', 0):.1f}%")

            elif strategy_name == 'MULTI_FACTOR':
                print(f"   📊 Composite Score: {signal.get('composite_score', 0):.1f}/100")
                factor_scores = signal.get('factor_scores', {})
                for factor, score in factor_scores.items():
                    print(f"      {factor.capitalize()}: {score:.1f}")

            elif strategy_name == 'SECTOR_ROTATION':
                print(f"   📊 Sector: {signal.get('sector', 'N/A')}")
                print(f"      Sector Score: {signal.get('sector_score', 0):.1f}/100")
                print(f"      Individual Score: {signal.get('individual_score', 0):.1f}/100")

    # Summary statistics
    print(f"\n{'='*80}")
    print(" STRATEGY SUMMARY ".center(80, "="))
    print(f"{'='*80}\n")

    print(f"{'Strategy':<35} {'Signals':<10} {'Avg Conf':<12} {'Status'}")
    print("-" * 80)

    strategy_info = {
        'VALUE_INVESTING': '💰 Classic value (P/E, P/B, P/S)',
        'QUALITY_FACTOR': '⭐ High ROE, low debt',
        'DIVIDEND_YIELD': '💵 Income investing',
        'MULTI_FACTOR': '🎯 Combined factors',
        'SECTOR_ROTATION': '🔄 Fundamental rotation'
    }

    for strategy_name in strategy_order:
        count = len(strategy_groups.get(strategy_name, []))
        avg_conf = 0
        if count > 0:
            avg_conf = sum(s.get('confidence', 0) for s in strategy_groups[strategy_name]) / count * 100

        status = "✅ ACTIVE" if count > 0 else "⏹️  Waiting"
        desc = strategy_info.get(strategy_name, '')

        print(f"{desc:<35} {count:<10} {avg_conf:>6.1f}%     {status}")

    print("\n" + "="*80)
    print(f"Total Fundamental Opportunities: {len(signals)}")
    print("="*80 + "\n")

if __name__ == "__main__":
    test_value_fundamental()
