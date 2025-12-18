import json

import requests

# Use your actual API credentials
api_key = 'PKAEGUUPEG141U9THVUO'
api_secret = 'P2uyAUFTVIrON2lPui03gigoNbFiKICj7Ck0lvex'
base_url = 'https://paper-api.alpaca.markets'

print("=" * 80)
print("ALPACA ACCOUNT ACTIVITIES")
print("=" * 80)

# Use REST API directly to get activities
headers = {
    'APCA-API-KEY-ID': api_key,
    'APCA-API-SECRET-KEY': api_secret
}

try:
    # Get account activities using REST API
    response = requests.get(
        f'{base_url}/v2/account/activities',
        headers=headers,
        params={'activity_types': 'FILL', 'page_size': 100}
    )

    if response.status_code == 200:
        activities = response.json()

        if activities:
            print(f"\nFound {len(activities)} activities:\n")

            for activity in activities:
                print(json.dumps(activity, indent=2))
                print("-" * 80)
        else:
            print("\n✅ No activities found - this is expected for a new paper trading account.")
            print("\nActivity types available:")
            print("  - FILL: Order fills (executions)")
            print("  - TRANS: Cash transactions")
            print("  - DIV: Dividends")
            print("  - ACATC: ACATS IN/OUT")
            print("  - CSD: Cash disbursement")
            print("  - CSW: Cash withdrawal")
            print("\nExample FILL activity structure:")
            example_fill = {
                "activity_type": "FILL",
                "cum_qty": "1",
                "id": "20190524113406977::8efc7b9a-8b2b-4000-9955-d36e7db0df74",
                "leaves_qty": "0",
                "price": "1.63",
                "qty": "1",
                "side": "buy",
                "symbol": "LPCN",
                "transaction_time": "2019-05-24T15:34:06.977Z",
                "order_id": "904837e3-3b76-47ec-b432-046db621571b",
                "type": "fill"
            }
            print(json.dumps(example_fill, indent=2))
    else:
        print(f"\nError: HTTP {response.status_code}")
        print(response.text)

except Exception as e:
    print(f"\nError retrieving activities: {e}")
    print(f"Error type: {type(e).__name__}")

print("\n" + "=" * 80)
print("To generate activities, you need to place orders using:")
print("  - trading_client.submit_order()")
print("  - See test_place_order.py for examples")
print("=" * 80)
