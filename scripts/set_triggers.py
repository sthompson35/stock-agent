#!/usr/bin/env python3
"""
TRIGGER MANAGEMENT - Set and manage Take Profit & Stop Loss orders for all positions
Protect your portfolio with automated exit strategies
"""

import os
from datetime import datetime

from alpaca.trading.client import TradingClient
from alpaca.trading.enums import OrderSide, TimeInForce
from dotenv import load_dotenv

load_dotenv()

# Initialize client
trading_client = TradingClient(
    api_key=os.getenv('ALPACA_PAPER_API_KEY'),
    secret_key=os.getenv('ALPACA_PAPER_API_SECRET'),
    paper=True
)

# Default trigger settings
DEFAULT_STOP_LOSS_PCT = 3.0  # 3% stop loss
DEFAULT_TAKE_PROFIT_PCT = 6.0  # 6% take profit

def get_all_positions():
    """Get all current positions"""
    try:
        return trading_client.get_all_positions()
    except Exception as e:
        print(f"❌ Error fetching positions: {e}")
        return []

def get_open_orders():
    """Get all open orders"""
    try:
        return trading_client.get_orders(status='open')
    except Exception as e:
        print(f"❌ Error fetching orders: {e}")
        return []

def calculate_trigger_prices(entry_price, current_price, stop_loss_pct, take_profit_pct):
    """Calculate stop loss and take profit prices"""
    # Use entry price for calculations
    stop_loss_price = entry_price * (1 - stop_loss_pct / 100)
    take_profit_price = entry_price * (1 + take_profit_pct / 100)

    return {
        'stop_loss': round(stop_loss_price, 2),
        'take_profit': round(take_profit_price, 2),
        'stop_loss_distance': abs(current_price - stop_loss_price),
        'take_profit_distance': abs(take_profit_price - current_price)
    }

def check_existing_protection(symbol, open_orders):
    """Check if position already has stop loss or take profit orders"""
    protection = {
        'has_stop_loss': False,
        'has_take_profit': False,
        'stop_loss_order': None,
        'take_profit_order': None
    }

    for order in open_orders:
        if order.symbol == symbol:
            # Check order type and side
            if hasattr(order, 'stop_price') and order.stop_price:
                protection['has_stop_loss'] = True
                protection['stop_loss_order'] = order
            if hasattr(order, 'limit_price') and order.limit_price:
                protection['has_take_profit'] = True
                protection['take_profit_order'] = order

    return protection

def set_bracket_order_protection(symbol, qty, side, stop_loss_price, take_profit_price):
    """Set stop loss and take profit using bracket orders"""
    try:
        # Note: For existing positions, we need to create separate stop and limit orders
        # Bracket orders are for new positions only

        # Create stop loss order
        from alpaca.trading.requests import StopOrderRequest

        stop_order = StopOrderRequest(
            symbol=symbol,
            qty=qty,
            side=OrderSide.SELL if side == 'long' else OrderSide.BUY,
            stop_price=stop_loss_price,
            time_in_force=TimeInForce.GTC
        )

        stop_result = trading_client.submit_order(stop_order)

        # Create take profit order
        from alpaca.trading.requests import LimitOrderRequest

        limit_order = LimitOrderRequest(
            symbol=symbol,
            qty=qty,
            side=OrderSide.SELL if side == 'long' else OrderSide.BUY,
            limit_price=take_profit_price,
            time_in_force=TimeInForce.GTC
        )

        limit_result = trading_client.submit_order(limit_order)

        return {
            'success': True,
            'stop_loss_order_id': stop_result.id,
            'take_profit_order_id': limit_result.id
        }

    except Exception as e:
        return {
            'success': False,
            'error': str(e)
        }

def cancel_order(order_id):
    """Cancel an existing order"""
    try:
        trading_client.cancel_order_by_id(order_id)
        return True
    except Exception as e:
        print(f"⚠️  Error canceling order {order_id}: {e}")
        return False

