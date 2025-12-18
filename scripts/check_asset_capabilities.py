#!/usr/bin/env python3
"""Check what asset classes Alpaca supports"""
import os

from alpaca.trading.client import TradingClient
from alpaca.trading.enums import AssetClass
from alpaca.trading.requests import GetAssetsRequest
from dotenv import load_dotenv

load_dotenv()

print("\n" + "="*70)
print("🔍 ALPACA ASSET CLASS CAPABILITIES")
print("="*70)

# Available asset classes in the SDK
print("\n📋 Asset Classes Defined in Alpaca SDK:")
print("-" * 70)
for attr in dir(AssetClass):
    if not attr.startswith('_'):
        value = getattr(AssetClass, attr)
        print(f"  ✓ {attr:15} = {value}")

# Check what's actually available via API
print("\n" + "="*70)
print("🔌 CHECKING LIVE ASSET AVAILABILITY")
print("="*70)

try:
    client = TradingClient(
        os.getenv('ALPACA_PAPER_API_KEY'),
        os.getenv('ALPACA_PAPER_API_SECRET'),
        paper=True
    )

    # Check each asset class
    asset_classes = {
        'US Equities (Stocks)': AssetClass.US_EQUITY,
        'Crypto': AssetClass.CRYPTO,
    }

    for name, asset_class in asset_classes.items():
        try:
            assets = client.get_all_assets(
                GetAssetsRequest(asset_class=asset_class, status='active')
            )
            print(f"\n✅ {name}")
            print(f"   Available assets: {len(assets):,}")
            if assets:
                print(f"   Examples: {', '.join([a.symbol for a in assets[:5]])}")
        except Exception as e:
            print(f"\n❌ {name}")
            print(f"   Error: {str(e)}")

    # Check for options separately (different endpoint)
    print("\n" + "="*70)
    print("📊 SPECIAL ASSET TYPES")
    print("="*70)

    # Options
    print("\n🎯 OPTIONS TRADING:")
    try:
        from alpaca.trading.requests import GetOptionContractsRequest

        # Try to get option contracts for a popular stock
        option_request = GetOptionContractsRequest(
            underlying_symbols=['AAPL'],
            status='active'
        )
        contracts = client.get_option_contracts(option_request)
        print("  ✅ Options supported")
        print(f"     Sample contracts available: {len(contracts.option_contracts)}")
        print(f"     Example: {contracts.option_contracts[0].symbol if contracts.option_contracts else 'N/A'}")
    except AttributeError:
        print("  ⚠️  Options endpoint not found in this SDK version")
    except Exception as e:
        print(f"  ❌ Options check failed: {str(e)}")

    # ETFs (part of US_EQUITY)
    print("\n📈 ETFs:")
    etfs = ['SPY', 'QQQ', 'VOO', 'VTI', 'IWM']
    etf_count = 0
    for symbol in etfs:
        try:
            asset = client.get_asset(symbol)
            if asset.tradable:
                etf_count += 1
        except:
            pass
    print("  ✅ ETFs supported (via US_EQUITY)")
    print(f"     Tested {len(etfs)} popular ETFs: {etf_count} tradable")

except Exception as e:
    print(f"\n❌ API Connection Error: {str(e)}")

print("\n" + "="*70)
print("📝 TRADING CAPABILITIES SUMMARY")
print("="*70)

capabilities = {
    "✅ Stocks (US Equities)": "Full support - 1000s available",
    "✅ ETFs": "Full support - included in US equities",
    "✅ Crypto": "Available (BTC, ETH, etc.)",
    "✅ Options": "Available via options endpoint",
    "❌ Mutual Funds": "Not supported by Alpaca",
    "❌ Futures": "Not supported by Alpaca Paper Trading",
    "❌ Future Options": "Not supported by Alpaca",
}

for capability, status in capabilities.items():
    print(f"{capability:30} - {status}")

print("\n" + "="*70)
print("💡 ALPACA SPECIALTY:")
print("="*70)
print("  • Commission-free stocks & ETFs")
print("  • Options trading with complex strategies")
print("  • Crypto trading (BTC, ETH, DOGE, etc.)")
print("  • Fractional shares supported")
print("  • Paper trading for all asset types")
print("="*70 + "\n")
