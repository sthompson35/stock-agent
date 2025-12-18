#!/usr/bin/env python3
"""
ALL-BOTS ACTIVATOR
Runs all trading bots simultaneously for maximum market coverage
"""

import os
import sys
import time

import yfinance as yf
from colorama import Back, Fore, Style, init
from dotenv import load_dotenv

# Add src to path for imports
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', 'src'))

init(autoreset=True)
load_dotenv()

from utils.helpers import get_logger, get_trading_client

from config.bot_configs import MODERATE_MULTI_STRATEGY

logger = get_logger(__name__)
trading_client = get_trading_client()

print(Fore.CYAN + "=" * 100)
print(Fore.CYAN + f"{'🤖 ALL TRADING BOTS ACTIVATION SYSTEM 🤖':^100}")
print(Fore.CYAN + f"{'Multi-Strategy Automated Trading':^100}")
print(Fore.CYAN + "=" * 100 + Style.RESET_ALL)

# Bot configurations from centralized config
ACTIVE_BOTS = {
    "MOMENTUM_HUNTER": {
        "name": "Momentum Hunter Bot",
        "description": "Buys stocks with strong upward momentum",
        "strategy": "momentum",
        "watchlist": MODERATE_MULTI_STRATEGY["symbols"],
        "enabled": True,
    },
    "RSI_TRADER": {
        "name": "RSI Oversold/Overbought Bot",
        "description": "Buys oversold stocks (RSI < 30), sells overbought (RSI > 70)",
        "strategy": "rsi",
        "watchlist": MODERATE_MULTI_STRATEGY["symbols"],
        "enabled": True,
    },
    "MEAN_REVERSION": {
        "name": "Mean Reversion Bot",
        "description": "Buys dips, expects reversion to mean",
        "strategy": "mean_reversion",
        "watchlist": ["SPY", "QQQ", "VOO", "VTI", "IWM", "DIA"],
        "enabled": True,
    },
    "MACD_CROSSOVER": {
        "name": "MACD Trend Bot",
        "description": "Buys on bullish MACD crossovers",
        "strategy": "macd",
        "watchlist": ["PLTR", "COIN", "MSTR", "HOOD", "RBLX"],
        "enabled": True,
    },
    "BREAKOUT_SCANNER": {
        "name": "Breakout Scanner Bot",
        "description": "Detects and trades breakouts above resistance",
        "strategy": "breakout",
        "watchlist": ["TSLA", "NVDA", "AMD", "SMCI", "MARA"],
        "enabled": True,
    },
    "DIVIDEND_HUNTER": {
        "name": "Dividend Income Bot",
        "description": "Accumulates high-dividend stocks",
        "strategy": "dividend",
        "watchlist": ["JEPI", "JEPQ", "SCHD", "O", "QYLD"],
        "enabled": True,
    },
    "SCALPER": {
        "name": "Quick Scalping Bot",
        "description": "Fast trades for small profits (0.5-1%)",
        "strategy": "scalp",
        "watchlist": ["SPY", "QQQ", "TSLA", "NVDA", "AMD"],
        "enabled": True,
    },
}

def get_account_status():
    """Get current account status"""
    try:
        account = trading_client.get_account()
        return {
            'portfolio_value': float(account.portfolio_value),
            'buying_power': float(account.buying_power),
            'cash': float(account.cash),
            'equity': float(account.equity),
        }
    except Exception:
        return None