def display_position_status(positions, open_orders, stop_loss_pct, take_profit_pct):
    """Display current protection status for all positions"""
    print("\n" + "="*120)
    print("🛡️  POSITION PROTECTION STATUS")
    print("="*120)

    print(f"\n{'Symbol':<8} {'Qty':<8} {'Entry':<10} {'Current':<10} {'P/L%':<8} "
          f"{'SL Price':<10} {'TP Price':<10} {'SL Set':<10} {'TP Set':<10} {'Status':<15}")
    print("-"*120)

    protected_count = 0
    unprotected_count = 0

    for pos in positions:
        symbol = pos.symbol
        qty = float(pos.qty)
        entry_price = float(pos.avg_entry_price)
        current_price = float(pos.current_price)
        unrealized_pl_pct = float(pos.unrealized_plpc) * 100

        # Calculate trigger prices
        triggers = calculate_trigger_prices(entry_price, current_price, stop_loss_pct, take_profit_pct)

        # Check existing protection
        protection = check_existing_protection(symbol, open_orders)

        sl_status = "✅ YES" if protection['has_stop_loss'] else "❌ NO"
        tp_status = "✅ YES" if protection['has_take_profit'] else "❌ NO"

        if protection['has_stop_loss'] and protection['has_take_profit']:
            status = "✅ PROTECTED"
            protected_count += 1
        elif protection['has_stop_loss'] or protection['has_take_profit']:
            status = "⚠️  PARTIAL"
            unprotected_count += 1
        else:
            status = "🔴 UNPROTECTED"
            unprotected_count += 1

        # Color code P/L
        pl_str = f"{unrealized_pl_pct:+.2f}%"

        print(f"{symbol:<8} {qty:<8.0f} ${entry_price:<9.2f} ${current_price:<9.2f} {pl_str:<8} "
              f"${triggers['stop_loss']:<9.2f} ${triggers['take_profit']:<9.2f} "
              f"{sl_status:<10} {tp_status:<10} {status:<15}")

    print("-"*120)
    print(f"SUMMARY: {protected_count} Protected | {unprotected_count} Need Protection")

    return protected_count, unprotected_count

def set_all_triggers(positions, open_orders, stop_loss_pct, take_profit_pct, force_update=False):
    """Set stop loss and take profit for all unprotected positions"""
    print("\n" + "="*120)
    print("🔧 SETTING TRIGGERS FOR ALL POSITIONS")
    print("="*120)

    success_count = 0
    skip_count = 0
    error_count = 0

    for pos in positions:
        symbol = pos.symbol
        qty = float(pos.qty)
        entry_price = float(pos.avg_entry_price)
        current_price = float(pos.current_price)

        # Check existing protection
        protection = check_existing_protection(symbol, open_orders)

        # Skip if already protected (unless force update)
        if not force_update and protection['has_stop_loss'] and protection['has_take_profit']:
            print(f"⏭️  {symbol}: Already protected, skipping")
            skip_count += 1
            continue

        # Cancel existing orders if updating
        if force_update:
            if protection['has_stop_loss'] and protection['stop_loss_order']:
                cancel_order(protection['stop_loss_order'].id)
            if protection['has_take_profit'] and protection['take_profit_order']:
                cancel_order(protection['take_profit_order'].id)

        # Calculate trigger prices
        triggers = calculate_trigger_prices(entry_price, current_price, stop_loss_pct, take_profit_pct)

        print(f"\n📊 {symbol}:")
        print(f"   Entry: ${entry_price:.2f} | Current: ${current_price:.2f}")
        print(f"   Setting SL: ${triggers['stop_loss']:.2f} (-{stop_loss_pct}%)")
        print(f"   Setting TP: ${triggers['take_profit']:.2f} (+{take_profit_pct}%)")

        # Set protection
        result = set_bracket_order_protection(
            symbol=symbol,
            qty=qty,
            side='long',
            stop_loss_price=triggers['stop_loss'],
            take_profit_price=triggers['take_profit']
        )

        if result['success']:
            print("   ✅ Triggers set successfully")
            print(f"      SL Order ID: {result['stop_loss_order_id']}")
            print(f"      TP Order ID: {result['take_profit_order_id']}")
            success_count += 1
        else:
            print(f"   ❌ Error: {result['error']}")
            error_count += 1

    print("\n" + "="*120)
    print(f"📊 RESULTS: ✅ {success_count} Set | ⏭️  {skip_count} Skipped | ❌ {error_count} Errors")
    print("="*120)

    return success_count, skip_count, error_count

