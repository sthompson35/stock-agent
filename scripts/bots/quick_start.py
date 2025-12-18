#!/usr/bin/env python3
"""
Quick Start - Alpaca Bot Squadron Launcher
Interactive launcher for all 9 trading bots
"""

import os
import sys
from pathlib import Path

# Add project root to path
root_path = Path(__file__).parent.parent.parent
sys.path.insert(0, str(root_path))

# Set environment variables for Alpaca (will use real keys if available)
os.environ.setdefault('APCA_API_KEY_ID', os.getenv('APCA_API_KEY_ID', 'test'))
os.environ.setdefault('APCA_API_SECRET_KEY', os.getenv('APCA_API_SECRET_KEY', 'test'))

def print_menu():
    print("\n" + "="*60)
    print("🚀 ALPACA BOT SQUADRON LAUNCHER")
    print("="*60)
    print("\nAvailable Bots:")
    print("  1. Mean Reversion - BB & RSI oversold/overbought")
    print("  2. Trend Rider - Time-series momentum & pullbacks")
    print("  3. Breakout Scalper - Volume-confirmed breakouts")
    print("  4. Momentum Rotation - Sector rotation strategy")
    print("  5. Relative Strength - RS/RSM (IBD-style)")
    print("  6. Volatility Momentum - ATR & volatility plays")
    print("  7. Dividend Defensive - High-yield dividend stocks")
    print("  8. Pairs Trader - Statistical arbitrage")
    print("  9. Crypto 24/7 - BTC/ETH round-the-clock")
    print("  0. Exit")
    print("="*60)

def launch_mean_reversion():
    from alpaca_bot_squad.bots.mean_reversion import MeanReversion

    print("\n🎯 Launching Mean Reversion Bot")
    print("Strategy: Bollinger Bands + RSI oversold/overbought")
    print("Watchlist: 15 symbols (SPY, QQQ, IWM, DIA, VOO, AAPL, MSFT, etc.)\n")

    bot = MeanReversion(client=None)
    signals = bot.scan(capital=11111)

    print(f"\n📊 Mean Reversion Signals ({len(signals)} found):")
    for i, s in enumerate(signals[:5], 1):
        print(f"\n{i}. {s['symbol']} - {s['action']}")
        print(f"   Price: ${s['price']:.2f} | RSI: {s['rsi']:.1f} | Confidence: {s['confidence']:.1%}")
        if s['action'] == 'BUY':
            print(f"   Target: ${s['target']:.2f} | Stop: ${s['stop_loss']:.2f}")

    return signals

def launch_trend_rider():
    from alpaca_bot_squad.bots.trend_rider import TrendRider

    print("\n🚀 Launching Trend Rider Bot")
    print("Strategies: Time-Series Momentum, Pullback-in-Trend, Breakout Momentum")
    print("Watchlist: 18 symbols (SPY, QQQ, AAPL, NVDA, GOOGL, META, etc.)\n")

    bot = TrendRider(client=None)
    signals = bot.scan(capital=11111)

    print(f"\n📊 Trend Rider Signals ({len(signals)} found):")
    for i, s in enumerate(signals[:5], 1):
        print(f"\n{i}. {s['symbol']} - {s['strategy']}")
        print(f"   Price: ${s['price']:.2f} | Confidence: {s['confidence']:.1%}")
        if 'trend_strength' in s:
            print(f"   Trend: {s['trend_strength']:.1f}% | 3M Mom: {s.get('momentum_3m', 0):.1f}%")
        elif 'pullback_depth' in s:
            print(f"   Pullback: {s['pullback_depth']:.1f}% | Dist 50MA: {s.get('dist_from_50', 0):.1f}%")
        print(f"   Stop: ${s.get('stop_loss', 0):.2f} | Target: ${s.get('take_profit', 0):.2f}")

    return signals

