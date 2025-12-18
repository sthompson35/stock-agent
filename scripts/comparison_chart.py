#!/usr/bin/env python3
"""
Multi-Symbol Comparison Chart
Compare key levels across multiple symbols on a single dashboard
Perfect for bot watchlist analysis
"""

import os
from datetime import datetime

import matplotlib.gridspec as gridspec
import matplotlib.pyplot as plt
import seaborn as sns
import yfinance as yf

sns.set_style("darkgrid")

def create_comparison_chart(symbols, period="60d", save_path=None):
    """Create comparison chart for multiple symbols"""

    num_symbols = len(symbols)
    fig = plt.figure(figsize=(18, 4 * num_symbols))
    gs = gridspec.GridSpec(num_symbols, 2, width_ratios=[3, 1], hspace=0.3, wspace=0.2)

    fig.suptitle(f'Multi-Symbol Key Levels Analysis - {datetime.now().strftime("%Y-%m-%d %H:%M")}',
                 fontsize=16, fontweight='bold', y=0.995)

    for idx, symbol in enumerate(symbols):
        try:
            # Fetch data
            ticker = yf.Ticker(symbol)
            data = ticker.history(period=period)

            if len(data) < 20:
                continue

            # Calculate indicators
            current_price = data['Close'].iloc[-1]

            # Bollinger Bands
            sma_20 = data['Close'].rolling(window=20).mean()
            std_20 = data['Close'].rolling(window=20).std()
            bb_upper = sma_20 + (2 * std_20)
            bb_lower = sma_20 - (2 * std_20)

            # RSI
            delta = data['Close'].diff()
            gain = (delta.where(delta > 0, 0)).rolling(window=14).mean()
            loss = (-delta.where(delta < 0, 0)).rolling(window=14).mean()
            rs = gain / loss
            rsi = 100 - (100 / (1 + rs))

            # Support/Resistance
            highs = data['High'].values
            lows = data['Low'].values
            window = 10

            support_levels = []
            resistance_levels = []

            for i in range(window, len(data) - window):
                if lows[i] == min(lows[i-window:i+window+1]):
                    support_levels.append(lows[i])
                if highs[i] == max(highs[i-window:i+window+1]):
                    resistance_levels.append(highs[i])

            # Price chart
            ax_price = plt.subplot(gs[idx, 0])
            dates = data.index

            # Plot price
            ax_price.plot(dates, data['Close'], color='white', linewidth=2, label='Close', zorder=10)
            ax_price.fill_between(dates, data['Low'], data['High'], alpha=0.2, color='gray')

            # Bollinger Bands
            ax_price.plot(dates, bb_upper, color='#AA96DA', linewidth=1, linestyle='--', alpha=0.7)
            ax_price.plot(dates, sma_20, color='#FCBAD3', linewidth=1.5, linestyle='-', alpha=0.8, label='SMA 20')
            ax_price.plot(dates, bb_lower, color='#AA96DA', linewidth=1, linestyle='--', alpha=0.7)
            ax_price.fill_between(dates, bb_upper, bb_lower, alpha=0.1, color='purple', label='BB')

            # Support/Resistance
            for support in set(support_levels):
                if support > data['Low'].min() * 0.95:  # Filter noise
                    ax_price.axhline(y=support, color='green', linewidth=1, linestyle='-', alpha=0.3)

            for resistance in set(resistance_levels):
                if resistance < data['High'].max() * 1.05:  # Filter noise
                    ax_price.axhline(y=resistance, color='red', linewidth=1, linestyle='-', alpha=0.3)

            # Current price line
            ax_price.axhline(y=current_price, color='yellow', linewidth=2, linestyle=':', alpha=0.8, label=f'Current: ${current_price:.2f}')

            # Formatting
            ax_price.set_title(f'{symbol} - Price & Bollinger Bands', fontsize=12, fontweight='bold')
            ax_price.set_ylabel('Price ($)', fontsize=10)
            ax_price.legend(loc='upper left', fontsize=8)
            ax_price.grid(True, alpha=0.3)

            # Add info box
            bb_position = (current_price - bb_lower.iloc[-1]) / (bb_upper.iloc[-1] - bb_lower.iloc[-1])
            info_text = f"BB: {bb_position*100:.1f}%\nRSI: {rsi.iloc[-1]:.1f}"
            ax_price.text(0.98, 0.98, info_text, transform=ax_price.transAxes,
                         fontsize=9, verticalalignment='top', horizontalalignment='right',
                         bbox={"boxstyle": 'round', "facecolor": 'black', "alpha": 0.7},
                         color='white', fontweight='bold')

            # RSI chart
            ax_rsi = plt.subplot(gs[idx, 1])
            ax_rsi.plot(dates, rsi, color='purple', linewidth=1.5)
            ax_rsi.axhline(y=70, color='red', linestyle='--', linewidth=1, alpha=0.7)
            ax_rsi.axhline(y=30, color='green', linestyle='--', linewidth=1, alpha=0.7)
            ax_rsi.axhline(y=50, color='gray', linestyle=':', linewidth=0.5, alpha=0.5)
            ax_rsi.fill_between(dates, 30, 70, alpha=0.1, color='gray')

            # Color zones
            current_rsi = rsi.iloc[-1]
            if current_rsi > 70:
                ax_rsi.axhspan(70, 100, alpha=0.2, color='red')
            elif current_rsi < 30:
                ax_rsi.axhspan(0, 30, alpha=0.2, color='green')

            ax_rsi.set_title('RSI (14)', fontsize=12, fontweight='bold')
            ax_rsi.set_ylabel('RSI', fontsize=10)
            ax_rsi.set_ylim(0, 100)
            ax_rsi.grid(True, alpha=0.3)

        except Exception as e:
            print(f"Error processing {symbol}: {str(e)}")
            continue

    plt.tight_layout()

    if save_path:
        plt.savefig(save_path, dpi=300, bbox_inches='tight', facecolor='white')
        print(f"Comparison chart saved to {save_path}")

    return fig

