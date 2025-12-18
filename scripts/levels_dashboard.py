#!/usr/bin/env python3
"""
Trading Levels Dashboard
Real-time display of all key technical levels across all bot watchlists
Shows support/resistance, Bollinger Bands, moving averages, and trading zones
"""

import os
from datetime import datetime

import yfinance as yf
from colorama import Back, Fore, Style, init
from dotenv import load_dotenv

init(autoreset=True)
load_dotenv()

# Bot watchlists
WATCHLISTS = {
    'Trend Rider': ["SPY", "QQQ", "AAPL", "MSFT", "NVDA", "GOOGL", "META", "AMZN", "TSLA", "AMD"],
    'Mean Reversion': ["SPY", "QQQ", "IWM", "DIA", "VOO", "AAPL", "MSFT", "GOOGL", "AMZN", "META", "JPM", "BAC", "WFC", "GS", "MS"],
    'Breakout Scalper': ["SPY", "QQQ", "TLT", "GLD", "SLV", "XLE", "XLF", "XLK", "XLV", "XLI"],
    'Pairs Trader': ["KO", "PEP", "WMT", "TGT", "PFE", "JNJ", "CVX", "XOM"],
    'Volatility Momentum': ["VXX", "UVXY", "SPXU", "TQQQ", "SQQQ", "UPRO", "TMF", "TNA"],
    'Dividend Defensive': ["VZ", "T", "PM", "MO", "XEL", "DUK", "SO", "D"],
    'Crypto 24/7': ["BTC-USD", "ETH-USD", "LTC-USD", "BCH-USD", "DOGE-USD"]
}

def clear_screen():
    os.system('cls' if os.name == 'nt' else 'clear')

def calculate_key_levels(symbol, period="60d"):
    """Calculate all key technical levels for a symbol"""
    try:
        ticker = yf.Ticker(symbol)
        data = ticker.history(period=period)

        if len(data) < 20:
            return None

        current_price = data['Close'].iloc[-1]

        # Bollinger Bands
        sma_20 = data['Close'].rolling(window=20).mean().iloc[-1]
        std_20 = data['Close'].rolling(window=20).std().iloc[-1]
        bb_upper = sma_20 + (2 * std_20)
        bb_lower = sma_20 - (2 * std_20)
        bb_position = (current_price - bb_lower) / (bb_upper - bb_lower) if (bb_upper - bb_lower) > 0 else 0.5

        # Moving Averages
        sma_50 = data['Close'].rolling(window=50).mean().iloc[-1] if len(data) >= 50 else sma_20

        # RSI
        delta = data['Close'].diff()
        gain = (delta.where(delta > 0, 0)).rolling(window=14).mean()
        loss = (-delta.where(delta < 0, 0)).rolling(window=14).mean()
        rs = gain / loss
        rsi = 100 - (100 / (1 + rs))
        current_rsi = rsi.iloc[-1]

        # Support/Resistance (simplified - last 20 days)
        recent_highs = data['High'].tail(20)
        recent_lows = data['Low'].tail(20)
        resistance = recent_highs.max()
        support = recent_lows.min()

        # Find nearest S/R
        highs = data['High'].values
        lows = data['Low'].values

        supports_below = [l for l in lows if l < current_price]
        resistances_above = [h for h in highs if h > current_price]

        nearest_support = max(supports_below) if supports_below else support
        nearest_resistance = min(resistances_above) if resistances_above else resistance

        # Volume analysis
        avg_volume = data['Volume'].tail(20).mean()
        current_volume = data['Volume'].iloc[-1]
        volume_ratio = current_volume / avg_volume if avg_volume > 0 else 1

        # Distance from key levels
        dist_to_support = ((current_price - nearest_support) / current_price) * 100
        dist_to_resistance = ((nearest_resistance - current_price) / current_price) * 100
        dist_to_sma20 = ((current_price - sma_20) / current_price) * 100

        return {
            'symbol': symbol,
            'current_price': current_price,
            'sma_20': sma_20,
            'sma_50': sma_50,
            'bb_upper': bb_upper,
            'bb_lower': bb_lower,
            'bb_position': bb_position,
            'rsi': current_rsi,
            'support': nearest_support,
            'resistance': nearest_resistance,
            'dist_to_support': dist_to_support,
            'dist_to_resistance': dist_to_resistance,
            'dist_to_sma20': dist_to_sma20,
            'volume_ratio': volume_ratio
        }

    except Exception:
        return None

