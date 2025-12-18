import json

import requests

# Use your actual API credentials
api_key = 'PKAEGUUPEG141U9THVUO'
api_secret = 'P2uyAUFTVIrON2lPui03gigoNbFiKICj7Ck0lvex'
base_url = 'https://paper-api.alpaca.markets'

print("=" * 80)
print("ALPACA ACCOUNT ACTIVITIES - Complete Attribute Documentation")
print("=" * 80)

# Define common activity attributes
common_attributes = {
    "activity_type": {
        "type": "string",
        "description": "See below for a list of possible values",
        "applies_to": "ALL"
    },
    "id": {
        "type": "string",
        "description": "An ID for the activity. Always in :: format. Can be sent as page_token in requests to facilitate paging",
        "applies_to": "ALL"
    },
    "date": {
        "type": "string<timestamp>",
        "description": "The date on which the activity occurred or on which the transaction associated with the activity settled",
        "applies_to": "ALL"
    },
    "net_amount": {
        "type": "string<number>",
        "description": "The net amount of money (positive or negative) associated with the activity",
        "applies_to": "ALL"
    },
    "symbol": {
        "type": "string",
        "description": "The symbol of the security involved with the activity. Not present for all activity types",
        "applies_to": "FILL, DIV, TRANS (partial)"
    },
    "cusip": {
        "type": "string",
        "description": "The CUSIP of the security involved with the activity. Not present for all activity types",
        "applies_to": "FILL, DIV"
    },
    "qty": {
        "type": "string<number>",
        "description": "For dividend activities, the number of shares that contributed to the payment. Not present for other activity types",
        "applies_to": "DIV"
    },
    "per_share_amount": {
        "type": "string<number>",
        "description": "For dividend activities, the average amount paid per share. Not present for other activity types",
        "applies_to": "DIV"
    }
}

# Define activity types
activity_types = {
    "FILL": "Order fills/executions (trade activities)",
    "TRANS": "Cash transactions",
    "DIV": "Dividend payments",
    "ACATC": "ACATS IN/OUT (account transfers)",
    "CSD": "Cash disbursement",
    "CSW": "Cash withdrawal",
    "INT": "Interest payments",
    "FEE": "Fees charged",
    "JNLC": "Journal entries (corrections)",
    "JNLS": "Journal entries (system)",
    "MA": "Merger/Acquisition activity",
    "NC": "Name change",
    "OPASN": "Option assignment",
    "OPEXP": "Option expiration",
    "PTC": "Pass through charge",
    "REORG": "Reorganization",
    "SPIN": "Spin-off",
    "SPLIT": "Stock split"
}

# Display activity types
print("\nACTIVITY TYPES:")
print("-" * 80)
for activity_type, description in activity_types.items():
    print(f"  {activity_type:12} - {description}")

# Display common attributes
print("\n" + "=" * 80)
print("COMMON ATTRIBUTES (present in multiple activity types):")
print("=" * 80)
for attr, details in common_attributes.items():
    print(f"\n{attr}:")
    print(f"  Type: {details['type']}")
    print(f"  Description: {details['description']}")
    print(f"  Applies to: {details['applies_to']}")

print("\n" + "=" * 80)
print("RETRIEVING ALL ACCOUNT ACTIVITIES")
print("=" * 80)

# Use REST API to get all activities
headers = {
    'APCA-API-KEY-ID': api_key,
    'APCA-API-SECRET-KEY': api_secret
}

# Try to get all activity types
all_activities = []
for activity_type in ["FILL", "TRANS", "DIV", "ACATC", "CSD", "CSW"]:
    try:
        response = requests.get(
            f'{base_url}/v2/account/activities',
            headers=headers,
            params={'activity_types': activity_type, 'page_size': 10}
        )

        if response.status_code == 200:
            activities = response.json()
            if activities:
                all_activities.extend([(activity_type, act) for act in activities])
    except Exception:
        pass

if all_activities:
    print(f"\n✅ Found {len(all_activities)} activities across all types:\n")

    for activity_type, activity in all_activities:
        print(f"Activity Type: {activity_type}")
        print("-" * 80)
        print(json.dumps(activity, indent=2))
        print("=" * 80)
        print()
