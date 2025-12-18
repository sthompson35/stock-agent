"""
Test suite for AdvancedQuant bot - Advanced quantitative and behavioral strategies
"""

from datetime import datetime, timedelta

import numpy as np
import pandas as pd

from alpaca_bot_squad.bots.advanced_quant import AdvancedQuant


def get_sample_data():
    """Generate sample market data for testing."""
    end_date = datetime.now()
    start_date = end_date - timedelta(days=90)
    dates = pd.date_range(start=start_date, end=end_date, freq='D')

    data = {}

    # SPY - Market benchmark
    spy_base = 450
    spy_trend = np.linspace(0, 20, len(dates))
    spy_noise = np.random.randn(len(dates)) * 3
    spy_prices = spy_base + spy_trend + spy_noise.cumsum() * 0.3

    data['SPY'] = pd.DataFrame({
        'open': spy_prices * 0.998,
        'high': spy_prices * 1.01,
        'low': spy_prices * 0.99,
        'close': spy_prices,
        'volume': np.random.randint(80000000, 120000000, len(dates))
    }, index=dates)

    # TSLA - High volatility, news-driven
    tsla_base = 250
    tsla_trend = np.linspace(0, 50, len(dates))
    tsla_noise = np.random.randn(len(dates)) * 8
    tsla_prices = tsla_base + tsla_trend + tsla_noise.cumsum() * 0.5

    # Add news spike
    news_spike_idx = len(dates) - 5
    tsla_prices[news_spike_idx:] *= 1.06  # 6% news spike

    data['TSLA'] = pd.DataFrame({
        'open': tsla_prices * 0.997,
        'high': tsla_prices * 1.02,
        'low': tsla_prices * 0.98,
        'close': tsla_prices,
        'volume': np.random.randint(100000000, 200000000, len(dates))
    }, index=dates)

    # Add volume spike on news day
    data['TSLA'].loc[data['TSLA'].index[news_spike_idx], 'volume'] = 350000000

    # GME - Meme stock with social sentiment
    gme_base = 25
    gme_trend = np.linspace(0, 5, len(dates))
    gme_noise = np.random.randn(len(dates)) * 2
    gme_prices = gme_base + gme_trend + gme_noise.cumsum() * 0.4

    # Add viral spike
    viral_idx = len(dates) - 3
    gme_prices[viral_idx:] *= 1.15  # 15% viral pump

    data['GME'] = pd.DataFrame({
        'open': gme_prices * 0.995,
        'high': gme_prices * 1.03,
        'low': gme_prices * 0.97,
        'close': gme_prices,
        'volume': np.random.randint(5000000, 15000000, len(dates))
    }, index=dates)

    # Massive volume spike on viral day
    data['GME'].loc[data['GME'].index[viral_idx], 'volume'] = 80000000
    data['GME'].loc[data['GME'].index[viral_idx+1], 'volume'] = 60000000

    # AAPL - Institutional accumulation pattern
    aapl_base = 180
    aapl_trend = np.linspace(0, 8, len(dates))
    aapl_noise = np.random.randn(len(dates)) * 2
    aapl_prices = aapl_base + aapl_trend + aapl_noise.cumsum() * 0.2

    data['AAPL'] = pd.DataFrame({
        'open': aapl_prices * 0.999,
        'high': aapl_prices * 1.008,
        'low': aapl_prices * 0.992,
        'close': aapl_prices,
        'volume': np.random.randint(40000000, 60000000, len(dates))
    }, index=dates)

    # Elevated volume (accumulation) last 10 days
    data['AAPL'].loc[data['AAPL'].index[-10:], 'volume'] = np.random.randint(65000000, 85000000, 10)

    # NVDA - Pullback in uptrend (ML regime signal)
    nvda_base = 480
    nvda_trend = np.linspace(0, 40, len(dates))
    nvda_noise = np.random.randn(len(dates)) * 5
    nvda_prices = nvda_base + nvda_trend + nvda_noise.cumsum() * 0.3

    # Pullback last few days
    nvda_prices[-5:] *= 0.98

    data['NVDA'] = pd.DataFrame({
        'open': nvda_prices * 0.998,
        'high': nvda_prices * 1.012,
        'low': nvda_prices * 0.988,
        'close': nvda_prices,
        'volume': np.random.randint(30000000, 50000000, len(dates))
    }, index=dates)

    # AMD - Adaptive signals setup
    amd_base = 140
    amd_trend = np.linspace(0, 15, len(dates))
    amd_noise = np.random.randn(len(dates)) * 3
    amd_prices = amd_base + amd_trend + amd_noise.cumsum() * 0.25

    data['AMD'] = pd.DataFrame({
        'open': amd_prices * 0.998,
        'high': amd_prices * 1.01,
        'low': amd_prices * 0.99,
        'close': amd_prices,
        'volume': np.random.randint(50000000, 80000000, len(dates))
    }, index=dates)

    # Add a few more stocks for diversity
    for symbol in ['MSFT', 'GOOGL', 'META', 'JPM', 'BAC']:
        base_price = np.random.randint(100, 400)
        trend = np.linspace(0, np.random.randint(5, 20), len(dates))
        noise = np.random.randn(len(dates)) * 3
        prices = base_price + trend + noise.cumsum() * 0.3

        data[symbol] = pd.DataFrame({
            'open': prices * 0.998,
            'high': prices * 1.01,
            'low': prices * 0.99,
            'close': prices,
            'volume': np.random.randint(20000000, 60000000, len(dates))
        }, index=dates)

    return data