def get_level_color(bb_position, rsi):
    """Get color based on technical position"""
    if bb_position > 0.8 or rsi > 70:
        return Fore.RED  # Overbought
    elif bb_position < 0.2 or rsi < 30:
        return Fore.GREEN  # Oversold
    else:
        return Fore.YELLOW  # Neutral

def get_trend_indicator(current, sma_20, sma_50):
    """Get trend indicator"""
    if current > sma_20 > sma_50:
        return "📈 UP"
    elif current < sma_20 < sma_50:
        return "📉 DOWN"
    else:
        return "➡️ FLAT"

def display_bot_levels(bot_name, symbols):
    """Display key levels for a bot's watchlist"""
    print(f"\n{Fore.WHITE + Back.BLUE} {bot_name.upper()} {Style.RESET_ALL}")
    print(f"{'-'*140}")
    print(f"{Fore.WHITE}{'SYMBOL':<8} {'PRICE':>10} {'S/R':>10} {'BB%':>8} {'RSI':>6} "
          f"{'TREND':>8} {'SMA20':>10} {'SMA50':>10} {'VOL':>8} {'STATUS':<20}{Style.RESET_ALL}")
    print(f"{'-'*140}")

    for symbol in symbols:
        levels = calculate_key_levels(symbol)

        if not levels:
            continue

        # Color coding
        color = get_level_color(levels['bb_position'], levels['rsi'])
        trend = get_trend_indicator(levels['current_price'], levels['sma_20'], levels['sma_50'])

        # Volume indicator
        vol_indicator = "🔥" if levels['volume_ratio'] > 1.5 else "📊" if levels['volume_ratio'] > 1.2 else "  "

        # Status based on position
        if levels['bb_position'] > 0.8:
            status = "⚠️ OVERBOUGHT"
        elif levels['bb_position'] < 0.2:
            status = "✨ OVERSOLD"
        elif levels['dist_to_support'] < 2:
            status = "🛡️ AT SUPPORT"
        elif levels['dist_to_resistance'] < 2:
            status = "🚧 AT RESISTANCE"
        else:
            status = "✓ NEUTRAL"

        print(f"{color}{levels['symbol']:<8} "
              f"${levels['current_price']:>9.2f} "
              f"${levels['support']:>4.0f}/${levels['resistance']:<4.0f} "
              f"{levels['bb_position']*100:>7.1f}% "
              f"{levels['rsi']:>6.1f} "
              f"{trend:>8} "
              f"${levels['sma_20']:>9.2f} "
              f"${levels['sma_50']:>9.2f} "
              f"{vol_indicator}{levels['volume_ratio']:>6.1f}x "
              f"{status:<20}{Style.RESET_ALL}")

def display_alerts():
    """Display critical level alerts across all symbols"""
    print(f"\n{Fore.BLACK + Back.YELLOW} ⚠️ CRITICAL LEVEL ALERTS {Style.RESET_ALL}")
    print(f"{'-'*140}")

    all_symbols = set()
    for watchlist in WATCHLISTS.values():
        all_symbols.update(watchlist)

    alerts = []

    for symbol in sorted(all_symbols):
        levels = calculate_key_levels(symbol)
        if not levels:
            continue

        # Check for critical levels
        if levels['bb_position'] > 0.9:
            alerts.append(f"🔴 {symbol:6} - EXTREME OVERBOUGHT (BB: {levels['bb_position']*100:.1f}%, RSI: {levels['rsi']:.1f})")
        elif levels['bb_position'] < 0.1:
            alerts.append(f"🟢 {symbol:6} - EXTREME OVERSOLD (BB: {levels['bb_position']*100:.1f}%, RSI: {levels['rsi']:.1f})")
        elif levels['dist_to_support'] < 1:
            alerts.append(f"🛡️ {symbol:6} - TESTING SUPPORT at ${levels['support']:.2f} (current: ${levels['current_price']:.2f})")
        elif levels['dist_to_resistance'] < 1:
            alerts.append(f"🚧 {symbol:6} - TESTING RESISTANCE at ${levels['resistance']:.2f} (current: ${levels['current_price']:.2f})")
        elif levels['rsi'] > 75:
            alerts.append(f"📊 {symbol:6} - HIGH RSI: {levels['rsi']:.1f} (overbought)")
        elif levels['rsi'] < 25:
            alerts.append(f"📊 {symbol:6} - LOW RSI: {levels['rsi']:.1f} (oversold)")
        elif levels['volume_ratio'] > 2.0:
            alerts.append(f"🔥 {symbol:6} - VOLUME SPIKE: {levels['volume_ratio']:.1f}x average")

    if alerts:
        for alert in alerts:
            print(f"  {alert}")
    else:
        print(f"  {Fore.GREEN}✓ No critical alerts - all levels normal{Style.RESET_ALL}")

    print(f"{'-'*140}")