else:
    print("\n📝 No activities found yet (expected for new paper account).\n")

    print("EXAMPLE ACTIVITIES BY TYPE:")
    print("=" * 80)

    # FILL Example
    print("\n1. FILL (Trade Execution):")
    print("-" * 80)
    fill_example = {
        "activity_type": "FILL",
        "id": "20190524113406977::8efc7b9a-8b2b-4000-9955-d36e7db0df74",
        "date": "2019-05-24T15:34:06.977Z",
        "net_amount": "-163.00",
        "symbol": "AAPL",
        "cusip": "037833100",
        "qty": "1",
        "price": "163.00",
        "side": "buy",
        "type": "fill"
    }
    print(json.dumps(fill_example, indent=2))
    print("Note: net_amount is negative for purchases (cash out)")

    # DIV Example
    print("\n2. DIV (Dividend Payment):")
    print("-" * 80)
    div_example = {
        "activity_type": "DIV",
        "id": "20190801011955195::5f596936-6f23-4cef-bdf1-3806aae57dbf",
        "date": "2019-08-01",
        "net_amount": "1.02",
        "symbol": "T",
        "cusip": "C00206R102",
        "qty": "2",
        "per_share_amount": "0.51"
    }
    print(json.dumps(div_example, indent=2))
    print("Note: net_amount is positive (cash in)")

    # TRANS Example
    print("\n3. TRANS (Cash Transaction):")
    print("-" * 80)
    trans_example = {
        "activity_type": "TRANS",
        "id": "20190601000000000::1a2b3c4d-5e6f-7g8h-9i0j-1k2l3m4n5o6p",
        "date": "2019-06-01T00:00:00Z",
        "net_amount": "1000.00",
        "description": "Deposit"
    }
    print(json.dumps(trans_example, indent=2))
    print("Note: No symbol/cusip for cash transactions")

    # INT Example
    print("\n4. INT (Interest Payment):")
    print("-" * 80)
    int_example = {
        "activity_type": "INT",
        "id": "20190801011955196::7h8i9j0k-1l2m-3n4o-5p6q-7r8s9t0u1v2w",
        "date": "2019-08-01",
        "net_amount": "0.15",
        "description": "Interest on cash balance"
    }
    print(json.dumps(int_example, indent=2))
    print("Note: Interest earned on cash balance")

    # FEE Example
    print("\n5. FEE (Fee Charge):")
    print("-" * 80)
    fee_example = {
        "activity_type": "FEE",
        "id": "20190901011955197::8i9j0k1l-2m3n-4o5p-6q7r-8s9t0u1v2w3x",
        "date": "2019-09-01",
        "net_amount": "-0.50",
        "description": "Regulatory fee"
    }
    print(json.dumps(fee_example, indent=2))
    print("Note: net_amount is negative (fee charged)")

    # SPLIT Example
    print("\n6. SPLIT (Stock Split):")
    print("-" * 80)
    split_example = {
        "activity_type": "SPLIT",
        "id": "20190701011955198::9j0k1l2m-3n4o-5p6q-7r8s-9t0u1v2w3x4y",
        "date": "2019-07-01",
        "net_amount": "0.00",
        "symbol": "AAPL",
        "cusip": "037833100",
        "qty": "100",
        "description": "4-for-1 stock split"
    }
    print(json.dumps(split_example, indent=2))
    print("Note: net_amount is 0 (no cash impact, shares adjusted)")

print("\n" + "=" * 80)
print("ATTRIBUTE PRESENCE BY ACTIVITY TYPE:")
print("=" * 80)
print("""
Common to ALL types:
  - activity_type
  - id
  - date
  - net_amount

FILL specific (adds):
  - symbol, cusip, qty, price, side, type, order_id, transaction_time

DIV specific (adds):
  - symbol, cusip, qty, per_share_amount

TRANS specific:
  - description (no symbol/cusip)

Other types may have:
  - description field for details
  - symbol/cusip if security-related
""")

print("=" * 80)
print("NET AMOUNT INTERPRETATION:")
print("=" * 80)
print("""
Positive (+) net_amount: Money added to account
  - DIV: Dividend received
  - INT: Interest earned
  - TRANS: Deposit
  - FILL (sell): Sale proceeds

Negative (-) net_amount: Money removed from account
  - FILL (buy): Purchase cost
  - FEE: Fee charged
  - CSW: Cash withdrawal
  - TRANS: Withdrawal
""")
print("=" * 80)
