import json

import requests

# Use your actual API credentials
api_key = 'PKAEGUUPEG141U9THVUO'
api_secret = 'P2uyAUFTVIrON2lPui03gigoNbFiKICj7Ck0lvex'
base_url = 'https://paper-api.alpaca.markets'

print("=" * 80)
print("ALPACA DIVIDEND ACTIVITIES - Attribute Documentation")
print("=" * 80)

# Define DIV activity attributes
div_attributes = {
    "activity_type": {
        "type": "string",
        "description": "For dividend activities, this will always be DIV"
    },
    "id": {
        "type": "string",
        "description": "An ID for the activity. Always in :: format"
    },
    "date": {
        "type": "string<date>",
        "description": "The date on which the dividend was paid (YYYY-MM-DD)"
    },
    "net_amount": {
        "type": "string<number>",
        "description": "The total cash amount of the dividend received"
    },
    "symbol": {
        "type": "string",
        "description": "The symbol of the security that paid the dividend"
    },
    "cusip": {
        "type": "string",
        "description": "The CUSIP identifier for the security"
    },
    "qty": {
        "type": "string<number>",
        "description": "The number of shares held that generated the dividend"
    },
    "per_share_amount": {
        "type": "string<number>",
        "description": "The dividend amount paid per share"
    }
}

# Display attribute documentation
print("\nDIV Activity Attributes:\n")
for attr, details in div_attributes.items():
    print(f"{attr}:")
    print(f"  Type: {details['type']}")
    print(f"  Description: {details['description']}")
    print()

print("=" * 80)
print("RETRIEVING ACTUAL DIVIDEND ACTIVITIES")
print("=" * 80)

# Use REST API to get dividend activities
headers = {
    'APCA-API-KEY-ID': api_key,
    'APCA-API-SECRET-KEY': api_secret
}

try:
    response = requests.get(
        f'{base_url}/v2/account/activities',
        headers=headers,
        params={'activity_types': 'DIV', 'page_size': 100}
    )

    if response.status_code == 200:
        activities = response.json()

        if activities:
            print(f"\n✅ Found {len(activities)} DIV activities:\n")

            for i, activity in enumerate(activities, 1):
                print(f"Dividend #{i}:")
                print("-" * 80)

                # Display each attribute with its value
                for attr in div_attributes.keys():
                    value = activity.get(attr, "N/A")
                    print(f"  {attr}: {value}")

                # Calculate verification
                if 'qty' in activity and 'per_share_amount' in activity:
                    expected = float(activity['qty']) * float(activity['per_share_amount'])
                    actual = float(activity.get('net_amount', 0))
                    print(f"\n  Verification: {activity['qty']} shares × ${activity['per_share_amount']}/share = ${expected:.2f}")
                    if abs(expected - actual) < 0.01:
                        print(f"  ✅ Matches net_amount: ${actual}")
                    else:
                        print(f"  ⚠️ Net amount: ${actual} (difference may be due to taxes/fees)")

                print("\nFull JSON:")
                print(json.dumps(activity, indent=2))
                print("=" * 80)
                print()
        else:
            print("\n📝 No DIV activities found yet.")
            print("\nThis is normal for a paper trading account without dividend-paying positions.")
            print("\nDividends are paid when you hold shares of dividend-paying stocks.")
            print("\nExample DIV activity:")
            print("-" * 80)

            example_div = {
                "activity_type": "DIV",
                "id": "20190801011955195::5f596936-6f23-4cef-bdf1-3806aae57dbf",
                "date": "2019-08-01",
                "net_amount": "1.02",
                "symbol": "T",
                "cusip": "C00206R102",
                "qty": "2",
                "per_share_amount": "0.51"
            }

            print("\nAT&T (T) Dividend Example:")
            for attr, details in div_attributes.items():
                value = example_div.get(attr, "N/A")
                print(f"  {attr}: {value}")
                print(f"    → {details['description']}")

            print("\n  Calculation:")
            print("    2 shares × $0.51/share = $1.02 net dividend")

            print("\nJSON:")
            print(json.dumps(example_div, indent=2))

            print("\n" + "-" * 80)
            print("\nAnother Example - Higher Dividend:")
            print("-" * 80)

            example_div2 = {
                "activity_type": "DIV",
                "id": "20251213011955196::6g607a47-7g34-5dfg-ceg2-4917bbf68ecg",
                "date": "2025-12-13",
                "net_amount": "25.00",
                "symbol": "AAPL",
                "cusip": "037833100",
                "qty": "100",
                "per_share_amount": "0.25"
            }

            print("\nApple (AAPL) Dividend Example:")
            for attr, details in div_attributes.items():
                value = example_div2.get(attr, "N/A")
                print(f"  {attr}: {value}")
                print(f"    → {details['description']}")

            print("\n  Calculation:")
            print("    100 shares × $0.25/share = $25.00 quarterly dividend")

            print("\nJSON:")
            print(json.dumps(example_div2, indent=2))

    else:
        print(f"\n❌ Error: HTTP {response.status_code}")
        print(response.text)

except Exception as e:
    print(f"\n❌ Error retrieving activities: {e}")
    print(f"Error type: {type(e).__name__}")

print("\n" + "=" * 80)
print("DIVIDEND NOTES:")
print("=" * 80)
print("\n✓ Dividends are typically paid quarterly by dividend-paying stocks")
print("✓ net_amount = qty × per_share_amount (may differ slightly due to taxes)")
print("✓ The date field shows when the dividend was paid, not the ex-dividend date")
print("✓ You must hold shares on the ex-dividend date to receive the dividend")
print("✓ Dividends are automatically credited to your cash balance")
print("\nCommon dividend-paying stocks: T, AAPL, MSFT, KO, JNJ, PFE")
print("=" * 80)
