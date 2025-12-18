#!/usr/bin/env python3
"""
Buy the Dip & Sell High Strategy
Finds stocks at lows, buys them, and sets aggressive profit targets
"""

import json
import os

import yfinance as yf
from colorama import Back, Fore, Style, init
from dotenv import load_dotenv

init(autoreset=True)
load_dotenv()

from alpaca.trading.client import TradingClient
from alpaca.trading.enums import OrderSide, TimeInForce
from alpaca.trading.requests import MarketOrderRequest

api_key = os.getenv("ALPACA_PAPER_API_KEY")
api_secret = os.getenv("ALPACA_PAPER_API_SECRET")
trading_client = TradingClient(api_key, api_secret, paper=True)

print(Fore.CYAN + "=" * 100)
print(Fore.CYAN + f"{'🎯 BUY THE DIP & SELL HIGH STRATEGY 🎯':^100}")
print(Fore.CYAN + f"{'Find stocks at lows, buy cheap, sell expensive!':^100}")
print(Fore.CYAN + "=" * 100 + Style.RESET_ALL)

# Stock universe to scan
STOCK_UNIVERSE = [
    # Mega Cap Tech
    "AAPL", "MSFT", "GOOGL", "AMZN", "META", "NVDA", "TSLA", "NFLX", "AMD", "INTC",
    # Growth
    "PLTR", "SNOW", "CRWD", "DDOG", "NET", "COIN", "SQ", "SHOP", "UBER", "ABNB",
    # Finance
    "JPM", "BAC", "WFC", "GS", "MS", "C", "V", "MA", "PYPL", "AXP",
    # Healthcare
    "JNJ", "UNH", "PFE", "ABBV", "TMO", "LLY", "MRK", "ABT", "DHR", "AMGN",
    # Consumer
    "COST", "WMT", "HD", "NKE", "SBUX", "MCD", "DIS", "PG", "KO", "PEP",
    # Semiconductors
    "AVGO", "QCOM", "TXN", "AMAT", "LRCX", "KLAC", "MRVL", "MU", "ADI", "ASML",
    # Energy
    "XOM", "CVX", "COP", "SLB", "EOG", "PSX", "MPC", "VLO", "OXY", "HAL",
    # Cloud/SaaS
    "CRM", "ORCL", "ADBE", "NOW", "WDAY", "TEAM", "ZS", "PANW", "FTNT", "OKTA",
]

def analyze_dip_opportunity(symbol):
    """Analyze if stock is at a good dip to buy"""
    try:
        ticker = yf.Ticker(symbol)

        # Get 1 year of history
        hist = ticker.history(period="1y")
        if len(hist) < 50:
            return None

        current_price = hist['Close'].iloc[-1]
        week_52_high = hist['High'].max()
        week_52_low = hist['Low'].min()

        # Calculate metrics
        pct_from_high = ((current_price - week_52_high) / week_52_high) * 100
        pct_from_low = ((current_price - week_52_low) / week_52_low) * 100

        # RSI calculation
        delta = hist['Close'].diff()
        gain = (delta.where(delta > 0, 0)).rolling(window=14).mean()
        loss = (-delta.where(delta < 0, 0)).rolling(window=14).mean()
        rs = gain / loss
        rsi = 100 - (100 / (1 + rs))
        current_rsi = rsi.iloc[-1]

        # 50-day and 200-day moving averages
        ma_50 = hist['Close'].rolling(window=50).mean().iloc[-1]
        ma_200 = hist['Close'].rolling(window=200).mean().iloc[-1] if len(hist) >= 200 else ma_50

        # Volume analysis
        avg_volume = hist['Volume'].rolling(window=20).mean().iloc[-1]
        recent_volume = hist['Volume'].iloc[-1]
        volume_surge = (recent_volume / avg_volume) if avg_volume > 0 else 1

        # Get info
        info = ticker.info
        market_cap = info.get('marketCap', 0)

        # Dip score (lower is better dip)
        # Strong dip: >20% from high, RSI < 40, near 52-week low
        dip_score = 0

        if pct_from_high < -20:  # More than 20% from high
            dip_score += 3
        elif pct_from_high < -10:  # More than 10% from high
            dip_score += 2
        elif pct_from_high < -5:  # More than 5% from high
            dip_score += 1

        if current_rsi < 30:  # Oversold
            dip_score += 3
        elif current_rsi < 40:  # Approaching oversold
            dip_score += 2
        elif current_rsi < 50:  # Below neutral
            dip_score += 1

        if pct_from_low < 20:  # Within 20% of 52-week low
            dip_score += 2

        if current_price < ma_50:  # Below 50-day MA
            dip_score += 1

        # Only return if it's a decent dip (score >= 4)
        if dip_score >= 4:
            return {
                'symbol': symbol,
                'current_price': current_price,
                'week_52_high': week_52_high,
                'week_52_low': week_52_low,
                'pct_from_high': pct_from_high,
                'pct_from_low': pct_from_low,
                'rsi': current_rsi,
                'ma_50': ma_50,
                'ma_200': ma_200,
                'volume_surge': volume_surge,
                'market_cap': market_cap,
                'dip_score': dip_score,
                'upside_to_high': -pct_from_high,  # Potential upside if it returns to 52w high
            }

        return None

    except Exception:
        return None

