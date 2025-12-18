"""
Test Enhanced Mean Reversion Bot
Tests all 5 statistical strategies:
1. RSI/Z-Score Mean Reversion
2. VWAP Reversion
3. Bollinger Band Reversion
4. Gap Fill Strategy
5. Support & Resistance Bounce
"""

import os

os.environ['APCA_API_KEY_ID'] = 'test'
os.environ['APCA_API_SECRET_KEY'] = 'test'

from alpaca_bot_squad.bots.mean_reversion import MeanReversion


def test_mean_reversion():
    print("\n" + "="*70)
    print("ENHANCED MEAN REVERSION - 5 Statistical Strategies")
    print("="*70)

    bot = MeanReversion(client=None)
    signals = bot.scan(capital=11111)

    print(f"\nTotal Signals Found: {len(signals)}")

    # Group by strategy
    strategies = {}
    for s in signals:
        strat = s.get('strategy', 'UNKNOWN')
        if strat not in strategies:
            strategies[strat] = []
        strategies[strat].append(s)

    # Display by strategy type
    for strategy_name, sigs in strategies.items():
        print(f"\n{'='*70}")
        print(f"{strategy_name} ({len(sigs)} signals)")
        print(f"{'='*70}")

        for i, s in enumerate(sigs[:3], 1):  # Top 3 per strategy
            print(f"\n{i}. {s['symbol']}")
            print(f"   Price: ${s['price']:.2f} | Confidence: {s['confidence']:.1%}")

            # Strategy-specific details
            if 'RSI_ZSCORE' in strategy_name:
                print(f"   RSI: {s.get('rsi', 0):.1f} | Z-Score: {s.get('z_score', 0):.2f}")
                print(f"   BB Position: {s.get('bb_position', 0):.1f}%")

            elif 'VWAP' in strategy_name:
                print(f"   VWAP: ${s.get('vwap', 0):.2f} | Deviation: {s.get('vwap_deviation', 0):.2f}%")

            elif 'BB_' in strategy_name:
                print(f"   BB Position: {s.get('bb_position', 0):.1f}%")
                if 'lower_band' in s:
                    print(f"   Lower Band: ${s.get('lower_band', 0):.2f}")
                if 'upper_band' in s:
                    print(f"   Upper Band: ${s.get('upper_band', 0):.2f}")

            elif 'GAP_FILL' in strategy_name:
                print(f"   Gap: {s.get('gap_percent', 0):.2f}%")
                print(f"   Prev Close: ${s.get('prev_close', 0):.2f}")

            elif 'SUPPORT' in strategy_name or 'RESISTANCE' in strategy_name:
                if 'support_level' in s:
                    print(f"   Support: ${s.get('support_level', 0):.2f} | Distance: {s.get('dist_from_support', 0):.2f}%")
                if 'resistance_level' in s:
                    print(f"   Resistance: ${s.get('resistance_level', 0):.2f} | Distance: {s.get('dist_from_resistance', 0):.2f}%")

            # Stop and target
            if 'stop_loss' in s:
                print(f"   Stop: ${s.get('stop_loss', 0):.2f} | Target: ${s.get('take_profit', 0):.2f}")

    # Summary statistics
    print(f"\n{'='*70}")
    print("STRATEGY SUMMARY")
    print(f"{'='*70}")
    print(f"\nTotal Opportunities: {len(signals)}")
    print(f"Strategies Detected: {len(strategies)}")

    for strat, sigs in sorted(strategies.items(), key=lambda x: len(x[1]), reverse=True):
        avg_conf = sum(s['confidence'] for s in sigs) / len(sigs)
        print(f"  {strat}: {len(sigs)} signals (avg confidence: {avg_conf:.1%})")

if __name__ == "__main__":
    print("\n" + "="*70)
    print("TESTING ENHANCED MEAN REVERSION BOT")
    print("="*70)

    test_mean_reversion()

    print("\n" + "="*70)
    print("TEST COMPLETE")
    print("="*70)
