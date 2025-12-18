#!/usr/bin/env python3
"""
Advanced Portfolio Protection System
Implements multiple layers of downside protection
"""

import os

import yfinance as yf
from alpaca.data.historical import StockHistoricalDataClient
from alpaca.trading.client import TradingClient
from alpaca.trading.enums import OrderClass, OrderSide, QueryOrderStatus, TimeInForce
from alpaca.trading.requests import (
    GetOrdersRequest,
    MarketOrderRequest,
    StopLossRequest,
    TrailingStopOrderRequest,
)
from dotenv import load_dotenv

load_dotenv()

# Initialize clients
api_key = os.getenv('ALPACA_PAPER_API_KEY')
api_secret = os.getenv('ALPACA_PAPER_API_SECRET')
client = TradingClient(api_key, api_secret, paper=True)
data_client = StockHistoricalDataClient(api_key, api_secret)


def analyze_portfolio_risk():
    """Analyze current portfolio risk levels"""
    print("\n" + "="*70)
    print("📊 PORTFOLIO RISK ANALYSIS")
    print("="*70)

    account = client.get_account()
    positions = client.get_all_positions()

    portfolio_value = float(account.portfolio_value)

    # Calculate position concentrations
    concentrations = []
    high_risk_positions = []

    for pos in positions:
        value = float(pos.market_value)
        pct = (value / portfolio_value) * 100
        unrealized_pl_pct = float(pos.unrealized_plpc) * 100

        concentrations.append({
            'symbol': pos.symbol,
            'value': value,
            'pct': pct,
            'pl_pct': unrealized_pl_pct,
            'qty': float(pos.qty)
        })

        # Flag high-risk positions
        if pct > 10:  # More than 10% of portfolio
            high_risk_positions.append(f"{pos.symbol} ({pct:.1f}% concentration)")
        if unrealized_pl_pct < -2:  # Losing more than 2%
            high_risk_positions.append(f"{pos.symbol} ({unrealized_pl_pct:.1f}% loss)")

    # Sort by concentration
    concentrations.sort(key=lambda x: x['pct'], reverse=True)

    print(f"\n💰 Portfolio Value: ${portfolio_value:,.2f}")
    print(f"📍 Total Positions: {len(positions)}")

    print("\n🎯 TOP 10 CONCENTRATIONS:")
    for i, conc in enumerate(concentrations[:10], 1):
        status = "🟢" if conc['pl_pct'] > 0 else "🔴"
        print(f"  {i:2}. {status} {conc['symbol']:6} - ${conc['value']:>10,.2f} ({conc['pct']:>5.1f}%) | P/L: {conc['pl_pct']:>6.1f}%")

    if high_risk_positions:
        print("\n⚠️  HIGH RISK ALERTS:")
        for risk in high_risk_positions[:10]:
            print(f"  • {risk}")
    else:
        print("\n✅ No high-risk concentrations detected")

    return concentrations


def check_existing_protection():
    """Check existing protective orders"""
    print("\n" + "="*70)
    print("🛡️  EXISTING PROTECTION STATUS")
    print("="*70)

    request = GetOrdersRequest(status=QueryOrderStatus.OPEN)
    orders = client.get_orders(filter=request)

    stop_orders = []
    trailing_stops = []
    limit_orders = []

    for order in orders:
        if order.type == 'stop':
            stop_orders.append(order)
        elif order.type == 'trailing_stop':
            trailing_stops.append(order)
        elif order.type == 'limit' and order.side == OrderSide.SELL:
            limit_orders.append(order)

    print("\n📊 Protection Summary:")
    print(f"  🔴 Stop Loss Orders: {len(stop_orders)}")
    print(f"  📉 Trailing Stops: {len(trailing_stops)}")
    print(f"  🟢 Take Profit Orders: {len(limit_orders)}")
    print(f"  📋 Total Protective Orders: {len(orders)}")

    return {
        'stop_loss': stop_orders,
        'trailing_stop': trailing_stops,
        'take_profit': limit_orders
    }