def main():
    """Generate comparison charts for all bots"""
    import sys

    # Bot watchlists
    watchlists = {
        'trend_rider': ["SPY", "QQQ", "AAPL", "MSFT", "NVDA"],
        'mean_reversion': ["SPY", "QQQ", "IWM", "DIA", "VOO"],
        'breakout_scalper': ["SPY", "QQQ", "TLT", "GLD", "SLV"],
        'pairs_trader': ["KO", "PEP", "WMT", "TGT"],
        'volatility': ["VXX", "UVXY", "TQQQ", "SQQQ"],
        'dividend': ["VZ", "T", "PM", "MO"],
        'crypto': ["BTC-USD", "ETH-USD", "LTC-USD"]
    }

    # Create output directory
    output_dir = "data/charts"
    os.makedirs(output_dir, exist_ok=True)

    # Process command-line argument for specific bot
    if len(sys.argv) > 1:
        bot_name = sys.argv[1].lower()
        if bot_name in watchlists:
            watchlists = {bot_name: watchlists[bot_name]}
        else:
            print(f"Unknown bot: {bot_name}")
            print(f"Available: {', '.join(watchlists.keys())}")
            return

    print(f"\n{'='*80}")
    print("MULTI-SYMBOL COMPARISON CHART GENERATOR".center(80))
    print(f"{'='*80}\n")

    for bot_name, symbols in watchlists.items():
        print(f"\nProcessing {bot_name.upper()} ({len(symbols)} symbols)...")

        try:
            save_path = f"{output_dir}/{bot_name}_comparison.png"
            create_comparison_chart(symbols, period="60d", save_path=save_path)
            print(f"✓ Completed {bot_name}")
        except Exception as e:
            print(f"✗ Error processing {bot_name}: {str(e)}")

    print(f"\n{'='*80}")
    print("Comparison charts complete!".center(80))
    print(f"Charts saved to {output_dir}/".center(80))
    print(f"{'='*80}\n")

if __name__ == "__main__":
    main()
