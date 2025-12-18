import json

import requests

# Use your actual API credentials
api_key = 'PKAEGUUPEG141U9THVUO'
api_secret = 'P2uyAUFTVIrON2lPui03gigoNbFiKICj7Ck0lvex'
base_url = 'https://paper-api.alpaca.markets'

print("=" * 80)
print("ALPACA FILL ACTIVITIES - Attribute Documentation")
print("=" * 80)

# Define attribute descriptions
fill_attributes = {
    "activity_type": {
        "type": "string",
        "description": "For trade activities, this will always be FILL"
    },
    "cum_qty": {
        "type": "string<number>",
        "description": "The cumulative quantity of shares involved in the execution"
    },
    "id": {
        "type": "string",
        "description": "An ID for the activity. Always in :: format. Can be sent as page_token in requests to facilitate paging"
    },
    "leaves_qty": {
        "type": "string<number>",
        "description": "For partially_filled orders, the quantity of shares that are left to be filled"
    },
    "price": {
        "type": "string<number>",
        "description": "The per-share price that the trade was executed at"
    },
    "qty": {
        "type": "string<number>",
        "description": "The number of shares involved in the trade execution"
    },
    "side": {
        "type": "string",
        "description": "buy or sell"
    },
    "symbol": {
        "type": "string",
        "description": "The symbol of the security being traded"
    },
    "transaction_time": {
        "type": "string<timestamp>",
        "description": "The time at which the execution occurred"
    },
    "order_id": {
        "type": "string<uuid>",
        "description": "The id for the order that filled"
    },
    "type": {
        "type": "string",
        "description": "fill or partial_fill"
    }
}

# Display attribute documentation
print("\nFILL Activity Attributes:\n")
for attr, details in fill_attributes.items():
    print(f"{attr}:")
    print(f"  Type: {details['type']}")
    print(f"  Description: {details['description']}")
    print()

print("=" * 80)
print("RETRIEVING ACTUAL FILL ACTIVITIES")
print("=" * 80)

# Use REST API to get activities
headers = {
    'APCA-API-KEY-ID': api_key,
    'APCA-API-SECRET-KEY': api_secret
}

try:
    response = requests.get(
        f'{base_url}/v2/account/activities',
        headers=headers,
        params={'activity_types': 'FILL', 'page_size': 100}
    )

    if response.status_code == 200:
        activities = response.json()

        if activities:
            print(f"\n✅ Found {len(activities)} FILL activities:\n")

            for i, activity in enumerate(activities, 1):
                print(f"Activity #{i}:")
                print("-" * 80)

                # Display each attribute with its value
                for attr in fill_attributes.keys():
                    value = activity.get(attr, "N/A")
                    print(f"  {attr}: {value}")

                print("\nFull JSON:")
                print(json.dumps(activity, indent=2))
                print("=" * 80)
                print()
        else:
            print("\n📝 No FILL activities found yet.")
            print("\nThis is normal for a new paper trading account with no executed trades.")
            print("\nExample FILL activity (complete fill):")
            print("-" * 80)

            example_complete_fill = {
                "activity_type": "FILL",
                "cum_qty": "100",
                "id": "20190524113406977::8efc7b9a-8b2b-4000-9955-d36e7db0df74",
                "leaves_qty": "0",
                "price": "172.45",
                "qty": "100",
                "side": "buy",
                "symbol": "AAPL",
                "transaction_time": "2025-12-13T15:34:06.977Z",
                "order_id": "904837e3-3b76-47ec-b432-046db621571b",
                "type": "fill"
            }

            print("Complete Fill Example (100 shares of AAPL):")
            for attr, details in fill_attributes.items():
                value = example_complete_fill.get(attr, "N/A")
                print(f"  {attr}: {value}")
                print(f"    → {details['description']}")

            print("\nJSON:")
            print(json.dumps(example_complete_fill, indent=2))

            print("\n" + "-" * 80)
            print("\nExample FILL activity (partial fill):")
            print("-" * 80)

            example_partial_fill = {
                "activity_type": "FILL",
                "cum_qty": "50",
                "id": "20190524113407123::7dfc8c1b-9c3c-5111-8a66-e47e9db1eg85",
                "leaves_qty": "50",
                "price": "172.45",
                "qty": "50",
                "side": "buy",
                "symbol": "AAPL",
                "transaction_time": "2025-12-13T15:34:07.123Z",
                "order_id": "a15948f4-4c87-58fd-c543-157ec732682c",
                "type": "partial_fill"
            }

            print("Partial Fill Example (50 of 100 shares filled):")
            for attr, details in fill_attributes.items():
                value = example_partial_fill.get(attr, "N/A")
                print(f"  {attr}: {value}")
                if attr in ["cum_qty", "leaves_qty", "type"]:
                    print(f"    → {details['description']} ⚠️ PARTIAL FILL")
                else:
                    print(f"    → {details['description']}")

            print("\nJSON:")
            print(json.dumps(example_partial_fill, indent=2))

    else:
        print(f"\n❌ Error: HTTP {response.status_code}")
        print(response.text)

except Exception as e:
    print(f"\n❌ Error retrieving activities: {e}")
    print(f"Error type: {type(e).__name__}")

print("\n" + "=" * 80)
print("KEY DIFFERENCES:")
print("=" * 80)
print("\nComplete Fill (type='fill'):")
print("  - leaves_qty = '0' (no shares remaining)")
print("  - cum_qty = qty (all shares filled)")
print("\nPartial Fill (type='partial_fill'):")
print("  - leaves_qty > '0' (shares still pending)")
print("  - cum_qty < total order quantity")
print("\n" + "=" * 80)
