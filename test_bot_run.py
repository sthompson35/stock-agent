#!/usr/bin/env python3
"""
Test Trading Bot - Simple Test Run

Tests the trading bot setup with a single strategy.
"""

import sys
from pathlib import Path

# Add src to path
root_path = Path(__file__).parent
sys.path.insert(0, str(root_path))
sys.path.insert(0, str(root_path / 'src'))

print("="*60)
print("TESTING STOCK TRADING BOT")
print("="*60)
print("\n1. Importing required modules...")

try:
    from agent.bots.momentum_bot import MomentumBot
    print("   ✓ MomentumBot imported successfully")
except Exception as e:
    print(f"   ✗ Failed to import MomentumBot: {e}")
    sys.exit(1)

try:
    from config.logging_config import setup_logging
    print("   ✓ Logging config imported successfully")
except Exception as e:
    print(f"   ✗ Failed to import logging config: {e}")
    sys.exit(1)

print("\n2. Setting up logging...")
try:
    setup_logging(level='INFO')
    print("   ✓ Logging configured")
except Exception as e:
    print(f"   ✗ Failed to setup logging: {e}")
    sys.exit(1)

print("\n3. Creating bot instance...")
symbols = ["AAPL", "MSFT"]
print(f"   Trading symbols: {', '.join(symbols)}")

try:
    bot = MomentumBot(
        symbols=symbols,
        lookback_period=20,
        roc_threshold=2.0,
        ma_period=50,
        max_position_size=500.0,
        stop_loss_pct=0.03,
        take_profit_pct=0.06,
        update_interval=60  # Check every 60 seconds
    )
    print("   ✓ Bot created successfully")
except Exception as e:
    print(f"   ✗ Failed to create bot: {e}")
    import traceback
    traceback.print_exc()
    sys.exit(1)

print("\n4. Starting bot (will run for 2 minutes)...")
print("="*60)
print("BOT IS NOW RUNNING")
print("Press Ctrl+C to stop")
print("="*60)

try:
    import time

    # Run for 2 minutes then stop
    start_time = time.time()
    bot.start()

    # Let it run for 2 minutes
    while time.time() - start_time < 120:
        time.sleep(1)

    print("\n" + "="*60)
    print("TEST COMPLETED - Stopping bot")
    print("="*60)
    bot.stop()

except KeyboardInterrupt:
    print("\n\n" + "="*60)
    print("Bot stopped by user")
    print("="*60)
    bot.stop()
except Exception as e:
    print(f"\n\nError running bot: {e}")
    import traceback
    traceback.print_exc()
    sys.exit(1)

print("\n✓ Bot test completed successfully!")
print("Check the logs/ directory for detailed logs")
