import json

import requests

# Use your actual API credentials
api_key = 'PKAEGUUPEG141U9THVUO'
api_secret = 'P2uyAUFTVIrON2lPui03gigoNbFiKICj7Ck0lvex'
base_url = 'https://paper-api.alpaca.markets'

print("=" * 80)
print("ALPACA ACCOUNT ACTIVITIES - Complete Reference Guide")
print("=" * 80)

# Complete activity type definitions
activity_types = {
    # Trading Activities
    "FILL": {
        "category": "Trading",
        "description": "Order fills (both partial and full fills)",
        "cash_impact": "Negative for buys, Positive for sells"
    },

    # Cash Transactions
    "TRANS": {
        "category": "Cash",
        "description": "Cash transactions (both CSD and CSW)",
        "cash_impact": "Positive for deposits, Negative for withdrawals"
    },
    "CSD": {
        "category": "Cash",
        "description": "Cash deposit(+)",
        "cash_impact": "Positive"
    },
    "CSW": {
        "category": "Cash",
        "description": "Cash withdrawal(-)",
        "cash_impact": "Negative"
    },

    # Dividend Activities
    "DIV": {
        "category": "Dividends",
        "description": "Dividends",
        "cash_impact": "Positive"
    },
    "DIVCGL": {
        "category": "Dividends",
        "description": "Dividend (capital gain long term)",
        "cash_impact": "Positive"
    },
    "DIVCGS": {
        "category": "Dividends",
        "description": "Dividend (capital gain short term)",
        "cash_impact": "Positive"
    },
    "DIVFEE": {
        "category": "Dividends",
        "description": "Dividend fee",
        "cash_impact": "Negative"
    },
    "DIVFT": {
        "category": "Dividends",
        "description": "Dividend adjusted (Foreign Tax Withheld)",
        "cash_impact": "Negative adjustment"
    },
    "DIVNRA": {
        "category": "Dividends",
        "description": "Dividend adjusted (NRA Withheld)",
        "cash_impact": "Negative adjustment"
    },
    "DIVROC": {
        "category": "Dividends",
        "description": "Dividend return of capital",
        "cash_impact": "Positive"
    },
    "DIVTW": {
        "category": "Dividends",
        "description": "Dividend adjusted (Tefra Withheld)",
        "cash_impact": "Negative adjustment"
    },
    "DIVTXEX": {
        "category": "Dividends",
        "description": "Dividend (tax exempt)",
        "cash_impact": "Positive"
    },

    # Interest
    "INT": {
        "category": "Interest",
        "description": "Interest (credit/margin)",
        "cash_impact": "Positive for credit, Negative for margin"
    },
    "INTNRA": {
        "category": "Interest",
        "description": "Interest adjusted (NRA Withheld)",
        "cash_impact": "Negative adjustment"
    },
    "INTTW": {
        "category": "Interest",
        "description": "Interest adjusted (Tefra Withheld)",
        "cash_impact": "Negative adjustment"
    },

    # Fees
    "FEE": {
        "category": "Fees",
        "description": "Fee denominated in USD",
        "cash_impact": "Negative"
    },
    "CFEE": {
        "category": "Fees",
        "description": "Crypto fee",
        "cash_impact": "Negative"
    },
    "PTC": {
        "category": "Fees",
        "description": "Pass Thru Charge",
        "cash_impact": "Negative"
    },
    "PTR": {
        "category": "Fees",
        "description": "Pass Thru Rebate",
        "cash_impact": "Positive"
    },

    # Transfers
    "ACATC": {
        "category": "Transfers",
        "description": "ACATS IN/OUT (Cash)",
        "cash_impact": "Positive for IN, Negative for OUT"
    },
    "ACATS": {
        "category": "Transfers",
        "description": "ACATS IN/OUT (Securities)",
        "cash_impact": "None (securities only)"
    },

    # Journal Entries
    "JNL": {
        "category": "Journal",
        "description": "Journal entry",
        "cash_impact": "Varies"
    },
    "JNLC": {
        "category": "Journal",
        "description": "Journal entry (cash)",
        "cash_impact": "Varies"
    },
    "JNLS": {
        "category": "Journal",
        "description": "Journal entry (stock)",
        "cash_impact": "None (securities only)"
    },

    # Corporate Actions
    "MA": {
        "category": "Corporate Actions",
        "description": "Merger/Acquisition",
        "cash_impact": "Varies"
    },
    "NC": {
        "category": "Corporate Actions",
        "description": "Name change",
        "cash_impact": "None"
    },
    "SC": {
        "category": "Corporate Actions",
        "description": "Symbol change",
        "cash_impact": "None"
    },
    "REORG": {
        "category": "Corporate Actions",
        "description": "Reorg CA",
        "cash_impact": "Varies"
    },
    "SSO": {
        "category": "Corporate Actions",
        "description": "Stock spinoff",
        "cash_impact": "None (new shares issued)"
    },
    "SSP": {
        "category": "Corporate Actions",
        "description": "Stock split",
        "cash_impact": "None (shares adjusted)"
    },

    # Options
    "OPASN": {
        "category": "Options",
        "description": "Option assignment",
        "cash_impact": "Varies"
    },
    "OPEXP": {
        "category": "Options",
        "description": "Option expiration",
        "cash_impact": "None or Positive (if ITM)"
    },
    "OPXRC": {
        "category": "Options",
        "description": "Option exercise",
        "cash_impact": "Varies"
    },

    # Miscellaneous
    "MISC": {
        "category": "Miscellaneous",
        "description": "Miscellaneous or rarely used activity types (All types except those in TRANS, DIV, or FILL)",
        "cash_impact": "Varies"
    }
}

