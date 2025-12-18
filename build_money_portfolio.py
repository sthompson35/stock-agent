#!/usr/bin/env python3
"""
Money-Making Portfolio Builder
Creates a balanced portfolio designed for income + growth
"""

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

print(Fore.CYAN + "=" * 90)
print(Fore.CYAN + f"{'💰 MONEY-MAKING PORTFOLIO BUILDER 💰':^90}")
print(Fore.CYAN + f"{'Income + Growth Strategy':^90}")
print(Fore.CYAN + "=" * 90 + Style.RESET_ALL)

# Portfolio Strategy
PORTFOLIO_STRATEGY = {
    "DIVIDEND_INCOME": {
        "allocation": 30,  # 30% of portfolio
        "description": "High-dividend stocks for monthly income",
        "stocks": {
            "JEPI": 3000,   # JPMorgan Equity Premium Income ETF - Monthly dividends ~9% yield
            "JEPQ": 3000,   # JPMorgan Nasdaq Equity Premium Income ETF - Monthly dividends
            "SCHD": 3000,   # Schwab US Dividend Equity ETF - Quarterly dividends ~3.5% yield
            "O": 2000,      # Realty Income - Monthly dividends "The Monthly Dividend Company"
            "QYLD": 2000,   # Global X NASDAQ 100 Covered Call ETF - Monthly ~12% yield
        }
    },
    "GROWTH_TECH": {
        "allocation": 25,  # 25% of portfolio
        "description": "High-growth tech for capital appreciation",
        "stocks": {
            "NVDA": 3000,   # NVIDIA - AI leader
            "MSFT": 3000,   # Microsoft - Cloud + AI
            "GOOGL": 3000,  # Google - Search + AI
            "AVGO": 2000,   # Broadcom - Semiconductors
            "META": 2000,   # Meta - Social + AI
        }
    },
    "INDEX_CORE": {
        "allocation": 25,  # 25% of portfolio
        "description": "Broad market ETFs for stability",
        "stocks": {
            "SPY": 4000,    # S&P 500
            "VOO": 4000,    # Vanguard S&P 500
            "QQQ": 4000,    # Nasdaq 100
            "VTI": 3000,    # Total Stock Market
        }
    },
    "DIVIDEND_ARISTOCRATS": {
        "allocation": 10,  # 10% of portfolio
        "description": "Companies with 25+ years of dividend increases",
        "stocks": {
            "JNJ": 2000,    # Johnson & Johnson - Healthcare
            "PG": 2000,     # Procter & Gamble - Consumer goods
            "KO": 2000,     # Coca-Cola - Beverages
            "PEP": 2000,    # PepsiCo - Food & Beverage
        }
    },
    "REIT_INCOME": {
        "allocation": 10,  # 10% of portfolio
        "description": "Real Estate for diversification + income",
        "stocks": {
            "VNQ": 2000,    # Vanguard Real Estate ETF
            "IYR": 2000,    # iShares US Real Estate
            "XLRE": 2000,   # Real Estate Select Sector SPDR
        }
    }
}

def get_account_info():
    """Get account information"""
    account = trading_client.get_account()
    return {
        'cash': float(account.cash),
        'buying_power': float(account.buying_power),
        'portfolio_value': float(account.portfolio_value)
    }

def analyze_stock(symbol):
    """Get stock info and yield"""
    try:
        ticker = yf.Ticker(symbol)
        info = ticker.info
        current_price = ticker.history(period="1d")['Close'].iloc[-1]

        return {
            'symbol': symbol,
            'price': current_price,
            'name': info.get('longName', 'N/A')[:50],
            'dividend_yield': info.get('dividendYield', 0) * 100 if info.get('dividendYield') else 0,
            'forward_pe': info.get('forwardPE', 'N/A'),
            'market_cap': info.get('marketCap', 0),
        }
    except Exception:
        return None

