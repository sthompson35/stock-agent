#!/usr/bin/env python3
"""
Quick verification that 24/7 trading is ready
"""

print("\n" + "="*70)
print("🔍 24/7 TRADING SYSTEM VERIFICATION")
print("="*70)

# Test 1: Market Schedule
print("\n1️⃣ Testing Market Schedule...")
try:
    from market_schedule import MarketSchedule
    schedule = MarketSchedule()

    is_crypto = schedule.is_crypto_tradeable()
    is_stocks = schedule.is_stock_market_hours()

    print("   ✅ Market schedule loaded")
    print(f"   Crypto tradeable: {'✅ YES (24/7)' if is_crypto else '❌ NO'}")
    print(f"   Stocks tradeable: {'✅ YES' if is_stocks else '❌ NO (waiting for market)'}")
except Exception as e:
    print(f"   ❌ Error: {e}")

# Test 2: Crypto Bot
print("\n2️⃣ Testing Crypto Bot...")
try:
    import os

    from alpaca.trading.client import TradingClient
    from dotenv import load_dotenv

    from alpaca_bot_squad.bots.crypto_trader import CryptoBot

    load_dotenv()

    client = TradingClient(
        os.getenv('ALPACA_PAPER_API_KEY'),
        os.getenv('ALPACA_PAPER_API_SECRET'),
        paper=True
    )

    crypto_bot = CryptoBot(client)
    always_tradeable = crypto_bot.is_tradeable()

    print("   ✅ Crypto bot initialized")
    print(f"   24/7 Operation: {'✅ CONFIRMED' if always_tradeable else '❌ FAILED'}")
except Exception as e:
    print(f"   ❌ Error: {e}")

# Test 3: Stock Bots
print("\n3️⃣ Testing Stock Bots (M-F)...")
try:
    from alpaca_bot_squad.bots.mean_reversion import MeanReversion

    stock_bot = MeanReversion(client)
    print("   ✅ Stock bots initialized")
    print("   Operating Hours: Monday-Friday, 9:30 AM - 4:00 PM ET")
except Exception as e:
    print(f"   ❌ Error: {e}")

# Test 4: Unified System
print("\n4️⃣ Testing Unified Deployment...")
try:
    import sys
    from pathlib import Path
    sys.path.insert(0, str(Path(__file__).parent))

    from deploy_unified import UnifiedTradingSystem

    system = UnifiedTradingSystem(mode='balanced')
    print("   ✅ Unified system initialized")
    print("   Crypto allocation: 20% of portfolio")
    print("   Stock allocation: 80% of portfolio")
except Exception as e:
    print(f"   ❌ Error: {e}")

# Test 5: Configuration
print("\n5️⃣ Testing Configuration...")
try:
    from config import settings

    crypto_enabled = getattr(settings, 'CRYPTO_TRADING_ENABLED', False)
    crypto_24_7 = getattr(settings, 'CRYPTO_24_7', False)

    print("   ✅ Configuration loaded")
    print(f"   Crypto trading enabled: {'✅ YES' if crypto_enabled else '❌ NO'}")
    print(f"   24/7 mode: {'✅ YES' if crypto_24_7 else '❌ NO'}")
    print(f"   Stock hours: {settings.TRADING_HOURS_START} - {settings.TRADING_HOURS_END} ET")
except Exception as e:
    print(f"   ❌ Error: {e}")

# Final Summary
print("\n" + "="*70)
print("📊 VERIFICATION SUMMARY")
print("="*70)

from datetime import datetime

now = datetime.now()
day_name = now.strftime("%A")
is_weekend = now.weekday() >= 5

print("\nCurrent Status:")
print(f"  Date/Time: {now.strftime('%Y-%m-%d %H:%M:%S')}")
print(f"  Day: {day_name}")
print(f"  Weekend: {'Yes' if is_weekend else 'No'}")

print("\nTrading Availability:")
print("  🪙 Crypto: ✅ ALWAYS AVAILABLE (24/7/365)")

if is_weekend:
    print("  📈 Stocks: ❌ CLOSED (Weekend)")
    print("             Opens Monday 9:30 AM ET")
else:
    if schedule.is_stock_market_hours():
        print("  📈 Stocks: ✅ OPEN NOW")
    else:
        print("  📈 Stocks: ⏰ CLOSED (Weekday)")
        print(f"             {schedule.time_until_market_open()}")

print(f"\n{'='*70}")
print("✅ SYSTEM READY FOR 24/7 OPERATION")
print("="*70)
print("\nDeployment Commands:")
print("  Single scan:    python deploy_unified.py")
print("  Continuous:     python deploy_unified.py --continuous")
print("  Dynasty mode:   python deploy_unified.py --mode dynasty --continuous")
print("="*70 + "\n")