def display_summary():
    """Display overall market summary"""
    all_symbols = set()
    for watchlist in WATCHLISTS.values():
        all_symbols.update(watchlist)

    overbought = 0
    oversold = 0
    uptrend = 0
    downtrend = 0
    high_volume = 0

    for symbol in all_symbols:
        levels = calculate_key_levels(symbol)
        if not levels:
            continue

        if levels['bb_position'] > 0.7:
            overbought += 1
        elif levels['bb_position'] < 0.3:
            oversold += 1

        if levels['current_price'] > levels['sma_20'] > levels['sma_50']:
            uptrend += 1
        elif levels['current_price'] < levels['sma_20'] < levels['sma_50']:
            downtrend += 1

        if levels['volume_ratio'] > 1.5:
            high_volume += 1

    total = len(all_symbols)

    print(f"\n{Fore.WHITE + Back.CYAN} 📊 MARKET SUMMARY {Style.RESET_ALL}")
    print(f"{'-'*140}")
    print(f"  Total Symbols: {total}")
    print(f"  Overbought: {Fore.RED}{overbought}{Style.RESET_ALL} ({overbought/total*100:.1f}%)")
    print(f"  Oversold: {Fore.GREEN}{oversold}{Style.RESET_ALL} ({oversold/total*100:.1f}%)")
    print(f"  Uptrend: {Fore.GREEN}{uptrend}{Style.RESET_ALL} ({uptrend/total*100:.1f}%)")
    print(f"  Downtrend: {Fore.RED}{downtrend}{Style.RESET_ALL} ({downtrend/total*100:.1f}%)")
    print(f"  High Volume: {Fore.YELLOW}{high_volume}{Style.RESET_ALL} ({high_volume/total*100:.1f}%)")
    print(f"{'-'*140}")

def main():
    """Main dashboard display"""
    clear_screen()

    # Header
    now = datetime.now().strftime('%Y-%m-%d %H:%M:%S')
    print(Fore.CYAN + "=" * 140)
    print(Fore.CYAN + f"{'KEY LEVELS TRADING DASHBOARD':^140}")
    print(Fore.CYAN + f"{'Real-Time Technical Analysis Across All Bot Watchlists':^140}")
    print(Fore.CYAN + f"{now:^140}")
    print(Fore.CYAN + "=" * 140 + Style.RESET_ALL)

    # Display alerts first
    display_alerts()

    # Display summary
    display_summary()

    # Display each bot's levels
    for bot_name, symbols in WATCHLISTS.items():
        display_bot_levels(bot_name, symbols)

    # Legend
    print(f"\n{Fore.WHITE + Back.MAGENTA} LEGEND {Style.RESET_ALL}")
    print(f"{'-'*140}")
    print("  BB% = Bollinger Band Position (0%=lower band, 100%=upper band)")
    print("  S/R = Support/Resistance levels")
    print("  VOL = Volume ratio vs 20-day average")
    print("  🔥 = High volume (>1.5x)  |  📊 = Elevated volume (>1.2x)")
    print(f"  {Fore.RED}Red{Style.RESET_ALL} = Overbought  |  {Fore.GREEN}Green{Style.RESET_ALL} = Oversold  |  {Fore.YELLOW}Yellow{Style.RESET_ALL} = Neutral")
    print(f"{'-'*140}\n")

if __name__ == "__main__":
    main()
