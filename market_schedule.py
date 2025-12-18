#!/usr/bin/env python3
"""
Market Schedule Manager
Handles trading schedules for different asset types
- Stocks/ETFs/Options: Monday-Friday, 9:30 AM - 4:00 PM ET
- Crypto: 24/7/365
"""

from datetime import datetime, time
from typing import Any, Dict

import pytz


class MarketSchedule:
    """Manages market hours and trading schedules"""

    def __init__(self):
        self.eastern = pytz.timezone('US/Eastern')

        # US Stock Market Hours (NYSE/NASDAQ)
        self.stock_market_start = time(9, 30)  # 9:30 AM ET
        self.stock_market_end = time(16, 0)    # 4:00 PM ET

        # Extended hours (optional)
        self.pre_market_start = time(4, 0)     # 4:00 AM ET
        self.after_hours_end = time(20, 0)     # 8:00 PM ET

    def get_current_time_et(self) -> datetime:
        """Get current time in Eastern Time"""
        return datetime.now(self.eastern)

    def is_weekend(self) -> bool:
        """Check if today is weekend"""
        now = self.get_current_time_et()
        return now.weekday() >= 5  # Saturday=5, Sunday=6

    def is_stock_market_hours(self, include_extended: bool = False) -> bool:
        """
        Check if current time is during stock market hours

        Args:
            include_extended: Include pre-market and after-hours
        """
        # Weekend check
        if self.is_weekend():
            return False

        now = self.get_current_time_et()
        current_time = now.time()

        if include_extended:
            # Pre-market to after-hours
            return self.pre_market_start <= current_time <= self.after_hours_end
        else:
            # Regular market hours only
            return self.stock_market_start <= current_time <= self.stock_market_end

    def is_crypto_tradeable(self) -> bool:
        """Crypto is always tradeable (24/7/365)"""
        return True

    def get_asset_trading_status(self) -> Dict[str, Any]:
        """Get trading status for all asset types"""
        now = self.get_current_time_et()

        stock_open = self.is_stock_market_hours(include_extended=False)
        extended_open = self.is_stock_market_hours(include_extended=True)

        status = {
            'timestamp': now.strftime('%Y-%m-%d %H:%M:%S %Z'),
            'day_of_week': now.strftime('%A'),
            'is_weekend': self.is_weekend(),

            'stocks': {
                'tradeable': stock_open,
                'status': '🟢 OPEN' if stock_open else '🔴 CLOSED',
                'hours': '9:30 AM - 4:00 PM ET',
                'days': 'Monday - Friday'
            },

            'etfs': {
                'tradeable': stock_open,
                'status': '🟢 OPEN' if stock_open else '🔴 CLOSED',
                'hours': '9:30 AM - 4:00 PM ET',
                'days': 'Monday - Friday'
            },

            'options': {
                'tradeable': stock_open,
                'status': '🟢 OPEN' if stock_open else '🔴 CLOSED',
                'hours': '9:30 AM - 4:00 PM ET',
                'days': 'Monday - Friday'
            },

            'crypto': {
                'tradeable': True,
                'status': '🟢 OPEN (24/7)',
                'hours': '24/7',
                'days': 'Every day'
            },

            'extended_hours': {
                'available': extended_open and not stock_open,
                'status': '🟡 EXTENDED' if (extended_open and not stock_open) else '🔴 CLOSED',
                'pre_market': '4:00 AM - 9:30 AM ET',
                'after_hours': '4:00 PM - 8:00 PM ET'
            }
        }

        return status

    def get_tradeable_assets(self) -> list:
        """Get list of currently tradeable asset types"""
        tradeable = []

        # Crypto is always tradeable
        tradeable.append('crypto')

        # Check stock market
        if self.is_stock_market_hours():
            tradeable.extend(['stocks', 'etfs', 'options'])

        return tradeable

    def get_next_market_open(self) -> datetime:
        """Get next stock market opening time"""
        now = self.get_current_time_et()

        # If it's a weekday and before market close
        if now.weekday() < 5:  # Monday-Friday
            if now.time() < self.stock_market_start:
                # Market opens today
                return now.replace(
                    hour=self.stock_market_start.hour,
                    minute=self.stock_market_start.minute,
                    second=0
                )
            elif now.time() < self.stock_market_end:
                # Market is currently open
                return now

        # Calculate next Monday 9:30 AM
        days_ahead = (7 - now.weekday()) % 7
        if days_ahead == 0:  # If today is Monday but market closed
            days_ahead = 1 if now.time() >= self.stock_market_end else 0

        next_open = now.replace(
            hour=self.stock_market_start.hour,
            minute=self.stock_market_start.minute,
            second=0
        )
        next_open = next_open.replace(day=now.day + days_ahead)

        return next_open

    def time_until_market_open(self) -> str:
        """Get human-readable time until next market open"""
        if self.is_stock_market_hours():
            return "Market is currently OPEN"

        next_open = self.get_next_market_open()
        now = self.get_current_time_et()

        delta = next_open - now
        hours = delta.seconds // 3600
        minutes = (delta.seconds % 3600) // 60

        if delta.days > 0:
            return f"{delta.days} day(s), {hours} hour(s) until market opens"
        else:
            return f"{hours} hour(s), {minutes} minute(s) until market opens"


def print_market_status():
    """Print detailed market status"""
    schedule = MarketSchedule()
    status = schedule.get_asset_trading_status()

    print("\n" + "="*70)
    print("📅 MARKET SCHEDULE STATUS")
    print("="*70)
    print(f"Current Time: {status['timestamp']}")
    print(f"Day: {status['day_of_week']}")
    print(f"Weekend: {'Yes' if status['is_weekend'] else 'No'}")

    print(f"\n{'='*70}")
    print("🎯 ASSET CLASS TRADING STATUS")
    print(f"{'='*70}")

    for asset_type, info in status.items():
        if asset_type not in ['timestamp', 'day_of_week', 'is_weekend', 'extended_hours']:
            print(f"\n{asset_type.upper()}:")
            print(f"  Status: {info['status']}")
            print(f"  Tradeable: {'✅ Yes' if info['tradeable'] else '❌ No'}")
            print(f"  Hours: {info['hours']}")
            print(f"  Days: {info['days']}")

    print(f"\n{'='*70}")
    print("⏰ MARKET TIMING")
    print(f"{'='*70}")
    print(f"Time until market opens: {schedule.time_until_market_open()}")

    tradeable = schedule.get_tradeable_assets()
    print(f"\nCurrently tradeable: {', '.join(tradeable).upper()}")
    print("="*70 + "\n")


if __name__ == "__main__":
    print_market_status()
