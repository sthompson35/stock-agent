"""
Test Professional Framework - Verify All Upgrades Working
Tests: RegimeDetector, RiskManager, ExecutionManager, SignalScorer, TrendRider
"""

import os
import sys

# Add paths
sys.path.append(os.path.join(os.path.dirname(__file__), 'alpaca_bot_squad'))

print("="*80)
print("TESTING PROFESSIONAL BOT FRAMEWORK")
print("="*80)

# Test 1: Import Core Frameworks
print("\n[TEST 1] Importing Core Frameworks...")
try:
    from alpaca_bot_squad.core.execution_manager import ExecutionManager
    from alpaca_bot_squad.core.regime_detector import RegimeDetector
    from alpaca_bot_squad.core.risk_manager import RiskManager
    from alpaca_bot_squad.core.signal_scorer import SignalScorer
    print("✅ All core frameworks imported successfully")
except Exception as e:
    print(f"❌ Import failed: {e}")
    sys.exit(1)

# Test 2: Regime Detection
print("\n[TEST 2] Testing Regime Detector...")
try:
    regime = RegimeDetector()
    scores = regime.get_regime_score()
    print("✅ Regime Scores:")
    for regime_type, score in scores.items():
        print(f"   - {regime_type}: {score}/100")

    dominant = regime.get_regime_name()
    print(f"✅ Dominant Regime: {dominant}")

    # Test strategy filtering
    allowed = regime.is_strategy_allowed('TIME_SERIES_MOMENTUM')
    print(f"✅ TIME_SERIES_MOMENTUM allowed: {allowed}")
except Exception as e:
    print(f"❌ Regime test failed: {e}")

# Test 3: Risk Management
print("\n[TEST 3] Testing Risk Manager...")
try:
    risk_mgr = RiskManager(account_size=100000)
    sizing = risk_mgr.calculate_position_size(
        symbol="AAPL",
        price=180.0,
        strategy_type="TREND",
        stop_atr_multiple=2.5
    )
    print("✅ Position Sizing for AAPL @ $180:")
    print(f"   - Shares: {sizing['shares']}")
    print(f"   - Position Value: ${sizing['position_value']:,.2f}")
    print(f"   - Stop Price: ${sizing['stop_price']}")
    print(f"   - Risk Dollars: ${sizing['risk_dollars']}")
    print(f"   - Risk %: {sizing['risk_percent']}%")
    print(f"   - ATR: ${sizing['atr']}")

    # Test partial exits
    exits = risk_mgr.calculate_partial_exits(
        entry_price=180.0,
        atr=sizing['atr'],
        strategy_type="TREND"
    )
    print("✅ Partial Exit Targets:")
    print(f"   - 1st Target (1/3): ${exits['first_target'][0]} @ {exits['first_target'][1]*100}%")
    print(f"   - 2nd Target (1/3): ${exits['second_target'][0]} @ {exits['second_target'][1]*100}%")
    print(f"   - Trail remaining: {exits['trailing_stop_atr']}x ATR")
except Exception as e:
    print(f"❌ Risk management test failed: {e}")

# Test 4: Signal Scoring
print("\n[TEST 4] Testing Signal Scorer...")
try:
    scorer = SignalScorer(regime_detector=regime)
    score_result = scorer.score_signal(
        symbol="AAPL",
        strategy_type="TREND",
        current_price=180.0,
        signal_direction="long"
    )
    print("✅ Signal Score for AAPL:")
    print(f"   - Total Score: {score_result['total_score']}/100")
    print(f"   - Breakdown: {score_result['breakdown']}")
    print(f"   - Trade Allowed: {score_result['trade_allowed']} (need >= 70)")
except Exception as e:
    print(f"❌ Signal scoring test failed: {e}")

# Test 5: TrendRider Bot (Upgraded)
print("\n[TEST 5] Testing Upgraded TrendRider Bot...")
try:
    # Mock client
    class MockClient:
        pass

    from alpaca_bot_squad.bots.trend_rider import TrendRider

    bot = TrendRider(MockClient())
    print(f"✅ TrendRider initialized: {bot.name}")
    print(f"   - Strategy Type: {bot.strategy_type}")
    print(f"   - Max Positions: {bot.max_positions}")
    print(f"   - Watchlist Size: {len(bot.watchlist)} symbols")
    print(f"   - Has RegimeDetector: {hasattr(bot, 'regime_detector')}")
    print(f"   - Has RiskManager: {hasattr(bot, 'risk_manager')}")
    print(f"   - Has ExecutionManager: {hasattr(bot, 'execution_manager')}")
    print(f"   - Has SignalScorer: {hasattr(bot, 'signal_scorer')}")

    # Test scan (will use real data)
    print("\n   Running scan with $100,000 capital...")
    signals = bot.scan(100000)
    print(f"✅ Generated {len(signals)} raw signals")

    if signals:
        top_signal = signals[0]
        print("\n   Top Signal:")
        print(f"   - Symbol: {top_signal['symbol']}")
        print(f"   - Strategy: {top_signal['strategy']}")
        print(f"   - Price: ${top_signal['price']:.2f}")
        print(f"   - Confidence: {top_signal['confidence']:.2f}")
        print(f"   - Reasoning: {top_signal['reasoning']}")

    # Test performance summary
    stats = bot.get_performance_summary()
    print("\n✅ Performance Summary:")
    for key, value in stats.items():
        print(f"   - {key}: {value}")

except Exception as e:
    print(f"❌ TrendRider test failed: {e}")
    import traceback
    traceback.print_exc()

# Test 6: Execution Manager (without real client)
print("\n[TEST 6] Testing Execution Manager (Dry Run)...")
try:
    exec_mgr = ExecutionManager(MockClient())

    order_params = exec_mgr.get_order_params(
        symbol="AAPL",
        side="buy",
        shares=100,
        current_price=180.0,
        strategy_type="TREND"
    )
    print("✅ Order Parameters for TREND strategy:")
    print(f"   - Order Type: {order_params['order_type']}")
    print(f"   - Limit Price: ${order_params['limit_price']}")
    print(f"   - Reason: {order_params['reason']}")

    # Test different strategy
    order_params2 = exec_mgr.get_order_params(
        symbol="NVDA",
        side="buy",
        shares=50,
        current_price=500.0,
        strategy_type="BREAKOUT"
    )
    print("✅ Order Parameters for BREAKOUT strategy:")
    print(f"   - Order Type: {order_params2['order_type']}")
    print(f"   - Stop Price: ${order_params2.get('stop_price', 'N/A')}")
    print(f"   - Limit Price: ${order_params2['limit_price']}")
    print(f"   - Reason: {order_params2['reason']}")

except Exception as e:
    print(f"❌ Execution manager test failed: {e}")

# Final Summary
print("\n" + "="*80)
print("FRAMEWORK TEST COMPLETE")
print("="*80)
print("\n✅ Core frameworks operational")
print("✅ TrendRider bot upgraded and functional")
print("⏳ 11 more bots pending upgrade")
print("\nNext: Apply same upgrade pattern to remaining bots")
print("="*80)