def upgrade_to_trailing_stops(trail_percent=2.0):
    """Upgrade fixed stop losses to trailing stops"""
    print("\n" + "="*70)
    print(f"🔄 UPGRADING TO TRAILING STOPS ({trail_percent}%)")
    print("="*70)

    positions = client.get_all_positions()
    request = GetOrdersRequest(status=QueryOrderStatus.OPEN)
    existing_orders = client.get_orders(filter=request)

    # Get symbols with existing stop orders
    symbols_with_stops = {order.symbol for order in existing_orders if order.type == 'stop'}

    success_count = 0
    skip_count = 0
    error_count = 0

    for pos in positions:
        symbol = pos.symbol
        qty = float(pos.qty)

        # Skip if already has trailing stop
        has_trailing = any(o.symbol == symbol and o.type == 'trailing_stop'
                          for o in existing_orders)

        if has_trailing:
            print(f"⏭️  {symbol:6} - Already has trailing stop")
            skip_count += 1
            continue

        try:
            # Cancel existing stop loss if present
            if symbol in symbols_with_stops:
                for order in existing_orders:
                    if order.symbol == symbol and order.type == 'stop':
                        client.cancel_order_by_id(order.id)
                        print(f"🗑️  {symbol:6} - Cancelled fixed stop loss")

            # Place trailing stop order
            trailing_data = TrailingStopOrderRequest(
                symbol=symbol,
                qty=qty,
                side=OrderSide.SELL,
                time_in_force=TimeInForce.GTC,
                trail_percent=trail_percent
            )

            order = client.submit_order(trailing_data)
            print(f"✅ {symbol:6} - Trailing stop set ({trail_percent}% trail)")
            success_count += 1

        except Exception as e:
            print(f"❌ {symbol:6} - Error: {str(e)[:50]}")
            error_count += 1

    print("\n📊 RESULTS:")
    print(f"  ✅ Upgraded: {success_count}")
    print(f"  ⏭️  Skipped: {skip_count}")
    print(f"  ❌ Errors: {error_count}")


def add_hedge_positions():
    """Suggest hedge positions (inverse ETFs, VIX)"""
    print("\n" + "="*70)
    print("🛡️  PORTFOLIO HEDGING SUGGESTIONS")
    print("="*70)

    account = client.get_account()
    portfolio_value = float(account.portfolio_value)
    buying_power = float(account.buying_power)

    # Suggested hedge allocations (5-10% of portfolio)
    hedge_amount = portfolio_value * 0.05  # 5% hedge

    print(f"\n💡 Recommended Hedge: ${hedge_amount:,.2f} (5% of portfolio)")
    print(f"💵 Available Buying Power: ${buying_power:,.2f}")

    hedges = [
        {'symbol': 'SH', 'name': 'ProShares Short S&P500', 'desc': 'Inverse S&P 500'},
        {'symbol': 'PSQ', 'name': 'ProShares Short QQQ', 'desc': 'Inverse NASDAQ'},
        {'symbol': 'UVXY', 'name': 'Ultra VIX Short-Term', 'desc': 'Volatility spike'},
        {'symbol': 'VIXY', 'name': 'VIX Short-Term Futures', 'desc': 'Market fear'},
        {'symbol': 'TAIL', 'name': 'Cambria Tail Risk ETF', 'desc': 'Tail risk protection'},
    ]

    print("\n📋 HEDGE OPTIONS:")
    for i, hedge in enumerate(hedges, 1):
        try:
            # Get current price
            ticker = yf.Ticker(hedge['symbol'])
            price = ticker.info.get('currentPrice', ticker.info.get('regularMarketPrice', 0))

            if price:
                shares = int(hedge_amount / price)
                cost = shares * price
                print(f"\n  {i}. {hedge['symbol']} - {hedge['name']}")
                print(f"     {hedge['desc']}")
                print(f"     💵 Current Price: ${price:.2f}")
                print(f"     📊 Suggested: {shares} shares (${cost:,.2f})")
        except Exception:
            print(f"\n  {i}. {hedge['symbol']} - {hedge['name']}")
            print(f"     {hedge['desc']}")
            print("     ⚠️  Price data unavailable")

    print("\n💡 To implement hedge:")
    print("   python buy_all_stocks.py  # Then select hedge symbols manually")
    print("   Or use: quick_buy_stocks.py with hedge symbols")


def tighten_stops_on_losers(threshold=-2.0, new_stop_pct=1.5):
    """Tighten stop losses on positions already losing money"""
    print("\n" + "="*70)
    print("🎯 TIGHTENING STOPS ON LOSING POSITIONS")
    print(f"   Threshold: {threshold}% | New Stop: {new_stop_pct}%")
    print("="*70)

    positions = client.get_all_positions()
    request = GetOrdersRequest(status=QueryOrderStatus.OPEN)
    existing_orders = client.get_orders(filter=request)

    losers = []
    for pos in positions:
        unrealized_pl_pct = float(pos.unrealized_plpc) * 100
        if unrealized_pl_pct < threshold:
            losers.append({
                'symbol': pos.symbol,
                'qty': float(pos.qty),
                'pl_pct': unrealized_pl_pct,
                'current_price': float(pos.current_price),
                'avg_entry': float(pos.avg_entry_price)
            })

    if not losers:
        print("\n✅ No positions below threshold - portfolio performing well!")
        return

    print(f"\n⚠️  Found {len(losers)} positions below {threshold}%:\n")

    success_count = 0
    for pos in losers:
        symbol = pos['symbol']
        qty = pos['qty']
        current_price = pos['current_price']
        stop_price = round(current_price * (1 - new_stop_pct/100), 2)

        try:
            # Cancel existing stop for this symbol
            for order in existing_orders:
                if order.symbol == symbol and order.type in ['stop', 'trailing_stop']:
                    client.cancel_order_by_id(order.id)

            # Place tighter stop
            stop_data = MarketOrderRequest(
                symbol=symbol,
                qty=qty,
                side=OrderSide.SELL,
                time_in_force=TimeInForce.GTC,
                order_class=OrderClass.SIMPLE,
                stop_loss=StopLossRequest(stop_price=stop_price)
            )

            # Actually we need to use StopOrderRequest
            from alpaca.trading.requests import StopOrderRequest
            stop_data = StopOrderRequest(
                symbol=symbol,
                qty=qty,
                side=OrderSide.SELL,
                time_in_force=TimeInForce.GTC,
                stop_price=stop_price
            )

            client.submit_order(stop_data)
            print(f"✅ {symbol:6} - Tighter stop at ${stop_price:.2f} ({new_stop_pct}% from current)")
            success_count += 1

        except Exception as e:
            print(f"❌ {symbol:6} - Error: {str(e)[:50]}")

    print(f"\n📊 Tightened stops on {success_count} positions")