def find_dips():
    """Scan for stocks at attractive dips"""
    print(f"\n{Fore.YELLOW}🔍 Scanning {len(STOCK_UNIVERSE)} stocks for dip opportunities...{Style.RESET_ALL}")
    print(f"{Fore.CYAN}Looking for: Stocks down >10% from highs with oversold signals{Style.RESET_ALL}\n")

    opportunities = []

    for i, symbol in enumerate(STOCK_UNIVERSE, 1):
        print(f"\r{Fore.WHITE}Scanning: {symbol} ({i}/{len(STOCK_UNIVERSE)})...{Style.RESET_ALL}", end='', flush=True)

        dip = analyze_dip_opportunity(symbol)
        if dip:
            opportunities.append(dip)

    print(f"\n\n{Fore.GREEN}✓ Scan complete! Found {len(opportunities)} opportunities{Style.RESET_ALL}\n")

    # Sort by dip score (best opportunities first)
    opportunities.sort(key=lambda x: x['dip_score'], reverse=True)

    return opportunities

def display_opportunities(opportunities):
    """Display dip opportunities"""
    print(Fore.WHITE + Back.GREEN + " 🎯 TOP DIP OPPORTUNITIES (Buy Low, Sell High!) " + Style.RESET_ALL)
    print("-" * 100)

    print(f"\n{Fore.CYAN}{'Rank':<5} {'Symbol':<8} {'Price':<10} {'From High':<12} {'RSI':<8} "
          f"{'Upside':<12} {'Score':<8}{Style.RESET_ALL}")
    print("-" * 100)

    for i, opp in enumerate(opportunities[:20], 1):  # Top 20
        color = Fore.GREEN if opp['dip_score'] >= 7 else Fore.YELLOW

        print(f"{color}{i:<5} {opp['symbol']:<8} ${opp['current_price']:<9.2f} "
              f"{opp['pct_from_high']:>6.1f}% ↓   {opp['rsi']:<7.1f} "
              f"{opp['upside_to_high']:>6.1f}% ↑   {opp['dip_score']:<8}{Style.RESET_ALL}")

    print("-" * 100)

def get_account_info():
    """Get account information"""
    account = trading_client.get_account()
    return {
        'cash': float(account.cash),
        'buying_power': float(account.buying_power),
        'portfolio_value': float(account.portfolio_value)
    }

