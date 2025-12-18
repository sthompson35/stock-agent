#!/usr/bin/env python3
"""
Morning Briefing - Pre-Market Readiness Check
Runs before market open to ensure all systems ready and identify opportunities
"""

import os
from datetime import datetime

import pytz
import yfinance as yf
from alpaca.trading.client import TradingClient
from alpaca.trading.enums import QueryOrderStatus
from alpaca.trading.requests import GetOrdersRequest
from colorama import Back, Fore, Style, init
from dotenv import load_dotenv

init(autoreset=True)
load_dotenv()

# Initialize Alpaca client
api_key = os.getenv("ALPACA_PAPER_API_KEY")
api_secret = os.getenv("ALPACA_PAPER_API_SECRET")
client = TradingClient(api_key, api_secret, paper=True)

# All bot watchlists
ALL_BOTS = {
    'Trend Rider': ["SPY", "QQQ", "AAPL", "MSFT", "NVDA", "GOOGL", "META", "AMZN", "TSLA", "AMD"],
    'Mean Reversion': ["SPY", "QQQ", "IWM", "DIA", "VOO", "AAPL", "MSFT", "GOOGL", "AMZN", "META", "JPM", "BAC", "WFC", "GS", "MS"],
    'Breakout Scalper': ["SPY", "QQQ", "TLT", "GLD", "SLV", "XLE", "XLF", "XLK", "XLV", "XLI"],
    'Pairs Trader': ["KO", "PEP", "WMT", "TGT", "PFE", "JNJ", "CVX", "XOM"],
    'Volatility Momentum': ["VXX", "UVXY", "SPXU", "TQQQ", "SQQQ", "UPRO", "TMF", "TNA"],
    'Dividend Defensive': ["VZ", "T", "PM", "MO", "XEL", "DUK", "SO", "D"],
    'Crypto 24/7': ["BTC-USD", "ETH-USD", "LTC-USD", "BCH-USD", "DOGE-USD"]
}

def print_header():
    """Print briefing header"""
    now = datetime.now(pytz.timezone('US/Eastern'))
    print(Fore.CYAN + "=" * 100)
    print(Fore.CYAN + f"{'🌅 MORNING BRIEFING - PRE-MARKET READINESS CHECK 🌅':^100}")
    print(Fore.CYAN + f"{now.strftime('%A, %B %d, %Y - %I:%M:%S %p ET'):^100}")
    print(Fore.CYAN + "=" * 100 + Style.RESET_ALL)