def main():
    print("\n" + "="*120)
    print("🛡️  TAKE PROFIT & STOP LOSS TRIGGER MANAGER")
    print("="*120)
    print(f"Generated: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n")

    # Get account info
    account = trading_client.get_account()
    print(f"Account: {account.account_number}")
    print(f"Portfolio Value: ${float(account.portfolio_value):,.2f}")

    # Get positions and orders
    print("\n⏳ Fetching positions and orders...")
    positions = get_all_positions()
    open_orders = get_open_orders()

    print(f"✅ Found {len(positions)} positions")
    print(f"✅ Found {len(open_orders)} open orders")

    if not positions:
        print("\n⚠️  No positions to protect")
        return

    # Display current status
    protected, unprotected = display_position_status(
        positions,
        open_orders,
        DEFAULT_STOP_LOSS_PCT,
        DEFAULT_TAKE_PROFIT_PCT
    )

    # Options menu
    print("\n" + "="*120)
    print("⚙️  TRIGGER MANAGEMENT OPTIONS")
    print("="*120)
    print("\n1. Set triggers for all unprotected positions")
    print("2. Update ALL triggers (force reset)")
    print("3. Custom stop loss % (change from 3%)")
    print("4. Custom take profit % (change from 6%)")
    print("5. View detailed order status")
    print("6. Exit")

    choice = input("\nSelect option (1-6): ").strip()

    stop_loss_pct = DEFAULT_STOP_LOSS_PCT
    take_profit_pct = DEFAULT_TAKE_PROFIT_PCT

    if choice == '1':
        confirm = input(f"\n🚀 Set SL:{stop_loss_pct}% / TP:{take_profit_pct}% for {unprotected} positions? (yes/no): ").strip().lower()
        if confirm == 'yes':
            set_all_triggers(positions, open_orders, stop_loss_pct, take_profit_pct, force_update=False)
        else:
            print("❌ Canceled")

    elif choice == '2':
        confirm = input(f"\n⚠️  FORCE UPDATE all {len(positions)} positions with SL:{stop_loss_pct}% / TP:{take_profit_pct}%? (yes/no): ").strip().lower()
        if confirm == 'yes':
            set_all_triggers(positions, open_orders, stop_loss_pct, take_profit_pct, force_update=True)
        else:
            print("❌ Canceled")

    elif choice == '3':
        try:
            custom_sl = float(input("Enter custom stop loss % (e.g., 5 for 5%): "))
            stop_loss_pct = custom_sl
            confirm = input(f"\n🚀 Set SL:{stop_loss_pct}% / TP:{take_profit_pct}% for unprotected positions? (yes/no): ").strip().lower()
            if confirm == 'yes':
                set_all_triggers(positions, open_orders, stop_loss_pct, take_profit_pct, force_update=False)
        except ValueError:
            print("❌ Invalid input")

    elif choice == '4':
        try:
            custom_tp = float(input("Enter custom take profit % (e.g., 10 for 10%): "))
            take_profit_pct = custom_tp
            confirm = input(f"\n🚀 Set SL:{stop_loss_pct}% / TP:{take_profit_pct}% for unprotected positions? (yes/no): ").strip().lower()
            if confirm == 'yes':
                set_all_triggers(positions, open_orders, stop_loss_pct, take_profit_pct, force_update=False)
        except ValueError:
            print("❌ Invalid input")

    elif choice == '5':
        print("\n" + "="*120)
        print("📋 DETAILED ORDER STATUS")
        print("="*120)
        for order in open_orders:
            print(f"\n{order.symbol} - {order.side.value.upper()}")
            print(f"  Type: {order.type}")
            print(f"  Qty: {order.qty}")
            if hasattr(order, 'stop_price') and order.stop_price:
                print(f"  Stop Price: ${float(order.stop_price):.2f}")
            if hasattr(order, 'limit_price') and order.limit_price:
                print(f"  Limit Price: ${float(order.limit_price):.2f}")
            print(f"  Status: {order.status}")
            print(f"  Order ID: {order.id}")

    print("\n" + "="*120)
    print("✅ TRIGGER MANAGEMENT COMPLETE")
    print("="*120 + "\n")

if __name__ == "__main__":
    main()