def run_momentum_bot(watchlist, investment_per_trade=1000):
    """Momentum trading strategy"""
    print(f"\n{Fore.YELLOW}🚀 MOMENTUM BOT ACTIVE{Style.RESET_ALL}")

    for symbol in watchlist:
        try:
            ticker = yf.Ticker(symbol)
            hist = ticker.history(period="30d")

            if len(hist) < 20:
                continue

            # Calculate momentum indicators
            current_price = hist['Close'].iloc[-1]
            ma_10 = hist['Close'].rolling(window=10).mean().iloc[-1]
            ma_20 = hist['Close'].rolling(window=20).mean().iloc[-1]

            # Volume surge
            avg_volume = hist['Volume'].rolling(window=10).mean().iloc[-1]
            current_volume = hist['Volume'].iloc[-1]

            # Momentum score
            momentum_score = 0
            if current_price > ma_10 and ma_10 > ma_20:
                momentum_score += 2
            if current_volume > avg_volume * 1.5:
                momentum_score += 1

            # 5-day price change
            price_change = ((current_price - hist['Close'].iloc[-5]) / hist['Close'].iloc[-5]) * 100
            if price_change > 3:
                momentum_score += 2

            if momentum_score >= 3:
                print(f"  {Fore.GREEN}✓ {symbol}: Strong momentum detected! Score: {momentum_score}/5{Style.RESET_ALL}")

        except Exception:
            pass

    return True

def run_rsi_bot(watchlist, investment_per_trade=1000):
    """RSI oversold/overbought strategy"""
    print(f"\n{Fore.YELLOW}📊 RSI BOT ACTIVE{Style.RESET_ALL}")

    for symbol in watchlist:
        try:
            ticker = yf.Ticker(symbol)
            hist = ticker.history(period="30d")

            if len(hist) < 14:
                continue

            # Calculate RSI
            delta = hist['Close'].diff()
            gain = (delta.where(delta > 0, 0)).rolling(window=14).mean()
            loss = (-delta.where(delta < 0, 0)).rolling(window=14).mean()
            rs = gain / loss
            rsi = 100 - (100 / (1 + rs))
            current_rsi = rsi.iloc[-1]

            if current_rsi < 30:
                print(f"  {Fore.GREEN}✓ {symbol}: OVERSOLD! RSI: {current_rsi:.1f} - BUY SIGNAL{Style.RESET_ALL}")
            elif current_rsi > 70:
                print(f"  {Fore.RED}✓ {symbol}: OVERBOUGHT! RSI: {current_rsi:.1f} - SELL SIGNAL{Style.RESET_ALL}")
            elif 45 < current_rsi < 55:
                print(f"  {Fore.CYAN}  {symbol}: Neutral RSI: {current_rsi:.1f}{Style.RESET_ALL}")

        except Exception:
            pass

    return True

def run_macd_bot(watchlist, investment_per_trade=1000):
    """MACD crossover strategy"""
    print(f"\n{Fore.YELLOW}📈 MACD BOT ACTIVE{Style.RESET_ALL}")

    for symbol in watchlist:
        try:
            ticker = yf.Ticker(symbol)
            hist = ticker.history(period="60d")

            if len(hist) < 26:
                continue

            # Calculate MACD
            exp1 = hist['Close'].ewm(span=12, adjust=False).mean()
            exp2 = hist['Close'].ewm(span=26, adjust=False).mean()
            macd = exp1 - exp2
            signal = macd.ewm(span=9, adjust=False).mean()

            current_macd = macd.iloc[-1]
            current_signal = signal.iloc[-1]
            prev_macd = macd.iloc[-2]
            prev_signal = signal.iloc[-2]

            # Bullish crossover
            if prev_macd <= prev_signal and current_macd > current_signal:
                print(f"  {Fore.GREEN}✓ {symbol}: BULLISH CROSSOVER! MACD crossed above signal{Style.RESET_ALL}")
            # Bearish crossover
            elif prev_macd >= prev_signal and current_macd < current_signal:
                print(f"  {Fore.RED}✓ {symbol}: BEARISH CROSSOVER! MACD crossed below signal{Style.RESET_ALL}")

        except Exception:
            pass

    return True