def launch_breakout_scalper():
    from alpaca_bot_squad.bots.breakout_scalper import BreakoutScalper

    print("\n⚡ Launching Breakout Scalper Bot")
    print("Strategy: 3-level volume-confirmed breakouts")
    print("Watchlist: 15 symbols (NVDA, AMD, TSLA, COIN, MSTR, PLTR, etc.)\n")

    bot = BreakoutScalper(client=None)
    signals = bot.scan(capital=11111)

    print(f"\n📊 Breakout Signals ({len(signals)} found):")
    for i, s in enumerate(signals[:5], 1):
        print(f"\n{i}. {s['symbol']} - {s['strategy']}")
        print(f"   Price: ${s['price']:.2f} | Confidence: {s['confidence']:.1%}")
        print(f"   Breakout: ${s.get('breakout_level', 0):.2f} | Vol: {s.get('volume_surge', 0):.2f}x")
        print(f"   Stop: ${s.get('stop_loss', 0):.2f} | Target: ${s.get('take_profit', 0):.2f}")

    return signals

def launch_momentum_rotation():
    from alpaca_bot_squad.bots.momentum_rotation import MomentumRotation

    print("\n🔄 Launching Momentum Rotation Bot")
    print("Strategy: Sector rotation with composite momentum scoring")
    print("Coverage: 7 sectors, 50+ stocks\n")

    bot = MomentumRotation(client=None)
    signals = bot.scan(capital=11111)

    print(f"\n📊 Momentum Rotation Signals ({len(signals)} found):")
    for i, s in enumerate(signals[:5], 1):
        print(f"\n{i}. {s['symbol']} - {s.get('sector', 'Unknown')}")
        print(f"   Price: ${s['price']:.2f} | Confidence: {s['confidence']:.1%}")
        print(f"   Mom Score: {s.get('momentum_score', 0):.2f} | RS: {s.get('relative_strength', 0):.2f}")
        print(f"   Stop: ${s.get('stop_loss', 0):.2f} | Target: ${s.get('take_profit', 0):.2f}")

    try:
        print("\n📈 Sector Strength:")
        sector_rotation = bot.get_sector_rotation()
        for sector, strength in sector_rotation[:5]:
            print(f"   {sector}: {strength:.2f}")
    except:
        pass

    return signals

def launch_relative_strength():
    from alpaca_bot_squad.bots.relative_strength import RelativeStrength

    print("\n💪 Launching Relative Strength Bot")
    print("Strategy: RS/RSM (IBD-style rating 0-100)")
    print("Watchlist: 40 stocks across 5 sectors\n")

    bot = RelativeStrength(client=None)
    signals = bot.scan(capital=11111)

    print(f"\n📊 Relative Strength Signals ({len(signals)} found):")
    for i, s in enumerate(signals[:5], 1):
        print(f"\n{i}. {s['symbol']}")
        print(f"   Price: ${s['price']:.2f} | Confidence: {s['confidence']:.1%}")
        print(f"   RS Rating: {s.get('rs_rating', 0):.0f}/100 | Price Strength: {s.get('price_strength', 0):.1f}")
        print(f"   Stop: ${s.get('stop_loss', 0):.2f} | Target: ${s.get('take_profit', 0):.2f}")

    return signals

def launch_volatility_momentum():
    from alpaca_bot_squad.bots.volatility_momentum import VolatilityMomentum

    print("\n⚡ Launching Volatility Momentum Bot")
    print("Strategy: ATR-based volatility plays")
    print("Watchlist: 15 high-volatility stocks\n")

    bot = VolatilityMomentum(client=None)
    signals = bot.scan(capital=11111)

    print(f"\n📊 Volatility Signals ({len(signals)} found):")
    for i, s in enumerate(signals[:5], 1):
        print(f"\n{i}. {s['symbol']}")
        print(f"   Price: ${s['price']:.2f} | Confidence: {s['confidence']:.1%}")
        print(f"   Volatility: {s.get('volatility', 0):.1f}% | Momentum: {s.get('momentum', 0):.1f}%")
        print(f"   Stop: ${s.get('stop_loss', 0):.2f} | Target: ${s.get('take_profit', 0):.2f}")

    return signals

