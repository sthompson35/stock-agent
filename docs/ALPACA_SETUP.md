# Alpaca API Setup Guide

## Getting Your Alpaca API Keys

1. **Sign up for Alpaca Paper Trading** (free):
   - Visit: https://app.alpaca.markets/signup
   - Create an account
   - Navigate to: https://app.alpaca.markets/paper/dashboard/overview

2. **Generate API Keys**:
   - Click on "Your API Keys" in the dashboard
   - Click "Generate New Key"
   - **Save both keys immediately** (secret key is only shown once)
   - You'll get:
     - `APCA-API-KEY-ID` (your API key)
     - `APCA-API-SECRET-KEY` (your secret key)

3. **Test Your API Keys**:
   ```bash
   # Replace with your actual keys
   curl -v https://paper-api.alpaca.markets/v2/account \
     -H "APCA-API-KEY-ID: YOUR_API_KEY_HERE" \
     -H "APCA-API-SECRET-KEY: YOUR_SECRET_KEY_HERE"
   ```

   **Expected Response** (200 OK):
   ```json
   {
     "id": "...",
     "account_number": "...",
     "status": "ACTIVE",
     "currency": "USD",
     "buying_power": "100000",
     "cash": "100000",
     ...
   }
   ```

## Configuring the Stock Agent

### Option 1: Using .env file (Recommended)

1. Copy the example file:
   ```bash
   cp .env.example .env
   ```

2. Edit `.env` and add your keys:
   ```bash
   ALPACA_PAPER_API_KEY=PKxxxxxxxxxxxxxxxxxx
   ALPACA_PAPER_API_SECRET=xxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxx
   ALPACA_PAPER_BASE_URL=https://paper-api.alpaca.markets
   ```

### Option 2: Using config/api_keys.py

Edit `config/api_keys.py`:
```python
ALPACA_API_KEY = "PKxxxxxxxxxxxxxxxxxx"
ALPACA_SECRET_KEY = "xxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxx"
ALPACA_BASE_URL = "https://paper-api.alpaca.markets"
```

## Running the Agent

Once configured, run:
```bash
# Check status
python scripts/run_agent.py --command status

# Start in paper trading mode
python scripts/run_agent.py --mode paper --watchlist AAPL MSFT GOOGL

# Run a backtest
python scripts/run_agent.py --command backtest --symbol AAPL \
  --start-date 2024-01-01 --end-date 2024-12-31
```

## Common Errors

### 403 Forbidden
- **Cause**: Missing or incorrect API keys
- **Fix**: Verify your keys are correct and properly configured

### 401 Unauthorized
- **Cause**: Invalid API keys
- **Fix**: Regenerate keys in Alpaca dashboard

### Connection Refused
- **Cause**: Wrong base URL
- **Fix**: Use `https://paper-api.alpaca.markets` for paper trading

## Additional API Keys (Optional)

### Alpha Vantage (Free tier: 25 requests/day)
- Get key: https://www.alphavantage.co/support/#api-key
- Add to `.env`: `ALPHA_VANTAGE_API_KEY=your_key_here`

### News API (Free tier: 100 requests/day)
- Get key: https://newsapi.org/register
- Add to `.env`: `NEWS_API_KEY=your_key_here`

## Security Notes

⚠️ **IMPORTANT**:
- Never commit `.env` or `config/api_keys.py` to version control
- Keep your secret keys private
- Use paper trading for testing (default)
- Switch to live trading only when ready

## Support

- Alpaca Docs: https://docs.alpaca.markets/
- Alpaca Community: https://forum.alpaca.markets/