def display_strategy():
    """Display portfolio strategy"""
    print(f"\n{Fore.WHITE + Back.GREEN} 💰 MONEY-MAKING STRATEGY 💰 {Style.RESET_ALL}")
    print("-" * 90)

    total_allocation = sum(cat['allocation'] for cat in PORTFOLIO_STRATEGY.values())

    for category, details in PORTFOLIO_STRATEGY.items():
        print(f"\n{Fore.YELLOW}{category.replace('_', ' ').title()}{Style.RESET_ALL} "
              f"({details['allocation']}% of portfolio)")
        print(f"  {details['description']}")
        print(f"  Stocks: {', '.join(details['stocks'].keys())}")

    print(f"\n{Fore.GREEN}Total Portfolio Coverage: {total_allocation}%{Style.RESET_ALL}")
    print("-" * 90)

def calculate_income_potential(account_value):
    """Calculate potential annual income"""
    print(f"\n{Fore.WHITE + Back.BLUE} 💵 INCOME PROJECTION 💵 {Style.RESET_ALL}")
    print("-" * 90)

    # Conservative dividend yield estimates
    income_sources = {
        "JEPI/JEPQ (Monthly Dividends)": {"allocation": 0.12, "yield": 0.09},  # 12% allocation, 9% yield
        "QYLD (Monthly Covered Calls)": {"allocation": 0.04, "yield": 0.12},   # 4% allocation, 12% yield
        "O - Realty Income (Monthly)": {"allocation": 0.04, "yield": 0.06},    # 4% allocation, 6% yield
        "SCHD (Quarterly Dividends)": {"allocation": 0.06, "yield": 0.035},    # 6% allocation, 3.5% yield
        "Dividend Aristocrats": {"allocation": 0.10, "yield": 0.025},          # 10% allocation, 2.5% yield
        "REITs": {"allocation": 0.06, "yield": 0.04},                          # 6% allocation, 4% yield
        "Tech Stocks": {"allocation": 0.10, "yield": 0.005},                   # 10% allocation, 0.5% yield
    }

    total_annual_income = 0

    for source, details in income_sources.items():
        allocation_amount = account_value * details['allocation']
        annual_income = allocation_amount * details['yield']
        monthly_income = annual_income / 12

        total_annual_income += annual_income

        print(f"\n{Fore.CYAN}{source}{Style.RESET_ALL}")
        print(f"  Allocation: ${allocation_amount:,.2f} ({details['allocation']*100:.0f}%)")
        print(f"  Annual Yield: {details['yield']*100:.1f}%")
        print(f"  Monthly Income: {Fore.GREEN}${monthly_income:,.2f}{Style.RESET_ALL}")
        print(f"  Annual Income: {Fore.GREEN}${annual_income:,.2f}{Style.RESET_ALL}")

    total_monthly = total_annual_income / 12

    print(f"\n{'-' * 90}")
    print(f"{Fore.GREEN}💰 TOTAL PROJECTED INCOME:{Style.RESET_ALL}")
    print(f"  Monthly: {Fore.YELLOW}${total_monthly:,.2f}{Style.RESET_ALL}")
    print(f"  Annual: {Fore.YELLOW}${total_annual_income:,.2f}{Style.RESET_ALL}")
    print(f"  Effective Yield: {Fore.YELLOW}{(total_annual_income/account_value*100):.2f}%{Style.RESET_ALL}")
    print("-" * 90)

    return total_annual_income, total_monthly

