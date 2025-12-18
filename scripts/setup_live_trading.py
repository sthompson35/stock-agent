#!/usr/bin/env python3
"""
LIVE TRADING SETUP - REAL MONEY
⚠️ WARNING: This configures the system to trade with REAL MONEY
"""

import os
import sys

from alpaca.trading.client import TradingClient
from dotenv import load_dotenv, set_key

load_dotenv()

def print_warning():
    """Display critical warnings"""
    print("\n" + "="*80)
    print("⚠️  CRITICAL WARNING: LIVE TRADING WITH REAL MONEY ⚠️")
    print("="*80)
    print("\n🚨 YOU ARE ABOUT TO CONFIGURE LIVE TRADING 🚨\n")
    print("This means:")
    print("  • ALL trades will use REAL MONEY from your bank account")
    print("  • ALL losses are ACTUAL FINANCIAL LOSSES")
    print("  • NO 'reset' button - transactions are PERMANENT")
    print("  • Subject to SEC regulations (day trading rules, etc.)")
    print("  • Your orders will affect REAL market prices")
    print("\n" + "="*80 + "\n")


def check_live_credentials():
    """Check if live API keys are configured"""
    print("📋 STEP 1: CHECKING LIVE API CREDENTIALS\n")

    live_key = os.getenv('ALPACA_LIVE_API_KEY')
    live_secret = os.getenv('ALPACA_LIVE_API_SECRET')

    if not live_key or not live_secret:
        print("❌ Live API credentials NOT found in .env file\n")
        print("You need to add your Alpaca LIVE trading API keys:")
        print("  1. Log in to https://app.alpaca.markets")
        print("  2. Go to 'Live Trading' section (NOT Paper Trading)")
        print("  3. Generate API keys for LIVE trading")
        print("  4. Add to .env file:")
        print("\n     ALPACA_LIVE_API_KEY=your_live_key_here")
        print("     ALPACA_LIVE_API_SECRET=your_live_secret_here")
        print("     ALPACA_LIVE_BASE_URL=https://api.alpaca.markets\n")

        choice = input("Do you want to enter your LIVE API keys now? (yes/no): ").strip().lower()
        if choice == 'yes':
            print("\n🔑 Enter your Alpaca LIVE API credentials:")
            live_key = input("LIVE API Key: ").strip()
            live_secret = input("LIVE API Secret: ").strip()

            # Save to .env
            env_file = '.env'
            set_key(env_file, 'ALPACA_LIVE_API_KEY', live_key)
            set_key(env_file, 'ALPACA_LIVE_API_SECRET', live_secret)
            set_key(env_file, 'ALPACA_LIVE_BASE_URL', 'https://api.alpaca.markets')
            print("✅ Live API credentials saved to .env\n")
        else:
            print("\n❌ Cannot proceed without LIVE API credentials")
            return False
    else:
        print("✅ Found LIVE API credentials")
        print(f"   Key: {live_key[:8]}...{live_key[-4:]}\n")

    return True


def test_live_connection():
    """Test connection to LIVE Alpaca account"""
    print("📋 STEP 2: TESTING LIVE ACCOUNT CONNECTION\n")

    try:
        api_key = os.getenv('ALPACA_LIVE_API_KEY')
        api_secret = os.getenv('ALPACA_LIVE_API_SECRET')

        # Connect to LIVE account (paper=False)
        client = TradingClient(api_key, api_secret, paper=False)
        account = client.get_account()

        print("✅ Successfully connected to LIVE Alpaca account\n")
        print(f"   Account Number: {account.account_number}")
        print(f"   Account Status: {account.status}")
        print(f"   💰 Portfolio Value: ${float(account.portfolio_value):,.2f}")
        print(f"   💵 Cash: ${float(account.cash):,.2f}")
        print(f"   💳 Buying Power: ${float(account.buying_power):,.2f}")
        print(f"   Pattern Day Trader: {account.pattern_day_trader}")
        print(f"   Day Trade Count: {account.daytrade_count}")

        # Check if account is funded
        portfolio_value = float(account.portfolio_value)
        if portfolio_value < 100:
            print("\n⚠️  WARNING: Your account has very little money!")
            print(f"   Current balance: ${portfolio_value:.2f}")
            print("   You need to fund your account before trading.")
            return False

        print(f"\n✅ Account is funded with ${portfolio_value:,.2f}\n")
        return True

    except Exception as e:
        print(f"❌ Failed to connect to LIVE account: {str(e)}\n")
        print("Please verify:")
        print("  1. Your LIVE API keys are correct")
        print("  2. You have a LIVE trading account (not just paper)")
        print("  3. Your account is approved for trading\n")
        return False