def launch_dividend_defensive():
    from alpaca_bot_squad.bots.dividend_defensive import DividendDefensive

    print("\n💰 Launching Dividend Defensive Bot")
    print("Strategy: High-yield dividend stocks with value screens")
    print("Watchlist: 18 dividend aristocrats & REITs\n")

    bot = DividendDefensive(client=None)
    signals = bot.scan(capital=11111)

    print(f"\n📊 Dividend Signals ({len(signals)} found):")
    for i, s in enumerate(signals[:5], 1):
        print(f"\n{i}. {s['symbol']}")
        print(f"   Price: ${s['price']:.2f} | Confidence: {s['confidence']:.1%}")
        print(f"   Yield: {s.get('dividend_yield', 0):.2f}% | Value Score: {s.get('value_score', 0):.1f}")
        print(f"   Stop: ${s.get('stop_loss', 0):.2f} | Target: ${s.get('take_profit', 0):.2f}")

    return signals

def launch_pairs_trader():
    from alpaca_bot_squad.bots.pairs_trader import PairsTrader

    print("\n🔗 Launching Pairs Trader Bot")
    print("Strategy: Statistical arbitrage pairs")
    print("Pairs: Sector-correlated stocks\n")

    bot = PairsTrader(client=None)
    signals = bot.scan(capital=11111)

    print(f"\n📊 Pairs Signals ({len(signals)} found):")
    for i, s in enumerate(signals[:5], 1):
        print(f"\n{i}. {s.get('pair', 'N/A')} - {s['action']}")
        print(f"   Spread: {s.get('spread', 0):.3f} | Z-Score: {s.get('z_score', 0):.2f}")
        print(f"   Confidence: {s['confidence']:.1%}")

    return signals

def launch_crypto_24_7():
    from alpaca_bot_squad.bots.crypto_trader import CryptoTrader

    print("\n₿ Launching Crypto 24/7 Bot")
    print("Strategy: BTC/ETH/DOGE/LTC round-the-clock trading")
    print("Watchlist: 7 major cryptocurrencies\n")

    bot = CryptoTrader(client=None)
    signals = bot.scan(capital=11111)

    print(f"\n📊 Crypto Signals ({len(signals)} found):")
    for i, s in enumerate(signals[:5], 1):
        print(f"\n{i}. {s['symbol']} - {s['action']}")
        print(f"   Price: ${s['price']:.2f} | Confidence: {s['confidence']:.1%}")
        print(f"   Volatility: {s.get('volatility', 0):.1f}% | Momentum: {s.get('momentum', 0):.1f}%")
        if s['action'] == 'BUY':
            print(f"   Stop: ${s.get('stop_loss', 0):.2f} | Target: ${s.get('take_profit', 0):.2f}")

    return signals

def main():
    bots = {
        '1': ('Mean Reversion', launch_mean_reversion),
        '2': ('Trend Rider', launch_trend_rider),
        '3': ('Breakout Scalper', launch_breakout_scalper),
        '4': ('Momentum Rotation', launch_momentum_rotation),
        '5': ('Relative Strength', launch_relative_strength),
        '6': ('Volatility Momentum', launch_volatility_momentum),
        '7': ('Dividend Defensive', launch_dividend_defensive),
        '8': ('Pairs Trader', launch_pairs_trader),
        '9': ('Crypto 24/7', launch_crypto_24_7)
    }

    while True:
        print_menu()
        choice = input("\nSelect a bot (0-9): ").strip()

        if choice == '0':
            print("\n👋 Exiting Bot Squadron Launcher...")
            break

        if choice in bots:
            name, launcher = bots[choice]
            print(f"\n🚀 Starting {name}...")

            try:
                launcher()
                input(f"\n✅ {name} scan complete. Press Enter to continue...")
            except KeyboardInterrupt:
                print(f"\n\n⚠️ {name} stopped by user")
            except Exception as e:
                print(f"\n\n❌ Error in {name}: {e}")
                import traceback
                traceback.print_exc()
                input("\nPress Enter to continue...")
        else:
            print("\n⚠️ Invalid choice. Please select 0-9.")

if __name__ == "__main__":
    main()