def buy_dips(opportunities, investment_per_stock=2000):
    """Buy the dip opportunities"""
    account = get_account_info()

    print(f"\n{Fore.WHITE + Back.MAGENTA} 💰 ACCOUNT STATUS 💰 {Style.RESET_ALL}")
    print(f"Buying Power: {Fore.GREEN}${account['buying_power']:,.2f}{Style.RESET_ALL}")
    print(f"Investment per stock: {Fore.YELLOW}${investment_per_stock:,.2f}{Style.RESET_ALL}\n")

    # Ask how many to buy
    print(f"{Fore.CYAN}Top {min(20, len(opportunities))} opportunities shown above{Style.RESET_ALL}")

    response = input(f"\n{Fore.YELLOW}How many stocks to buy? (1-{min(20, len(opportunities))}): {Style.RESET_ALL}").strip()

    try:
        num_to_buy = int(response)
        if num_to_buy < 1 or num_to_buy > min(20, len(opportunities)):
            print(f"{Fore.RED}Invalid number{Style.RESET_ALL}")
            return
    except:
        print(f"{Fore.RED}Invalid input{Style.RESET_ALL}")
        return

    selected = opportunities[:num_to_buy]
    total_cost = 0

    print(f"\n{Fore.WHITE + Back.CYAN} 🛒 PURCHASE PLAN 🛒 {Style.RESET_ALL}")
    print("-" * 100)

    for opp in selected:
        qty = int(investment_per_stock / opp['current_price'])
        cost = qty * opp['current_price']
        total_cost += cost

        print(f"{Fore.GREEN}{opp['symbol']}{Style.RESET_ALL}: {qty} shares @ ${opp['current_price']:.2f} = ${cost:,.2f} "
              f"(Down {abs(opp['pct_from_high']):.1f}% from high, Upside: {opp['upside_to_high']:.1f}%)")

    print("-" * 100)
    print(f"{Fore.YELLOW}Total Investment: ${total_cost:,.2f}{Style.RESET_ALL}")
    print(f"{Fore.GREEN}Remaining: ${account['buying_power'] - total_cost:,.2f}{Style.RESET_ALL}\n")

    confirm = input(f"{Fore.CYAN}Execute all buy orders? (yes/no): {Style.RESET_ALL}").strip().lower()

    if confirm == 'yes':
        print(f"\n{Fore.GREEN}Executing buy orders...{Style.RESET_ALL}\n")

        orders_placed = []

        for opp in selected:
            qty = int(investment_per_stock / opp['current_price'])

            try:
                order_request = MarketOrderRequest(
                    symbol=opp['symbol'],
                    qty=qty,
                    side=OrderSide.BUY,
                    time_in_force=TimeInForce.DAY
                )

                trading_client.submit_order(order_request)

                print(f"{Fore.GREEN}✓ {opp['symbol']}{Style.RESET_ALL}: Bought {qty} shares @ ${opp['current_price']:.2f}")
                orders_placed.append({
                    'symbol': opp['symbol'],
                    'qty': qty,
                    'price': opp['current_price'],
                    'upside': opp['upside_to_high']
                })

            except Exception as e:
                print(f"{Fore.RED}✗ {opp['symbol']}: Failed - {e}{Style.RESET_ALL}")

        # Update trigger settings for aggressive profit taking
        print(f"\n{Fore.YELLOW}Setting up aggressive profit targets...{Style.RESET_ALL}")
        update_profit_targets(high_target=True)

        print(f"\n{Fore.CYAN}{'=' * 100}")
        print(f"{'✓ DIP BUYING COMPLETE':^100}")
        print(f"{'=' * 100}{Style.RESET_ALL}\n")

        print(f"{Fore.GREEN}Bought {len(orders_placed)} stocks at their lows!{Style.RESET_ALL}")

        avg_upside = sum(o['upside'] for o in orders_placed) / len(orders_placed) if orders_placed else 0
        print(f"{Fore.YELLOW}Average upside to 52-week high: {avg_upside:.1f}%{Style.RESET_ALL}\n")

        print(f"{Fore.CYAN}Monitor your positions: python dashboard_enhanced.py{Style.RESET_ALL}")
        print(f"{Fore.CYAN}Your trigger system will automatically sell at profit targets!{Style.RESET_ALL}\n")

    else:
        print(f"\n{Fore.YELLOW}Orders cancelled{Style.RESET_ALL}\n")

def update_profit_targets(high_target=True):
    """Update trigger configuration for high profit targets"""
    config_file = "data/triggers.json"

    try:
        if os.path.exists(config_file):
            with open(config_file) as f:
                config = json.load(f)
        else:
            config = {}

        if high_target:
            # Aggressive profit taking
            config['take_profit_pct'] = 15.0  # Sell at 15% profit
            config['take_profit_enabled'] = True
            config['stop_loss_pct'] = 5.0  # Wider stop loss to avoid being stopped out
            config['stop_loss_enabled'] = True
            config['trailing_stop_pct'] = 8.0  # Trailing stop at 8%
            config['trailing_stop_enabled'] = True

            print(f"{Fore.GREEN}✓ Profit targets set to 15% (aggressive){Style.RESET_ALL}")
            print(f"{Fore.GREEN}✓ Stop loss set to 5% (wider){Style.RESET_ALL}")
            print(f"{Fore.GREEN}✓ Trailing stop set to 8%{Style.RESET_ALL}")

        # Save config
        os.makedirs("data", exist_ok=True)
        with open(config_file, 'w') as f:
            json.dump(config, f, indent=2)

    except Exception as e:
        print(f"{Fore.RED}Could not update triggers: {e}{Style.RESET_ALL}")

if __name__ == "__main__":
    # Find opportunities
    opportunities = find_dips()

    if opportunities:
        display_opportunities(opportunities)
        buy_dips(opportunities, investment_per_stock=2000)
    else:
        print(f"\n{Fore.YELLOW}No strong dip opportunities found at this time{Style.RESET_ALL}")
        print(f"{Fore.CYAN}Market might be at highs - consider waiting for pullbacks{Style.RESET_ALL}\n")