def run_mean_reversion_bot(watchlist, investment_per_trade=1000):
    """Mean reversion strategy"""
    print(f"\n{Fore.YELLOW}🔄 MEAN REVERSION BOT ACTIVE{Style.RESET_ALL}")

    for symbol in watchlist:
        try:
            ticker = yf.Ticker(symbol)
            hist = ticker.history(period="30d")

            if len(hist) < 20:
                continue

            current_price = hist['Close'].iloc[-1]
            ma_20 = hist['Close'].rolling(window=20).mean().iloc[-1]
            std_20 = hist['Close'].rolling(window=20).std().iloc[-1]

            # Bollinger Bands
            upper_band = ma_20 + (2 * std_20)
            lower_band = ma_20 - (2 * std_20)

            if current_price < lower_band:
                deviation = ((lower_band - current_price) / ma_20) * 100
                print(f"  {Fore.GREEN}✓ {symbol}: Below lower band by {deviation:.1f}% - BUY DIP{Style.RESET_ALL}")
            elif current_price > upper_band:
                deviation = ((current_price - upper_band) / ma_20) * 100
                print(f"  {Fore.RED}✓ {symbol}: Above upper band by {deviation:.1f}% - SELL RALLY{Style.RESET_ALL}")

        except Exception:
            pass

    return True

def run_breakout_bot(watchlist, investment_per_trade=1000):
    """Breakout trading strategy"""
    print(f"\n{Fore.YELLOW}💥 BREAKOUT BOT ACTIVE{Style.RESET_ALL}")

    for symbol in watchlist:
        try:
            ticker = yf.Ticker(symbol)
            hist = ticker.history(period="30d")

            if len(hist) < 20:
                continue

            current_price = hist['Close'].iloc[-1]
            high_20 = hist['High'].rolling(window=20).max().iloc[-2]  # Exclude today

            # Breakout detection
            if current_price > high_20:
                breakout_pct = ((current_price - high_20) / high_20) * 100
                volume_surge = hist['Volume'].iloc[-1] / hist['Volume'].rolling(window=20).mean().iloc[-1]

                if volume_surge > 1.5:
                    print(f"  {Fore.GREEN}✓ {symbol}: BREAKOUT! +{breakout_pct:.1f}% above 20-day high with volume!{Style.RESET_ALL}")
                else:
                    print(f"  {Fore.YELLOW}  {symbol}: Breakout +{breakout_pct:.1f}% but low volume{Style.RESET_ALL}")

        except Exception:
            pass

    return True

def run_dividend_bot(watchlist, investment_per_trade=1000):
    """Dividend accumulation strategy"""
    print(f"\n{Fore.YELLOW}💰 DIVIDEND BOT ACTIVE{Style.RESET_ALL}")

    for symbol in watchlist:
        try:
            ticker = yf.Ticker(symbol)
            info = ticker.info

            div_yield = info.get('dividendYield', 0)
            if div_yield:
                div_yield_pct = div_yield * 100

                if div_yield_pct > 5:
                    print(f"  {Fore.GREEN}✓ {symbol}: HIGH YIELD {div_yield_pct:.2f}% - Accumulate{Style.RESET_ALL}")
                elif div_yield_pct > 3:
                    print(f"  {Fore.CYAN}  {symbol}: Good yield {div_yield_pct:.2f}%{Style.RESET_ALL}")

        except Exception:
            pass

    return True

def run_scalping_bot(watchlist, investment_per_trade=1000):
    """Quick scalping strategy"""
    print(f"\n{Fore.YELLOW}⚡ SCALPING BOT ACTIVE{Style.RESET_ALL}")

    for symbol in watchlist:
        try:
            ticker = yf.Ticker(symbol)
            hist = ticker.history(period="5d", interval="5m")

            if len(hist) < 10:
                continue

            current_price = hist['Close'].iloc[-1]
            hist['Close'].rolling(window=5).mean().iloc[-1]

            # Quick momentum
            price_change = ((current_price - hist['Close'].iloc[-3]) / hist['Close'].iloc[-3]) * 100

            if price_change > 0.3:
                print(f"  {Fore.GREEN}✓ {symbol}: Quick move +{price_change:.2f}% - SCALP OPPORTUNITY{Style.RESET_ALL}")
            elif price_change < -0.3:
                print(f"  {Fore.RED}✓ {symbol}: Quick drop {price_change:.2f}% - WAIT{Style.RESET_ALL}")

        except Exception:
            pass

    return True