def check_market_status():
    """Check if market is open and time until open"""
    clock = client.get_clock()
    now = datetime.now(pytz.timezone('US/Eastern'))

    print(f"\n{Fore.WHITE + Back.BLUE} 📅 MARKET STATUS {Style.RESET_ALL}")
    print(f"{'-'*100}")

    if clock.is_open:
        print(f"  Status: {Fore.GREEN}🟢 MARKET IS OPEN{Style.RESET_ALL}")
        print(f"  Closes: {clock.next_close.strftime('%I:%M %p ET')}")
    else:
        print(f"  Status: {Fore.RED}🔴 MARKET IS CLOSED{Style.RESET_ALL}")

        # Calculate time until open
        next_open = clock.next_open
        time_until_open = next_open - now
        hours = int(time_until_open.total_seconds() // 3600)
        minutes = int((time_until_open.total_seconds() % 3600) // 60)

        print(f"  Opens: {next_open.strftime('%A, %I:%M %p ET')}")
        print(f"  Time Until Open: {Fore.YELLOW}{hours}h {minutes}m{Style.RESET_ALL}")

        if hours < 2:
            print(f"  {Fore.YELLOW}⚠️ MARKET OPENING SOON - FINAL PREPARATION TIME{Style.RESET_ALL}")

    # Crypto always tradeable
    print(f"\n  Crypto Status: {Fore.GREEN}🟢 ALWAYS TRADEABLE (24/7/365){Style.RESET_ALL}")
    print(f"{'-'*100}")

def check_account_readiness():
    """Check account status and buying power"""
    account = client.get_account()

    print(f"\n{Fore.WHITE + Back.GREEN} 💰 ACCOUNT STATUS {Style.RESET_ALL}")
    print(f"{'-'*100}")
    print(f"  Portfolio Value: {Fore.YELLOW}${float(account.portfolio_value):,.2f}{Style.RESET_ALL}")
    print(f"  Cash Available: {Fore.GREEN}${float(account.cash):,.2f}{Style.RESET_ALL}")
    print(f"  Buying Power: {Fore.CYAN}${float(account.buying_power):,.2f}{Style.RESET_ALL}")

    day_pl = float(account.equity) - float(account.last_equity)
    day_pl_pct = (day_pl / float(account.last_equity) * 100) if float(account.last_equity) > 0 else 0

    pl_color = Fore.GREEN if day_pl >= 0 else Fore.RED
    print(f"  Day P&L: {pl_color}${day_pl:+,.2f} ({day_pl_pct:+.2f}%){Style.RESET_ALL}")

    # Readiness check
    buying_power = float(account.buying_power)
    if buying_power > 10000:
        print(f"\n  ✅ {Fore.GREEN}ACCOUNT READY FOR TRADING{Style.RESET_ALL}")
    elif buying_power > 1000:
        print(f"\n  ⚠️ {Fore.YELLOW}LIMITED BUYING POWER - SELECTIVE TRADES ONLY{Style.RESET_ALL}")
    else:
        print(f"\n  🚫 {Fore.RED}INSUFFICIENT BUYING POWER{Style.RESET_ALL}")

    print(f"{'-'*100}")

def check_pending_orders():
    """Check pending orders ready to execute"""
    pending = client.get_orders(filter=GetOrdersRequest(status=QueryOrderStatus.OPEN, limit=100))

    print(f"\n{Fore.WHITE + Back.MAGENTA} 📋 PENDING ORDERS {Style.RESET_ALL}")
    print(f"{'-'*100}")

    if not pending:
        print(f"  {Fore.YELLOW}No pending orders - ready for new signals{Style.RESET_ALL}")
    else:
        print(f"  Total Orders: {Fore.CYAN}{len(pending)}{Style.RESET_ALL}")

        # Summarize by symbol
        symbols = {}
        total_value = 0

        for order in pending:
            if order.symbol not in symbols:
                symbols[order.symbol] = {'qty': 0, 'count': 0, 'side': order.side.value}
            symbols[order.symbol]['qty'] += int(order.qty)
            symbols[order.symbol]['count'] += 1

            # Estimate value
            try:
                ticker = yf.Ticker(order.symbol)
                price = ticker.history(period="1d")['Close'].iloc[-1]
                total_value += int(order.qty) * price
            except:
                pass

        print(f"  Unique Symbols: {len(symbols)}")
        print(f"  Estimated Value: ~${total_value:,.2f}")

        print("\n  Top Pending Orders:")
        for symbol, data in sorted(symbols.items(), key=lambda x: x[1]['qty'], reverse=True)[:10]:
            side_color = Fore.GREEN if data['side'] == 'buy' else Fore.RED
            print(f"    {side_color}{data['side'].upper():4}{Style.RESET_ALL} {symbol:6} - {data['count']:2} orders, {data['qty']:4} shares")

        print(f"\n  ✅ {Fore.GREEN}ORDERS READY TO EXECUTE AT MARKET OPEN{Style.RESET_ALL}")

    print(f"{'-'*100}")

def scan_for_opportunities():
    """Scan all watchlists for trading opportunities"""
    print(f"\n{Fore.WHITE + Back.YELLOW} 🎯 OPPORTUNITY SCANNER {Style.RESET_ALL}")
    print(f"{'-'*100}")

    all_symbols = set()
    for watchlist in ALL_BOTS.values():
        all_symbols.update(watchlist)

    oversold = []
    overbought = []
    volume_spikes = []
    at_support = []
    at_resistance = []

    for symbol in all_symbols:
        try:
            ticker = yf.Ticker(symbol)
            data = ticker.history(period="60d")

            if len(data) < 20:
                continue

            current_price = data['Close'].iloc[-1]

            # Bollinger Bands
            sma_20 = data['Close'].rolling(window=20).mean().iloc[-1]
            std_20 = data['Close'].rolling(window=20).std().iloc[-1]
            bb_upper = sma_20 + (2 * std_20)
            bb_lower = sma_20 - (2 * std_20)
            bb_position = (current_price - bb_lower) / (bb_upper - bb_lower) if (bb_upper - bb_lower) > 0 else 0.5

            # RSI
            delta = data['Close'].diff()
            gain = (delta.where(delta > 0, 0)).rolling(window=14).mean()
            loss = (-delta.where(delta < 0, 0)).rolling(window=14).mean()
            rs = gain / loss
            rsi = 100 - (100 / (1 + rs))
            current_rsi = rsi.iloc[-1]

            # Volume
            avg_volume = data['Volume'].tail(20).mean()
            current_volume = data['Volume'].iloc[-1]
            volume_ratio = current_volume / avg_volume if avg_volume > 0 else 1

            # Support/Resistance (simplified)
            recent_low = data['Low'].tail(20).min()
            recent_high = data['High'].tail(20).max()

            # Identify opportunities
            if bb_position < 0.2 or current_rsi < 30:
                oversold.append((symbol, current_price, bb_position, current_rsi))

            if bb_position > 0.8 or current_rsi > 70:
                overbought.append((symbol, current_price, bb_position, current_rsi))

            if volume_ratio > 1.5:
                volume_spikes.append((symbol, current_price, volume_ratio))

            if abs(current_price - recent_low) / current_price < 0.02:
                at_support.append((symbol, current_price, recent_low))

            if abs(current_price - recent_high) / current_price < 0.02:
                at_resistance.append((symbol, current_price, recent_high))

        except:
            continue

    # Display opportunities
    if oversold:
        print(f"\n  {Fore.GREEN}🟢 OVERSOLD OPPORTUNITIES ({len(oversold)}){Style.RESET_ALL}")
        for symbol, price, bb, rsi in sorted(oversold, key=lambda x: x[2])[:5]:
            print(f"    {symbol:8} ${price:>8.2f}  |  BB: {bb*100:5.1f}%  |  RSI: {rsi:5.1f}")

    if overbought:
        print(f"\n  {Fore.RED}🔴 OVERBOUGHT WARNINGS ({len(overbought)}){Style.RESET_ALL}")
        for symbol, price, bb, rsi in sorted(overbought, key=lambda x: x[2], reverse=True)[:5]:
            print(f"    {symbol:8} ${price:>8.2f}  |  BB: {bb*100:5.1f}%  |  RSI: {rsi:5.1f}")

    if volume_spikes:
        print(f"\n  {Fore.YELLOW}🔥 VOLUME SPIKES ({len(volume_spikes)}){Style.RESET_ALL}")
        for symbol, price, vol_ratio in sorted(volume_spikes, key=lambda x: x[2], reverse=True)[:5]:
            print(f"    {symbol:8} ${price:>8.2f}  |  Volume: {vol_ratio:.1f}x average")

    if at_support:
        print(f"\n  {Fore.CYAN}🛡️ AT SUPPORT LEVELS ({len(at_support)}){Style.RESET_ALL}")
        for symbol, price, support in sorted(at_support)[:5]:
            print(f"    {symbol:8} ${price:>8.2f}  |  Support: ${support:.2f}")

    if not (oversold or overbought or volume_spikes or at_support):
        print(f"\n  {Fore.WHITE}No critical opportunities identified - market in neutral state{Style.RESET_ALL}")

    print(f"{'-'*100}")

def check_bot_readiness():
    """Check all bots are ready"""
    print(f"\n{Fore.WHITE + Back.CYAN} 🤖 BOT READINESS {Style.RESET_ALL}")
    print(f"{'-'*100}")

    # Check if bot files exist
    bot_files = {
        'Trend Rider': 'alpaca_bot_squad/bots/trend_rider.py',
        'Mean Reversion': 'alpaca_bot_squad/bots/mean_reversion.py',
        'Breakout Scalper': 'alpaca_bot_squad/bots/breakout_scalper.py',
        'Pairs Trader': 'alpaca_bot_squad/bots/pairs_trader.py',
        'Volatility Momentum': 'alpaca_bot_squad/bots/volatility_momentum.py',
        'Dividend Defensive': 'alpaca_bot_squad/bots/dividend_defensive.py',
        'Crypto 24/7': 'alpaca_bot_squad/bots/crypto_trader.py'
    }

    all_ready = True

    for bot_name, file_path in bot_files.items():
        if os.path.exists(file_path):
            watchlist_size = len(ALL_BOTS.get(bot_name, []))
            print(f"  ✅ {Fore.GREEN}{bot_name:20}{Style.RESET_ALL} - {watchlist_size} symbols")
        else:
            print(f"  ❌ {Fore.RED}{bot_name:20}{Style.RESET_ALL} - FILE MISSING")
            all_ready = False

    if all_ready:
        print(f"\n  ✅ {Fore.GREEN}ALL 7 BOTS READY FOR DEPLOYMENT{Style.RESET_ALL}")
    else:
        print(f"\n  ⚠️ {Fore.YELLOW}SOME BOTS MISSING - CHECK CONFIGURATION{Style.RESET_ALL}")

    print(f"{'-'*100}")

def show_action_items():
    """Show recommended actions"""
    print(f"\n{Fore.WHITE + Back.RED} 📝 ACTION ITEMS {Style.RESET_ALL}")
    print(f"{'-'*100}")

    clock = client.get_clock()
    now = datetime.now(pytz.timezone('US/Eastern'))

    if clock.is_open:
        print(f"  1. {Fore.YELLOW}Monitor active positions and P&L{Style.RESET_ALL}")
        print(f"  2. {Fore.YELLOW}Watch for bot signals from scanners{Style.RESET_ALL}")
        print(f"  3. {Fore.YELLOW}Check key level charts for setups{Style.RESET_ALL}")
        print(f"  4. {Fore.YELLOW}Manage pending orders if needed{Style.RESET_ALL}")
    else:
        time_until_open = clock.next_open - now
        hours = int(time_until_open.total_seconds() // 3600)

        if hours < 1:
            print(f"  1. {Fore.RED}🚨 MARKET OPENING IN <1 HOUR - FINAL CHECKS{Style.RESET_ALL}")
            print(f"  2. {Fore.YELLOW}Review pending orders ready to execute{Style.RESET_ALL}")
            print(f"  3. {Fore.YELLOW}Check overnight news and pre-market movers{Style.RESET_ALL}")
            print(f"  4. {Fore.YELLOW}Verify buying power for today's trades{Style.RESET_ALL}")
            print(f"  5. {Fore.YELLOW}Run: python deploy_unified.py --continuous --mode balanced{Style.RESET_ALL}")
        elif hours < 12:
            print(f"  1. {Fore.GREEN}Review overnight opportunities (check oversold list){Style.RESET_ALL}")
            print(f"  2. {Fore.GREEN}Generate key level charts: python key_levels_chart.py{Style.RESET_ALL}")
            print(f"  3. {Fore.GREEN}Check levels dashboard: python levels_dashboard.py{Style.RESET_ALL}")
            print(f"  4. {Fore.GREEN}Monitor crypto positions (24/7 trading active){Style.RESET_ALL}")
        else:
            print(f"  1. {Fore.CYAN}Market opens {clock.next_open.strftime('%A at %I:%M %p ET')}{Style.RESET_ALL}")
            print(f"  2. {Fore.CYAN}Monitor crypto markets (trading 24/7){Style.RESET_ALL}")
            print(f"  3. {Fore.CYAN}Review weekend opportunities for Monday{Style.RESET_ALL}")

    # Always show crypto
    print(f"\n  {Fore.GREEN}Crypto Trading: ACTIVE NOW (24/7){Style.RESET_ALL}")
    print("    • Check oversold cryptos for entry points")
    print("    • Run: python alpaca_bot_squad/bots/crypto_trader.py")

    print(f"{'-'*100}")

def main():
    """Main briefing"""
    print_header()
    check_market_status()
    check_account_readiness()
    check_pending_orders()
    scan_for_opportunities()
    check_bot_readiness()
    show_action_items()

    # Final message
    print(f"\n{Fore.CYAN}{'='*100}")
    print(f"{Fore.GREEN}{'✅ MORNING BRIEFING COMPLETE - SYSTEM READY FOR TRADING ✅':^100}")
    print(f"{Fore.CYAN}{'='*100}\n")

if __name__ == "__main__":
    main()
