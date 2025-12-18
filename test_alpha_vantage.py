"""Test Alpha Vantage API connectivity"""
import os

import requests
from dotenv import load_dotenv

# Load environment
load_dotenv()

api_key = os.getenv('ALPHA_VANTAGE_API_KEY')

print(f"API Key loaded: {api_key}")
print(f"API Key length: {len(api_key) if api_key else 0}")

if api_key and api_key.strip():
    # Test API call
    symbol = "AAPL"
    url = f"https://www.alphavantage.co/query?function=GLOBAL_QUOTE&symbol={symbol}&apikey={api_key}"

    print(f"\nTesting API call for {symbol}...")

    try:
        response = requests.get(url, timeout=10)
        data = response.json()

        print(f"Response status: {response.status_code}")
        print(f"Response data: {data}")

        if "Global Quote" in data:
            quote = data["Global Quote"]
            if quote:
                print("\n✓ Alpha Vantage API is working!")
                print(f"  Symbol: {quote.get('01. symbol', 'N/A')}")
                print(f"  Price: ${quote.get('05. price', 'N/A')}")
                print(f"  Change: {quote.get('10. change percent', 'N/A')}")
            else:
                print("\n⚠ API returned empty quote (might be rate limited)")
        elif "Error Message" in data:
            print(f"\n✗ API Error: {data['Error Message']}")
        elif "Note" in data:
            print(f"\n⚠ API Rate Limit: {data['Note']}")
        else:
            print("\n⚠ Unexpected response format")

    except Exception as e:
        print(f"\n✗ API call failed: {e}")
else:
    print("\n✗ API key is not configured or empty")