def build_portfolio():
    """Build the money-making portfolio"""
    account = get_account_info()

    print(f"\n{Fore.WHITE + Back.MAGENTA} ACCOUNT STATUS {Style.RESET_ALL}")
    print("-" * 90)
    print(f"Available Buying Power: {Fore.GREEN}${account['buying_power']:,.2f}{Style.RESET_ALL}")
    print(f"Current Portfolio Value: {Fore.YELLOW}${account['portfolio_value']:,.2f}{Style.RESET_ALL}")
    print("-" * 90)

    # Display strategy
    display_strategy()

    # Calculate income potential
    calculate_income_potential(account['portfolio_value'])

    # Show what we'll buy
    print(f"\n{Fore.WHITE + Back.CYAN} 🛒 PORTFOLIO BUILDING PLAN 🛒 {Style.RESET_ALL}")
    print("-" * 90)

    all_orders = []
    total_cost = 0

    for category, details in PORTFOLIO_STRATEGY.items():
        print(f"\n{Fore.YELLOW}📊 {category.replace('_', ' ').title()}{Style.RESET_ALL}")

        for symbol, allocation in details['stocks'].items():
            stock_info = analyze_stock(symbol)

            if stock_info:
                qty = int(allocation / stock_info['price'])
                cost = qty * stock_info['price']

                if qty > 0:
                    div_info = f" | Yield: {stock_info['dividend_yield']:.2f}%" if stock_info['dividend_yield'] > 0 else ""

                    print(f"  • {Fore.GREEN}{symbol}{Style.RESET_ALL}: {qty} shares @ ${stock_info['price']:.2f} "
                          f"= ${cost:,.2f}{div_info}")

                    all_orders.append({
                        'symbol': symbol,
                        'qty': qty,
                        'price': stock_info['price'],
                        'cost': cost,
                        'name': stock_info['name'],
                        'yield': stock_info['dividend_yield']
                    })

                    total_cost += cost

    # Summary
    print(f"\n{Fore.CYAN}{'=' * 90}")
    print(f"{'PORTFOLIO SUMMARY':^90}")
    print(f"{'=' * 90}{Style.RESET_ALL}")

    print(f"\nTotal Stocks/ETFs: {Fore.YELLOW}{len(all_orders)}{Style.RESET_ALL}")
    print(f"Total Investment: {Fore.YELLOW}${total_cost:,.2f}{Style.RESET_ALL}")
    print(f"Remaining Buying Power: {Fore.GREEN}${account['buying_power'] - total_cost:,.2f}{Style.RESET_ALL}")

    # Ask to execute
    print(f"\n{Fore.YELLOW}{'=' * 90}")
    print("This will create a COMPLETE money-making portfolio!")
    print(f"{'=' * 90}{Style.RESET_ALL}\n")

    response = input(f"{Fore.CYAN}Execute ALL orders now? (yes/no): {Style.RESET_ALL}").strip().lower()

    if response == 'yes':
        print(f"\n{Fore.GREEN}Executing portfolio build...{Style.RESET_ALL}\n")

        orders_placed = []
        orders_failed = []

        for order in all_orders:
            try:
                order_request = MarketOrderRequest(
                    symbol=order['symbol'],
                    qty=order['qty'],
                    side=OrderSide.BUY,
                    time_in_force=TimeInForce.DAY
                )

                trading_client.submit_order(order_request)

                print(f"{Fore.GREEN}✓ {order['symbol']}{Style.RESET_ALL}: {order['qty']} shares @ ${order['price']:.2f}")
                orders_placed.append(order)

            except Exception as e:
                print(f"{Fore.RED}✗ {order['symbol']}: Failed - {e}{Style.RESET_ALL}")
                orders_failed.append(order)

        # Final summary
        print(f"\n{Fore.CYAN}{'=' * 90}")
        print(f"{'EXECUTION COMPLETE':^90}")
        print(f"{'=' * 90}{Style.RESET_ALL}\n")

        print(f"{Fore.GREEN}✓ Orders Placed: {len(orders_placed)}{Style.RESET_ALL}")
        if orders_failed:
            print(f"{Fore.RED}✗ Orders Failed: {len(orders_failed)}{Style.RESET_ALL}")

        total_invested = sum(o['cost'] for o in orders_placed)
        print(f"\n{Fore.YELLOW}Total Invested: ${total_invested:,.2f}{Style.RESET_ALL}")

        # Income summary
        high_yield_stocks = [o for o in orders_placed if o['yield'] > 5]
        if high_yield_stocks:
            print(f"\n{Fore.GREEN}💰 High-Yield Holdings ({len(high_yield_stocks)}):{Style.RESET_ALL}")
            for stock in high_yield_stocks:
                annual_div = stock['cost'] * (stock['yield'] / 100)
                monthly_div = annual_div / 12
                print(f"  • {stock['symbol']}: {stock['yield']:.2f}% yield = ${monthly_div:,.2f}/month")

        print(f"\n{Fore.GREEN}✓ Your money-making portfolio is ready!{Style.RESET_ALL}")
        print(f"{Fore.CYAN}Monitor at: https://app.alpaca.markets/paper/dashboard{Style.RESET_ALL}\n")

    else:
        print(f"\n{Fore.YELLOW}Order execution cancelled{Style.RESET_ALL}")
        print(f"{Fore.CYAN}Run this script again when ready to build your portfolio{Style.RESET_ALL}\n")

if __name__ == "__main__":
    build_portfolio()