# Group by category
categories = {}
for activity_type, details in activity_types.items():
    category = details["category"]
    if category not in categories:
        categories[category] = []
    categories[category].append((activity_type, details))

# Display by category
print("\nACTIVITY TYPES BY CATEGORY:")
print("=" * 80)

category_order = ["Trading", "Cash", "Dividends", "Interest", "Fees", "Transfers",
                  "Journal", "Corporate Actions", "Options", "Miscellaneous"]

for category in category_order:
    if category in categories:
        print(f"\n{category.upper()}:")
        print("-" * 80)
        for activity_type, details in sorted(categories[category]):
            print(f"  {activity_type:12} {details['description']}")
            print(f"               Cash Impact: {details['cash_impact']}")

print("\n" + "=" * 80)
print("ACTIVITY TYPE SUMMARY TABLE")
print("=" * 80)
print(f"{'Activity Type':<12} {'Description':<60}")
print("-" * 80)
for activity_type, details in sorted(activity_types.items()):
    print(f"{activity_type:<12} {details['description']:<60}")

print("\n" + "=" * 80)
print("RETRIEVING ACTIVITIES FROM YOUR ACCOUNT")
print("=" * 80)

headers = {
    'APCA-API-KEY-ID': api_key,
    'APCA-API-SECRET-KEY': api_secret
}

# Try to retrieve all activities (no filter)
try:
    response = requests.get(
        f'{base_url}/v2/account/activities',
        headers=headers,
        params={'page_size': 100}
    )

    if response.status_code == 200:
        activities = response.json()

        if activities:
            print(f"\n✅ Found {len(activities)} activities:\n")

            # Group by activity type
            by_type = {}
            for activity in activities:
                act_type = activity.get('activity_type', 'UNKNOWN')
                if act_type not in by_type:
                    by_type[act_type] = []
                by_type[act_type].append(activity)

            # Display summary
            print("Activity Type Breakdown:")
            print("-" * 80)
            for act_type, acts in sorted(by_type.items()):
                desc = activity_types.get(act_type, {}).get('description', 'Unknown')
                print(f"  {act_type:<12} {len(acts):>3} activities - {desc}")

            print("\n" + "=" * 80)
            print("DETAILED ACTIVITIES:")
            print("=" * 80)

            for act_type, acts in sorted(by_type.items()):
                print(f"\n{act_type} Activities:")
                print("-" * 80)
                for activity in acts[:5]:  # Show first 5 of each type
                    print(json.dumps(activity, indent=2))
                    print()
                if len(acts) > 5:
                    print(f"... and {len(acts) - 5} more {act_type} activities\n")
        else:
            print("\n📝 No activities found yet.")
            print("\nThis is expected for a new paper trading account.")
            print("\nAs you trade and manage your account, you'll see:")
            print("  • FILL activities from trades")
            print("  • DIV activities from dividend-paying stocks")
            print("  • INT activities from cash balances")
            print("  • FEE activities from trading fees")
            print("  • And other activity types based on your account activity")
    else:
        print(f"\n❌ Error: HTTP {response.status_code}")
        print(response.text)

except Exception as e:
    print(f"\n❌ Error: {e}")

print("\n" + "=" * 80)
print("FILTERING ACTIVITIES")
print("=" * 80)
print("""
You can filter activities by type using the 'activity_types' parameter:

Single type:
  GET /v2/account/activities?activity_types=FILL

Multiple types (comma-separated):
  GET /v2/account/activities?activity_types=FILL,DIV,INT

Group filters:
  • FILL - All trade fills
  • TRANS - Cash deposits and withdrawals (CSD, CSW)
  • DIV - All dividend types
  • MISC - Miscellaneous activities

Date range:
  GET /v2/account/activities?date=2025-01-01&until=2025-12-31

Pagination:
  GET /v2/account/activities?page_size=100&page_token=<id>
  (Use the 'id' field from last activity as page_token)
""")

print("=" * 80)
print(f"Total Activity Types Available: {len(activity_types)}")
print("=" * 80)