def configure_risk_settings():
    """Configure risk settings for live trading"""
    print("📋 STEP 3: CONFIGURE RISK SETTINGS FOR LIVE TRADING\n")

    print("⚠️  IMPORTANT: Live trading typically uses MUCH smaller positions\n")

    # Get current paper trading exposure
    try:
        paper_key = os.getenv('ALPACA_PAPER_API_KEY')
        paper_secret = os.getenv('ALPACA_PAPER_API_SECRET')
        paper_client = TradingClient(paper_key, paper_secret, paper=True)
        paper_account = paper_client.get_account()
        paper_value = float(paper_account.portfolio_value)

        print(f"📊 Your paper trading portfolio: ${paper_value:,.2f}")
    except:
        paper_value = 100000

    # Get live account value
    try:
        live_key = os.getenv('ALPACA_LIVE_API_KEY')
        live_secret = os.getenv('ALPACA_LIVE_API_SECRET')
        live_client = TradingClient(live_key, live_secret, paper=False)
        live_account = live_client.get_account()
        live_value = float(live_account.portfolio_value)

        print(f"💰 Your LIVE account value: ${live_value:,.2f}\n")
    except:
        print("❌ Could not determine live account value\n")
        return False

    # Recommend conservative settings
    print("💡 RECOMMENDED LIVE TRADING SETTINGS:")
    print(f"   • Start with 10% of your account (${live_value * 0.1:,.2f})")
    print("   • Max position size: 5% per stock")
    print("   • Stop loss: 2% per position")
    print("   • Max portfolio risk: 2% per day")
    print("   • Start with 3-5 positions, not 42\n")

    choice = input("Accept recommended conservative settings? (yes/no): ").strip().lower()

    if choice == 'yes':
        # Set conservative settings
        env_file = '.env'
        set_key(env_file, 'MAX_POSITION_SIZE_PCT', '0.05')  # 5% max per position
        set_key(env_file, 'MAX_PORTFOLIO_RISK_PCT', '0.02')  # 2% max risk
        set_key(env_file, 'DEFAULT_STOP_LOSS_PCT', '0.02')  # 2% stop loss
        set_key(env_file, 'MAX_OPEN_POSITIONS', '5')  # Only 5 positions
        print("✅ Conservative risk settings configured\n")
        return True
    else:
        print("\n⚠️  You chose custom settings. Please manually configure in .env file.\n")
        return True


def switch_to_live_mode():
    """Switch the system to live trading mode"""
    print("📋 STEP 4: SWITCHING TO LIVE TRADING MODE\n")

    print("⚠️  FINAL WARNING ⚠️")
    print("This will configure ALL trading scripts to use LIVE MONEY\n")
    print("Are you ABSOLUTELY SURE you want to proceed?\n")

    confirm1 = input("Type 'REAL MONEY' to confirm: ").strip()
    if confirm1 != 'REAL MONEY':
        print("\n❌ Confirmation failed. Aborting.\n")
        return False

    confirm2 = input("Type 'I UNDERSTAND THE RISKS' to confirm: ").strip()
    if confirm2 != 'I UNDERSTAND THE RISKS':
        print("\n❌ Confirmation failed. Aborting.\n")
        return False

    # Update .env to use live trading
    env_file = '.env'
    set_key(env_file, 'AGENT_MODE', 'live')
    set_key(env_file, 'USE_LIVE_TRADING', 'true')

    print("\n✅ SYSTEM CONFIGURED FOR LIVE TRADING\n")
    print("="*80)
    print("🚨 YOUR SYSTEM IS NOW IN LIVE TRADING MODE 🚨")
    print("="*80)
    print("\nAll subsequent trades will use REAL MONEY from your account.\n")

    return True


def create_live_status_script():
    """Create a script to check live trading status"""
    script_content = '''#!/usr/bin/env python3
"""Check LIVE trading account status"""
import os
from dotenv import load_dotenv
from alpaca.trading.client import TradingClient

load_dotenv()

api_key = os.getenv('ALPACA_LIVE_API_KEY')
api_secret = os.getenv('ALPACA_LIVE_API_SECRET')

client = TradingClient(api_key, api_secret, paper=False)
account = client.get_account()
positions = client.get_all_positions()

print("\\n" + "="*70)
print("💰 LIVE TRADING ACCOUNT STATUS")
print("="*70)
print(f"\\nAccount: {account.account_number}")
print(f"Status: {account.status}")
print(f"Portfolio Value: ${float(account.portfolio_value):,.2f}")
print(f"Cash: ${float(account.cash):,.2f}")
print(f"Buying Power: ${float(account.buying_power):,.2f}")
print(f"\\nPositions: {len(positions)}")
print(f"Pattern Day Trader: {account.pattern_day_trader}")
print(f"Day Trades: {account.daytrade_count}/3")
print("\\n" + "="*70 + "\\n")
'''

    with open('live_account_status.py', 'w') as f:
        f.write(script_content)

    print("✅ Created live_account_status.py")
    print("   Run: python live_account_status.py to check LIVE account\n")


def main():
    """Main setup flow"""
    print_warning()

    response = input("Do you understand this is REAL MONEY trading? (YES/NO): ").strip().upper()
    if response != 'YES':
        print("\n❌ Setup cancelled. Staying in paper trading mode.\n")
        sys.exit(0)

    # Check credentials
    if not check_live_credentials():
        print("\n❌ Setup failed. Please configure LIVE API credentials.\n")
        sys.exit(1)

    # Test connection
    if not test_live_connection():
        print("\n❌ Setup failed. Could not connect to LIVE account.\n")
        sys.exit(1)

    # Configure risk settings
    if not configure_risk_settings():
        print("\n❌ Setup failed. Please configure risk settings.\n")
        sys.exit(1)

    # Final confirmation and switch
    if not switch_to_live_mode():
        print("\n❌ Setup cancelled at final confirmation.\n")
        sys.exit(0)

    # Create helper scripts
    create_live_status_script()

    print("="*80)
    print("✅ LIVE TRADING SETUP COMPLETE")
    print("="*80)
    print("\n📋 NEXT STEPS:")
    print("  1. Run: python live_account_status.py - Check your LIVE account")
    print("  2. Run: python check_status.py - Will now show LIVE positions")
    print("  3. Run: python portfolio_protection.py - Set stop losses on LIVE trades")
    print("\n⚠️  START SMALL:")
    print("  • Test with 1-2 positions first")
    print("  • Use small position sizes ($100-$500 per trade)")
    print("  • Monitor closely for the first week")
    print("\n🛑 TO RETURN TO PAPER TRADING:")
    print("  Edit .env file: Change AGENT_MODE=live to AGENT_MODE=paper")
    print("\n" + "="*80 + "\n")


if __name__ == "__main__":
    main()
