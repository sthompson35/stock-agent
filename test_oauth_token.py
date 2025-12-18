import json

import requests

# Your Alpaca API credentials
client_id = 'PKAEGUUPEG141U9THVUO'
client_secret = 'P2uyAUFTVIrON2lPui03gigoNbFiKICj7Ck0lvex'

print("=" * 80)
print("ALPACA OAuth2 TOKEN GENERATION")
print("=" * 80)

# OAuth2 token endpoint
token_url = "https://authx.alpaca.markets/v1/oauth2/token"

# Request parameters
data = {
    "grant_type": "client_credentials",
    "client_id": client_id,
    "client_secret": client_secret
}

headers = {
    "Content-Type": "application/x-www-form-urlencoded"
}

print(f"\nRequesting OAuth2 token from: {token_url}")
print("Grant Type: client_credentials")
print(f"Client ID: {client_id}")
print(f"Client Secret: {'*' * (len(client_secret) - 4) + client_secret[-4:]}")
print("\n" + "-" * 80)

try:
    response = requests.post(token_url, data=data, headers=headers)

    print(f"\nHTTP Status Code: {response.status_code}")
    print("Response Headers:")
    for key, value in response.headers.items():
        print(f"  {key}: {value}")

    print("\n" + "-" * 80)

    if response.status_code == 200:
        token_data = response.json()

        print("\n✅ OAuth2 Token Generated Successfully!")
        print("\n" + "=" * 80)
        print("TOKEN DETAILS:")
        print("=" * 80)

        # Display token information
        access_token = token_data.get('access_token', '')
        token_type = token_data.get('token_type', '')
        expires_in = token_data.get('expires_in', 0)
        scope = token_data.get('scope', '')

        print(f"\nToken Type: {token_type}")
        print(f"Expires In: {expires_in} seconds ({expires_in / 3600:.2f} hours)")
        print(f"Scope: {scope if scope else 'N/A'}")
        print(f"\nAccess Token (first 50 chars): {access_token[:50]}...")
        print(f"Access Token (last 10 chars): ...{access_token[-10:]}")
        print(f"Token Length: {len(access_token)} characters")

        print("\n" + "=" * 80)
        print("FULL RESPONSE:")
        print("=" * 80)
        print(json.dumps(token_data, indent=2))

        # Test using the token
        print("\n" + "=" * 80)
        print("TESTING TOKEN WITH ACCOUNT API:")
        print("=" * 80)

        account_url = "https://paper-api.alpaca.markets/v2/account"
        auth_headers = {
            "Authorization": f"Bearer {access_token}"
        }

        account_response = requests.get(account_url, headers=auth_headers)

        if account_response.status_code == 200:
            account = account_response.json()
            print("\n✅ Token works! Account retrieved successfully:")
            print(f"  Account Number: {account.get('account_number')}")
            print(f"  Portfolio Value: ${account.get('portfolio_value')}")
            print(f"  Cash: ${account.get('cash')}")
            print(f"  Buying Power: ${account.get('buying_power')}")
        else:
            print(f"\n⚠️ Token test failed: HTTP {account_response.status_code}")
            print(account_response.text)

    else:
        print("\n❌ Token generation failed!")
        print("\nResponse Body:")
        print(response.text)

        # Try to parse error details
        try:
            error_data = response.json()
            print("\nError Details:")
            print(json.dumps(error_data, indent=2))
        except:
            pass

except Exception as e:
    print(f"\n❌ Error: {e}")
    print(f"Error Type: {type(e).__name__}")

print("\n" + "=" * 80)
print("EXPECTED SUCCESSFUL OAUTH2 RESPONSE:")
print("=" * 80)

successful_response_example = {
    "access_token": "{TOKEN}",
    "expires_in": 899,
    "token_type": "Bearer"
}

print("\nWhen OAuth2 authentication works, you receive:")
print(json.dumps(successful_response_example, indent=2))

print("\nResponse Fields:")
print("  • access_token: The JWT token to use in API requests")
print("  • expires_in: Token validity in seconds (899s ≈ 15 minutes)")
print("  • token_type: Always 'Bearer' for OAuth2")

print("\n" + "=" * 80)
print("OAUTH2 vs API KEY AUTHENTICATION:")
print("=" * 80)
print("""
Two authentication methods available:

1. API Key Authentication (simpler, recommended) ✅ YOUR CURRENT METHOD:
   Headers:
     APCA-API-KEY-ID: {your_api_key}
     APCA-API-SECRET-KEY: {your_secret_key}

   Advantages:
     ✓ No token expiration
     ✓ No refresh workflow needed
     ✓ Simpler implementation
     ✓ Works for all personal trading apps

2. OAuth2 Token Authentication (requires OAuth2 client):
   Step 1: Get token from /v1/oauth2/token
   Response:
     {
       "access_token": "{token}",
       "expires_in": 899,
       "token_type": "Bearer"
     }

   Step 2: Use token in API calls
   Headers:
     Authorization: Bearer {access_token}

   Step 3: Refresh token before expiration (every ~15 minutes)

   OAuth2 is useful for:
     • Third-party applications
     • Apps acting on behalf of multiple users
     • Granular scope control
     • Time-limited access requirements

   Why your credentials don't work with OAuth2:
     • Your API keys are for direct authentication
     • OAuth2 requires separate OAuth2 client registration
     • Most personal trading apps don't need OAuth2

RECOMMENDATION:
  Continue using API Key authentication (APCA-API-KEY-ID/SECRET)
  It's simpler, more reliable, and perfect for your use case.
""")
print("=" * 80)