def position_sizing_check():
    """Check if any positions should be reduced"""
    print("\n" + "="*70)
    print("📏 POSITION SIZING ANALYSIS")
    print("="*70)

    account = client.get_account()
    positions = client.get_all_positions()

    portfolio_value = float(account.portfolio_value)
    max_position_pct = 15.0  # Max 15% per position

    oversized = []

    for pos in positions:
        value = float(pos.market_value)
        pct = (value / portfolio_value) * 100

        if pct > max_position_pct:
            excess_value = value - (portfolio_value * max_position_pct / 100)
            excess_shares = int(excess_value / float(pos.current_price))

            oversized.append({
                'symbol': pos.symbol,
                'current_pct': pct,
                'target_pct': max_position_pct,
                'total_shares': float(pos.qty),
                'shares_to_sell': excess_shares,
                'value_to_reduce': excess_value
            })

    if oversized:
        print(f"\n⚠️  OVERSIZED POSITIONS (>{max_position_pct}%):\n")
        for item in oversized:
            print(f"  {item['symbol']:6} - {item['current_pct']:.1f}% of portfolio")
            print(f"    💡 Recommend selling {item['shares_to_sell']} shares (${item['value_to_reduce']:,.2f})")
            print(f"    📉 Reduces to {item['target_pct']:.1f}%\n")
    else:
        print(f"\n✅ All positions within size limits ({max_position_pct}% max)")


def main():
    """Main protection menu"""
    print("\n" + "="*70)
    print("🛡️  ADVANCED PORTFOLIO PROTECTION SYSTEM")
    print("="*70)

    while True:
        print("\n📋 PROTECTION MENU:")
        print("  1. 📊 Analyze Portfolio Risk")
        print("  2. 🛡️  Check Existing Protection")
        print("  3. 🔄 Upgrade to Trailing Stops (2% trail)")
        print("  4. 🎯 Tighten Stops on Losers (1.5% stop)")
        print("  5. 🏦 Add Hedge Positions (Inverse ETFs)")
        print("  6. 📏 Position Sizing Check")
        print("  7. 🔥 FULL PROTECTION SUITE (All of above)")
        print("  8. ❌ Exit")

        choice = input("\n👉 Select option (1-8): ").strip()

        if choice == '1':
            analyze_portfolio_risk()

        elif choice == '2':
            check_existing_protection()

        elif choice == '3':
            confirm = input("\n⚠️  This will replace ALL stop losses with trailing stops. Continue? (yes/no): ")
            if confirm.lower() == 'yes':
                upgrade_to_trailing_stops(trail_percent=2.0)

        elif choice == '4':
            confirm = input("\n⚠️  This will tighten stops on losing positions. Continue? (yes/no): ")
            if confirm.lower() == 'yes':
                tighten_stops_on_losers(threshold=-2.0, new_stop_pct=1.5)

        elif choice == '5':
            add_hedge_positions()

        elif choice == '6':
            position_sizing_check()

        elif choice == '7':
            print("\n🔥 RUNNING FULL PROTECTION SUITE...\n")
            analyze_portfolio_risk()
            check_existing_protection()
            position_sizing_check()

            confirm = input("\n⚠️  Apply protective measures? (yes/no): ")
            if confirm.lower() == 'yes':
                upgrade_to_trailing_stops(trail_percent=2.0)
                tighten_stops_on_losers(threshold=-2.0, new_stop_pct=1.5)
                add_hedge_positions()
                print("\n✅ FULL PROTECTION SUITE COMPLETE!")

        elif choice == '8':
            print("\n👋 Exiting protection system...")
            break

        else:
            print("\n❌ Invalid option. Please select 1-8.")


if __name__ == "__main__":
    main()