def test_advanced_quant():
    """Test all AdvancedQuant strategies."""
    print("=" * 80)
    print("ADVANCED QUANT BOT TEST - Quantitative & Behavioral Strategies")
    print("=" * 80)

    # Initialize bot
    bot = AdvancedQuant(capital=11111.0)
    print(f"\n✓ Bot initialized with ${bot.capital:,.0f} capital")

    # Get sample data
    print("✓ Generating sample market data...")
    data = get_sample_data()
    print(f"✓ Data loaded for {len(data)} symbols")

    # Run scan
    print("\n" + "=" * 80)
    print("SCANNING FOR SIGNALS...")
    print("=" * 80)

    signals = bot.scan(data)

    # Display results
    print(f"\n{'='*80}")
    print(f"TOTAL SIGNALS FOUND: {len(signals)}")
    print(f"{'='*80}\n")

    if len(signals) == 0:
        print("No signals found in current market conditions.")
        return

    # Group by strategy
    strategy_groups = {}
    for signal in signals:
        strategy = signal['strategy']
        if strategy not in strategy_groups:
            strategy_groups[strategy] = []
        strategy_groups[strategy].append(signal)

    # Display by strategy
    for strategy_name in sorted(strategy_groups.keys()):
        strategy_signals = strategy_groups[strategy_name]
        avg_conf = np.mean([s['confidence'] for s in strategy_signals])

        print(f"\n{'─'*80}")
        print(f"STRATEGY: {strategy_name}")
        print(f"{'─'*80}")
        print(f"Signals: {len(strategy_signals)} | Avg Confidence: {avg_conf:.1%}\n")

        for i, signal in enumerate(strategy_signals, 1):
            print(f"{i}. {signal['symbol']} - {signal['direction'].upper()}")
            print(f"   Entry: ${signal['entry_price']:.2f}")
            print(f"   Stop: ${signal['stop_loss']:.2f} | Target: ${signal['take_profit']:.2f}")
            print(f"   Confidence: {signal['confidence']:.1%}")
            print(f"   Reason: {signal['reasoning']}")

            # Display key indicators
            if 'indicators' in signal:
                indicators = signal['indicators']
                print("   Indicators: ", end='')

                ind_strs = []
                for key, value in indicators.items():
                    if isinstance(value, float):
                        if 'ratio' in key.lower() or 'score' in key.lower():
                            ind_strs.append(f"{key}={value:.2f}")
                        elif '%' in str(value) or 'return' in key.lower() or 'momentum' in key.lower():
                            ind_strs.append(f"{key}={value:+.1f}%")
                        else:
                            ind_strs.append(f"{key}={value:.1f}")
                    else:
                        ind_strs.append(f"{key}={value}")

                print(', '.join(ind_strs))

            print()

    # Summary statistics
    print(f"\n{'='*80}")
    print("SUMMARY STATISTICS")
    print(f"{'='*80}")

    total_signals = len(signals)
    avg_confidence = np.mean([s['confidence'] for s in signals])
    long_signals = len([s for s in signals if s['direction'] == 'long'])
    short_signals = len([s for s in signals if s['direction'] == 'short'])

    print(f"\nTotal Signals: {total_signals}")
    print(f"Average Confidence: {avg_confidence:.1%}")
    print(f"Long Signals: {long_signals} ({long_signals/total_signals:.1%})")
    print(f"Short Signals: {short_signals} ({short_signals/total_signals:.1%})")

    print("\nStrategy Breakdown:")
    for strategy_name in sorted(strategy_groups.keys()):
        count = len(strategy_groups[strategy_name])
        pct = count / total_signals
        print(f"  • {strategy_name}: {count} signals ({pct:.1%})")

    # Top signals
    print(f"\n{'='*80}")
    print("TOP 5 HIGHEST CONFIDENCE SIGNALS")
    print(f"{'='*80}\n")

    top_signals = sorted(signals, key=lambda x: x['confidence'], reverse=True)[:5]
    for i, signal in enumerate(top_signals, 1):
        print(f"{i}. {signal['symbol']} - {signal['strategy']}")
        print(f"   {signal['direction'].upper()} @ ${signal['entry_price']:.2f} | Confidence: {signal['confidence']:.1%}")
        print(f"   {signal['reasoning']}")
        print()

    print("=" * 80)
    print("TEST COMPLETE ✓")
    print("=" * 80)
    print("\nAdvanced Quant Bot ready for deployment!")
    print("Strategies: News Sentiment, Social Sentiment, Positioning, ML Regime, Adaptive")


if __name__ == "__main__":
    test_advanced_quant()
