"""
Test Enhanced Trend & Momentum Strategies
Tests: Trend Following, Pullback-in-Trend, Breakout Trading, Momentum Rotation, Relative Strength
"""

import os

os.environ['APCA_API_KEY_ID'] = 'test'
os.environ['APCA_API_SECRET_KEY'] = 'test'

from alpaca_bot_squad.bots.breakout_scalper import BreakoutScalper
from alpaca_bot_squad.bots.momentum_rotation import MomentumRotation
from alpaca_bot_squad.bots.relative_strength import RelativeStrength
from alpaca_bot_squad.bots.trend_rider import TrendRider


def test_trend_rider():
    """Test enhanced Trend Rider with 3 strategies"""
    print("\n" + "="*70)
    print("TREND RIDER - Enhanced with Time-Series Momentum & Pullbacks")
    print("="*70)

    bot = TrendRider(None)
    signals = bot.scan(10000)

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
        print(f"\n--- {strategy_name} ({len(sigs)} signals) ---")
        for i, s in enumerate(sigs[:3], 1):  # Top 3 per strategy
            print(f"\n{i}. {s['symbol']}")
            print(f"   Price: ${s['price']:.2f} | Confidence: {s['confidence']:.1%}")
            print(f"   Stop: ${s.get('stop_loss', 0):.2f} | Target: ${s.get('take_profit', 0):.2f}")

            if 'trend_strength' in s:
                print(f"   Trend Strength: {s['trend_strength']:.1f}% | 3M Momentum: {s.get('momentum_3m', 0):.1f}%")
            elif 'pullback_depth' in s:
                print(f"   Pullback: {s['pullback_depth']:.1f}% | Distance from 50MA: {s.get('dist_from_50', 0):.1f}%")
            elif 'breakout_level' in s:
                print(f"   Breakout at ${s['breakout_level']:.2f} | Volume: {s.get('volume_ratio', 0):.2f}x")

def test_breakout_scalper():
    """Test enhanced Breakout Scalper with multi-level volume confirmation"""
    print("\n" + "="*70)
    print("BREAKOUT SCALPER - Multi-Level Volume Confirmation")
    print("="*70)

    bot = BreakoutScalper(None)
    signals = bot.scan(10000)

    print(f"\nTotal Signals Found: {len(signals)}")

    # Group by strategy
    strategies = {}
    for s in signals:
        strat = s.get('strategy', 'UNKNOWN')
        if strat not in strategies:
            strategies[strat] = []
        strategies[strat].append(s)

    for strategy_name, sigs in strategies.items():
        print(f"\n--- {strategy_name} ({len(sigs)} signals) ---")
        for i, s in enumerate(sigs[:3], 1):
            print(f"\n{i}. {s['symbol']}")
            print(f"   Price: ${s['price']:.2f} | Confidence: {s['confidence']:.1%}")
            print(f"   Breakout Level: ${s.get('breakout_level', 0):.2f}")

            if 'volume_surge' in s:
                print(f"   Volume Surge: {s['volume_surge']:.2f}x | Breakout %: {s.get('breakout_pct', 0):.2f}%")
            elif 'consolidation_ratio' in s:
                print(f"   Consolidation: {s['consolidation_ratio']:.2f} | Volume: {s.get('volume_surge', 0):.2f}x")

            print(f"   Stop: ${s.get('stop_loss', 0):.2f} | Target: ${s.get('take_profit', 0):.2f}")

def test_momentum_rotation():
    """Test Momentum Rotation bot"""
    print("\n" + "="*70)
    print("MOMENTUM ROTATION - Sector Rotation Strategy")
    print("="*70)

    bot = MomentumRotation(None)
    signals = bot.scan(10000)

    print(f"\nTotal Signals Found: {len(signals)}")
    print("\nTop Momentum Rotation Picks:")

    for i, s in enumerate(signals[:6], 1):
        print(f"\n{i}. {s['symbol']} - {s.get('sector', 'Unknown')}")
        print(f"   Price: ${s['price']:.2f} | Confidence: {s['confidence']:.1%}")
        print(f"   Momentum Score: {s.get('momentum_score', 0):.2f} | RS vs SPY: {s.get('relative_strength', 0):.2f}")
        print(f"   Composite: {s.get('composite_score', 0):.2f}")
        print(f"   Stop: ${s.get('stop_loss', 0):.2f} | Target: ${s.get('take_profit', 0):.2f}")

    # Show sector rotation
    print("\n--- Sector Strength ---")
    try:
        sector_rotation = bot.get_sector_rotation()
        for sector, strength in sector_rotation[:5]:
            print(f"{sector}: {strength:.2f}")
    except:
        print("Sector rotation analysis not available")

def test_relative_strength():
    """Test Relative Strength bot"""
    print("\n" + "="*70)
    print("RELATIVE STRENGTH - RS/RSM Strategy (IBD-Style)")
    print("="*70)

    bot = RelativeStrength(None)
    signals = bot.scan(10000)

    print(f"\nTotal Signals Found: {len(signals)}")
    print("\nTop RS Performers:")

    for i, s in enumerate(signals[:6], 1):
        print(f"\n{i}. {s['symbol']}")
        print(f"   Price: ${s['price']:.2f} | Confidence: {s['confidence']:.1%}")
        print(f"   RS Rating: {s.get('rs_rating', 0):.0f}/100 | Price Strength: {s.get('price_strength', 0):.1f}")
        print(f"   20-day Return: {s.get('return_20d', 0):.1f}% | Distance from 52W High: {s.get('dist_from_high', 0):.1f}%")
        print(f"   Stop: ${s.get('stop_loss', 0):.2f} | Target: ${s.get('take_profit', 0):.2f}")

if __name__ == "__main__":
    print("\n" + "="*70)
    print("TESTING ALL ENHANCED TREND & MOMENTUM STRATEGIES")
    print("="*70)

    test_trend_rider()
    test_breakout_scalper()
    test_momentum_rotation()
    test_relative_strength()

    print("\n" + "="*70)
    print("ALL TESTS COMPLETE")
    print("="*70)
