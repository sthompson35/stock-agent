#!/usr/bin/env python3
"""
DAILY PROFIT STRATEGY RUNNER
Runs the Ultimate Profit Strategy every weekday at 9:30 AM ET
"""

import sys
import time
from datetime import datetime
from pathlib import Path

import schedule

# Add src to path
sys.path.insert(0, str(Path(__file__).parent / 'src'))

def run_daily_strategy():
    """Run the ultimate profit strategy"""
    print(f"\n{'='*60}")
    print(f"DAILY STRATEGY RUN - {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    print(f"{'='*60}")

    # Import and run the strategy
    try:
        from ultimate_profit_strategy_v2 import UltimateProfitStrategy

        strategy = UltimateProfitStrategy()
        strategy.run_strategy()
        strategy.monitor_positions()

        print("\n✅ Daily strategy completed successfully")

    except Exception as e:
        print(f"❌ Error running daily strategy: {e}")

def schedule_weekday_runs():
    """Schedule strategy to run on weekdays at 9:30 AM ET"""
    # Run Monday through Friday at 9:30 AM ET
    schedule.every().monday.at("09:30").do(run_daily_strategy)
    schedule.every().tuesday.at("09:30").do(run_daily_strategy)
    schedule.every().wednesday.at("09:30").do(run_daily_strategy)
    schedule.every().thursday.at("09:30").do(run_daily_strategy)
    schedule.every().friday.at("09:30").do(run_daily_strategy)

    print("📅 Strategy scheduled for weekdays at 9:30 AM ET")
    print("Press Ctrl+C to stop the scheduler")

    # Keep the script running
    while True:
        schedule.run_pending()
        time.sleep(60)  # Check every minute

if __name__ == "__main__":
    if len(sys.argv) > 1 and sys.argv[1] == "--schedule":
        # Run as scheduled service
        schedule_weekday_runs()
    else:
        # Run once immediately
        run_daily_strategy()
