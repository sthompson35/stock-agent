#!/usr/bin/env python3
"""
Automated Morning Preparation
Runs comprehensive pre-market checks and generates reports
Can be scheduled to run automatically before market open
"""

import subprocess
import sys
from datetime import datetime

import pytz


def run_command(command, description):
    """Run a command and report status"""
    print(f"\n{'='*80}")
    print(f"Running: {description}")
    print(f"{'='*80}")

    try:
        subprocess.run(
            command,
            shell=True,
            check=True,
            capture_output=False,
            text=True
        )
        print(f"✅ Completed: {description}")
        return True
    except subprocess.CalledProcessError as e:
        print(f"❌ Failed: {description}")
        print(f"Error: {str(e)}")
        return False

def main():
    """Run all morning preparation tasks"""
    now = datetime.now(pytz.timezone('US/Eastern'))

    print("\n" + "="*80)
    print(f"{'🌅 AUTOMATED MORNING PREPARATION 🌅':^80}")
    print(f"{now.strftime('%A, %B %d, %Y - %I:%M:%S %p ET'):^80}")
    print("="*80)

    python_exe = sys.executable

    tasks = [
        # 1. Morning briefing
        (f"{python_exe} morning_briefing.py", "Morning Briefing"),

        # 2. System verification
        (f"{python_exe} verify_24_7.py", "24/7 System Verification"),

        # 3. Generate key level charts for top symbols
        (f"{python_exe} key_levels_chart.py SPY", "Generate SPY Chart"),
        (f"{python_exe} key_levels_chart.py QQQ", "Generate QQQ Chart"),
        (f"{python_exe} key_levels_chart.py BTC-USD", "Generate BTC Chart"),
        (f"{python_exe} key_levels_chart.py ETH-USD", "Generate ETH Chart"),

        # 4. Levels dashboard (quick check)
        # Note: This is interactive, so we skip in automated mode
        # (f"{python_exe} levels_dashboard.py", "Levels Dashboard"),

        # 5. Quick status check
        (f"{python_exe} quick_status_check.py", "Quick Status Check"),
    ]

    results = []

    for command, description in tasks:
        success = run_command(command, description)
        results.append((description, success))

    # Summary
    print("\n" + "="*80)
    print("PREPARATION SUMMARY")
    print("="*80)

    for description, success in results:
        status = "✅ PASS" if success else "❌ FAIL"
        print(f"{status} - {description}")

    total = len(results)
    passed = sum(1 for _, success in results if success)

    print("\n" + "="*80)
    if passed == total:
        print(f"{'✅ ALL PREPARATION TASKS COMPLETED SUCCESSFULLY ✅':^80}")
        print(f"{'SYSTEM READY FOR MARKET OPEN':^80}")
    else:
        print(f"{'⚠️ SOME TASKS FAILED - REVIEW ABOVE ⚠️':^80}")
        print(f"{f'Passed: {passed}/{total}':^80}")
    print("="*80)

    print(f"\nGenerated at: {now.strftime('%Y-%m-%d %I:%M:%S %p ET')}")
    print("Charts location: data/charts/")
    print("\nNext steps:")
    print("  1. Review morning briefing output above")
    print("  2. Check charts in data/charts/")
    print("  3. Deploy bots: python deploy_unified.py --continuous --mode balanced")
    print()

if __name__ == "__main__":
    main()