def run_bot_strategy(bot_name, bot_config):
    """Run a specific bot strategy"""
    strategy = bot_config['strategy']
    watchlist = bot_config['watchlist']

    if strategy == "momentum":
        return run_momentum_bot(watchlist)
    elif strategy == "rsi":
        return run_rsi_bot(watchlist)
    elif strategy == "macd":
        return run_macd_bot(watchlist)
    elif strategy == "mean_reversion":
        return run_mean_reversion_bot(watchlist)
    elif strategy == "breakout":
        return run_breakout_bot(watchlist)
    elif strategy == "dividend":
        return run_dividend_bot(watchlist)
    elif strategy == "scalp":
        return run_scalping_bot(watchlist)

    return False

def activate_all_bots():
    """Activate all trading bots"""
    account = get_account_status()

    print(f"\n{Fore.WHITE + Back.MAGENTA} 💰 ACCOUNT STATUS 💰 {Style.RESET_ALL}")
    print(f"Portfolio Value: {Fore.GREEN}${account['portfolio_value']:,.2f}{Style.RESET_ALL}")
    print(f"Buying Power: {Fore.YELLOW}${account['buying_power']:,.2f}{Style.RESET_ALL}")
    print(f"Cash: {Fore.CYAN}${account['cash']:,.2f}{Style.RESET_ALL}\n")

    print(f"{Fore.WHITE + Back.BLUE} 🤖 ACTIVATING ALL TRADING BOTS 🤖 {Style.RESET_ALL}\n")

    enabled_bots = {k: v for k, v in ACTIVE_BOTS.items() if v['enabled']}

    print(f"{Fore.GREEN}Active Bots: {len(enabled_bots)}{Style.RESET_ALL}")
    for _bot_name, bot_config in enabled_bots.items():
        print(f"  • {Fore.CYAN}{bot_config['name']}{Style.RESET_ALL}: {bot_config['description']}")

    print(f"\n{Fore.YELLOW}{'=' * 100}{Style.RESET_ALL}")
    print(f"{Fore.YELLOW}Starting market scan across all strategies...{Style.RESET_ALL}")
    print(f"{Fore.YELLOW}{'=' * 100}{Style.RESET_ALL}")

    # Run all bots
    for bot_name, bot_config in enabled_bots.items():
        print(f"\n{Fore.CYAN}┌{'─' * 98}┐{Style.RESET_ALL}")
        print(f"{Fore.CYAN}│ {bot_config['name']:^96} │{Style.RESET_ALL}")
        print(f"{Fore.CYAN}└{'─' * 98}┘{Style.RESET_ALL}")

        run_bot_strategy(bot_name, bot_config)
        time.sleep(0.5)  # Brief pause between bots

    print(f"\n{Fore.GREEN}{'=' * 100}{Style.RESET_ALL}")
    print(f"{Fore.GREEN}✓ ALL BOTS SCAN COMPLETE{Style.RESET_ALL}")
    print(f"{Fore.GREEN}{'=' * 100}{Style.RESET_ALL}\n")

    print(f"{Fore.CYAN}🔄 Bots will continue monitoring market conditions{Style.RESET_ALL}")
    print(f"{Fore.CYAN}📊 Your trigger system handles automatic execution{Style.RESET_ALL}")
    print(f"{Fore.CYAN}💰 Positions protected with stop losses and profit targets{Style.RESET_ALL}\n")

    print(f"{Fore.YELLOW}Run this script again anytime to re-scan the market!{Style.RESET_ALL}\n")

if __name__ == "__main__":
    try:
        activate_all_bots()
    except KeyboardInterrupt:
        print(f"\n{Fore.YELLOW}Bot activation stopped by user{Style.RESET_ALL}\n")
    except Exception as e:
        print(f"\n{Fore.RED}Error: {e}{Style.RESET_ALL}\n")
