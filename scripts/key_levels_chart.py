#!/usr/bin/env python3
"""
Key Levels Chart Generator
Identifies and visualizes all critical support/resistance levels, Bollinger Bands,
moving averages, Fibonacci levels, volume profile, and trading zones
"""

import os

import matplotlib.dates as mdates
import matplotlib.pyplot as plt
import numpy as np
import seaborn as sns
import yfinance as yf
from dotenv import load_dotenv

load_dotenv()

# Seaborn styling
sns.set_style("darkgrid")
plt.rcParams['figure.figsize'] = (16, 12)

class KeyLevelsChart:
    """Generate comprehensive technical analysis charts with key levels"""

    def __init__(self, symbol, period="3mo", interval="1d"):
        self.symbol = symbol
        self.period = period
        self.interval = interval
        self.data = None
        self.key_levels = {}

    def fetch_data(self):
        """Fetch historical data"""
        ticker = yf.Ticker(self.symbol)
        self.data = ticker.history(period=self.period, interval=self.interval)

        if len(self.data) < 20:
            raise ValueError(f"Insufficient data for {self.symbol}")

        return self.data

    def calculate_support_resistance(self):
        """Identify key support and resistance levels"""
        highs = self.data['High'].values
        lows = self.data['Low'].values
        closes = self.data['Close'].values

        # Find pivot points
        support_levels = []
        resistance_levels = []

        # Look for local minima (support) and maxima (resistance)
        window = 10
        for i in range(window, len(closes) - window):
            # Support: local minimum
            if lows[i] == min(lows[i-window:i+window+1]):
                support_levels.append(lows[i])

            # Resistance: local maximum
            if highs[i] == max(highs[i-window:i+window+1]):
                resistance_levels.append(highs[i])

        # Cluster similar levels (within 2%)
        def cluster_levels(levels, tolerance=0.02):
            if not levels:
                return []
            levels = sorted(levels)
            clustered = []
            current_cluster = [levels[0]]

            for level in levels[1:]:
                if abs(level - current_cluster[0]) / current_cluster[0] <= tolerance:
                    current_cluster.append(level)
                else:
                    clustered.append(np.mean(current_cluster))
                    current_cluster = [level]
            clustered.append(np.mean(current_cluster))
            return clustered

        self.key_levels['support'] = cluster_levels(support_levels)
        self.key_levels['resistance'] = cluster_levels(resistance_levels)

        # Current price zone
        current_price = closes[-1]
        self.key_levels['current_price'] = current_price

        # Find nearest support/resistance
        supports_below = [s for s in self.key_levels['support'] if s < current_price]
        resistances_above = [r for r in self.key_levels['resistance'] if r > current_price]

        self.key_levels['nearest_support'] = max(supports_below) if supports_below else min(self.key_levels['support'])
        self.key_levels['nearest_resistance'] = min(resistances_above) if resistances_above else max(self.key_levels['resistance'])

    def calculate_bollinger_bands(self, window=20, num_std=2):
        """Calculate Bollinger Bands"""
        sma = self.data['Close'].rolling(window=window).mean()
        std = self.data['Close'].rolling(window=window).std()

        self.key_levels['bb_upper'] = sma + (std * num_std)
        self.key_levels['bb_middle'] = sma
        self.key_levels['bb_lower'] = sma - (std * num_std)

        # Current BB position
        current_price = self.data['Close'].iloc[-1]
        current_upper = self.key_levels['bb_upper'].iloc[-1]
        current_lower = self.key_levels['bb_lower'].iloc[-1]
        self.key_levels['bb_middle'].iloc[-1]

        self.key_levels['bb_position'] = (current_price - current_lower) / (current_upper - current_lower)

    def calculate_moving_averages(self):
        """Calculate key moving averages"""
        self.key_levels['sma_20'] = self.data['Close'].rolling(window=20).mean()
        self.key_levels['sma_50'] = self.data['Close'].rolling(window=50).mean()
        self.key_levels['sma_200'] = self.data['Close'].rolling(window=200).mean()

        # EMA for faster response
        self.key_levels['ema_9'] = self.data['Close'].ewm(span=9, adjust=False).mean()
        self.key_levels['ema_21'] = self.data['Close'].ewm(span=21, adjust=False).mean()

    def calculate_fibonacci_levels(self):
        """Calculate Fibonacci retracement levels"""
        high = self.data['High'].max()
        low = self.data['Low'].min()
        diff = high - low

        fib_levels = {
            'fib_0': high,
            'fib_236': high - 0.236 * diff,
            'fib_382': high - 0.382 * diff,
            'fib_500': high - 0.500 * diff,
            'fib_618': high - 0.618 * diff,
            'fib_786': high - 0.786 * diff,
            'fib_100': low
        }

        self.key_levels.update(fib_levels)

    def calculate_rsi(self, window=14):
        """Calculate RSI"""
        delta = self.data['Close'].diff()
        gain = (delta.where(delta > 0, 0)).rolling(window=window).mean()
        loss = (-delta.where(delta < 0, 0)).rolling(window=window).mean()
        rs = gain / loss
        rsi = 100 - (100 / (1 + rs))

        self.key_levels['rsi'] = rsi
        self.key_levels['rsi_current'] = rsi.iloc[-1]

    def calculate_volume_profile(self):
        """Calculate volume profile levels"""
        # Price bins
        self.data['High'].max() - self.data['Low'].min()
        num_bins = 50
        bins = np.linspace(self.data['Low'].min(), self.data['High'].max(), num_bins)

        # Aggregate volume by price level
        volume_profile = np.zeros(num_bins - 1)

        for i in range(len(self.data)):
            low = self.data['Low'].iloc[i]
            high = self.data['High'].iloc[i]
            volume = self.data['Volume'].iloc[i]

            # Distribute volume across price range
            for j in range(len(bins) - 1):
                if bins[j] <= high and bins[j+1] >= low:
                    volume_profile[j] += volume

        # Find Point of Control (POC) - price with highest volume
        poc_idx = np.argmax(volume_profile)
        poc_price = (bins[poc_idx] + bins[poc_idx + 1]) / 2

        self.key_levels['poc'] = poc_price
        self.key_levels['volume_profile_bins'] = bins
        self.key_levels['volume_profile'] = volume_profile

    def generate_chart(self, save_path=None):
        """Generate comprehensive chart with all key levels"""
        fig, (ax1, ax2, ax3) = plt.subplots(3, 1, figsize=(16, 12),
                                             gridspec_kw={'height_ratios': [3, 1, 1]})

        # Main price chart
        dates = self.data.index

        # Candlestick representation with lines
        ax1.plot(dates, self.data['Close'], color='white', linewidth=1.5, label='Close', zorder=10)
        ax1.fill_between(dates, self.data['Low'], self.data['High'], alpha=0.3, color='gray', label='High-Low Range')

        # Moving averages
        ax1.plot(dates, self.key_levels['sma_20'], color='#FF6B6B', linewidth=1.5,
                label='SMA 20', linestyle='--', alpha=0.8)
        ax1.plot(dates, self.key_levels['sma_50'], color='#4ECDC4', linewidth=1.5,
                label='SMA 50', linestyle='--', alpha=0.8)
        if len(self.data) >= 200:
            ax1.plot(dates, self.key_levels['sma_200'], color='#FFE66D', linewidth=2,
                    label='SMA 200', linestyle='-', alpha=0.9)

        # EMAs
        ax1.plot(dates, self.key_levels['ema_9'], color='#95E1D3', linewidth=1,
                label='EMA 9', linestyle=':', alpha=0.7)
        ax1.plot(dates, self.key_levels['ema_21'], color='#F38181', linewidth=1,
                label='EMA 21', linestyle=':', alpha=0.7)

        # Bollinger Bands
        ax1.plot(dates, self.key_levels['bb_upper'], color='#AA96DA', linewidth=1,
                linestyle='-.', alpha=0.7, label='BB Upper')
        ax1.plot(dates, self.key_levels['bb_middle'], color='#FCBAD3', linewidth=1,
                linestyle='-.', alpha=0.7, label='BB Middle')
        ax1.plot(dates, self.key_levels['bb_lower'], color='#AA96DA', linewidth=1,
                linestyle='-.', alpha=0.7, label='BB Lower')
        ax1.fill_between(dates, self.key_levels['bb_upper'], self.key_levels['bb_lower'],
                         alpha=0.1, color='purple')

        # Support and Resistance levels
        for support in self.key_levels['support']:
            ax1.axhline(y=support, color='#00FF00', linewidth=1.5, linestyle='-',
                       alpha=0.6, label='Support' if support == self.key_levels['support'][0] else '')

        for resistance in self.key_levels['resistance']:
            ax1.axhline(y=resistance, color='#FF0000', linewidth=1.5, linestyle='-',
                       alpha=0.6, label='Resistance' if resistance == self.key_levels['resistance'][0] else '')

        # Fibonacci levels
        for key, value in self.key_levels.items():
            if key.startswith('fib_'):
                level_name = key.split('_')[1]
                ax1.axhline(y=value, color='#FFD700', linewidth=0.8, linestyle=':',
                           alpha=0.4)
                ax1.text(dates[-1], value, f' Fib {level_name}',
                        fontsize=8, color='#FFD700', alpha=0.7)

        # Point of Control
        ax1.axhline(y=self.key_levels['poc'], color='#FF00FF', linewidth=2,
                   linestyle='--', alpha=0.7, label='POC (Volume)')

        # Current price zone
        current_price = self.key_levels['current_price']
        nearest_support = self.key_levels['nearest_support']
        nearest_resistance = self.key_levels['nearest_resistance']

        # Highlight trading zone
        ax1.axhspan(nearest_support, nearest_resistance, alpha=0.1, color='yellow')

        # Labels
        ax1.set_title(f'{self.symbol} - Key Technical Levels Analysis', fontsize=16, fontweight='bold')
        ax1.set_ylabel('Price ($)', fontsize=12)
        ax1.legend(loc='upper left', fontsize=8, ncol=2)
        ax1.grid(True, alpha=0.3)

        # Add text box with key info
        info_text = f"Current: ${current_price:.2f}\n"
        info_text += f"Support: ${nearest_support:.2f}\n"
        info_text += f"Resistance: ${nearest_resistance:.2f}\n"
        info_text += f"BB Position: {self.key_levels['bb_position']:.2%}\n"
        info_text += f"RSI: {self.key_levels['rsi_current']:.1f}"

        ax1.text(0.02, 0.98, info_text, transform=ax1.transAxes,
                fontsize=10, verticalalignment='top',
                bbox={"boxstyle": 'round', "facecolor": 'black', "alpha": 0.7},
                color='white', fontweight='bold')

        # Volume chart
        colors = ['green' if self.data['Close'].iloc[i] >= self.data['Open'].iloc[i]
                 else 'red' for i in range(len(self.data))]
        ax2.bar(dates, self.data['Volume'], color=colors, alpha=0.6, width=1)
        ax2.set_ylabel('Volume', fontsize=12)
        ax2.set_title('Volume Analysis', fontsize=12)
        ax2.grid(True, alpha=0.3)

        # Add volume MA
        vol_ma = self.data['Volume'].rolling(window=20).mean()
        ax2.plot(dates, vol_ma, color='orange', linewidth=2, label='Vol MA 20')
        ax2.legend(loc='upper left', fontsize=8)

        # RSI chart
        ax3.plot(dates, self.key_levels['rsi'], color='purple', linewidth=1.5, label='RSI (14)')
        ax3.axhline(y=70, color='red', linestyle='--', linewidth=1, alpha=0.7, label='Overbought (70)')
        ax3.axhline(y=30, color='green', linestyle='--', linewidth=1, alpha=0.7, label='Oversold (30)')
        ax3.axhline(y=50, color='gray', linestyle=':', linewidth=0.5, alpha=0.5)
        ax3.fill_between(dates, 30, 70, alpha=0.1, color='gray')
        ax3.set_ylabel('RSI', fontsize=12)
        ax3.set_xlabel('Date', fontsize=12)
        ax3.set_title('Relative Strength Index', fontsize=12)
        ax3.set_ylim(0, 100)
        ax3.legend(loc='upper left', fontsize=8)
        ax3.grid(True, alpha=0.3)

        # Format dates
        ax1.xaxis.set_major_formatter(mdates.DateFormatter('%m/%d'))
        ax2.xaxis.set_major_formatter(mdates.DateFormatter('%m/%d'))
        ax3.xaxis.set_major_formatter(mdates.DateFormatter('%m/%d'))

        plt.tight_layout()

        if save_path:
            plt.savefig(save_path, dpi=300, bbox_inches='tight', facecolor='white')
            print(f"Chart saved to {save_path}")

        return fig, (ax1, ax2, ax3)

    def analyze_all(self):
        """Run all calculations"""
        self.fetch_data()
        self.calculate_support_resistance()
        self.calculate_bollinger_bands()
        self.calculate_moving_averages()
        self.calculate_fibonacci_levels()
        self.calculate_rsi()
        self.calculate_volume_profile()

        return self.key_levels

    def print_summary(self):
        """Print summary of key levels"""
        current = self.key_levels['current_price']

        print(f"\n{'='*80}")
        print(f"{self.symbol} - KEY LEVELS ANALYSIS".center(80))
        print(f"{'='*80}\n")

        print(f"CURRENT PRICE: ${current:.2f}")
        print("\nNEAREST LEVELS:")
        print(f"  Support:    ${self.key_levels['nearest_support']:.2f} ({((current - self.key_levels['nearest_support'])/current*100):.2f}% below)")
        print(f"  Resistance: ${self.key_levels['nearest_resistance']:.2f} ({((self.key_levels['nearest_resistance'] - current)/current*100):.2f}% above)")

        print("\nALL SUPPORT LEVELS:")
        for s in sorted(self.key_levels['support'], reverse=True):
            marker = "← NEAREST" if abs(s - self.key_levels['nearest_support']) < 0.01 else ""
            print(f"  ${s:.2f} {marker}")

        print("\nALL RESISTANCE LEVELS:")
        for r in sorted(self.key_levels['resistance']):
            marker = "← NEAREST" if abs(r - self.key_levels['nearest_resistance']) < 0.01 else ""
            print(f"  ${r:.2f} {marker}")

        print("\nMOVING AVERAGES:")
        print(f"  SMA 20:  ${self.key_levels['sma_20'].iloc[-1]:.2f}")
        print(f"  SMA 50:  ${self.key_levels['sma_50'].iloc[-1]:.2f}")
        if len(self.data) >= 200:
            print(f"  SMA 200: ${self.key_levels['sma_200'].iloc[-1]:.2f}")
        print(f"  EMA 9:   ${self.key_levels['ema_9'].iloc[-1]:.2f}")
        print(f"  EMA 21:  ${self.key_levels['ema_21'].iloc[-1]:.2f}")

        print("\nBOLLINGER BANDS:")
        print(f"  Upper:  ${self.key_levels['bb_upper'].iloc[-1]:.2f}")
        print(f"  Middle: ${self.key_levels['bb_middle'].iloc[-1]:.2f}")
        print(f"  Lower:  ${self.key_levels['bb_lower'].iloc[-1]:.2f}")
        print(f"  Position: {self.key_levels['bb_position']:.2%} (0%=lower, 100%=upper)")

        print("\nFIBONACCI RETRACEMENTS:")
        for key in ['fib_0', 'fib_236', 'fib_382', 'fib_500', 'fib_618', 'fib_786', 'fib_100']:
            level_name = key.split('_')[1]
            print(f"  {level_name}: ${self.key_levels[key]:.2f}")

        print("\nTECHNICAL INDICATORS:")
        print(f"  RSI (14): {self.key_levels['rsi_current']:.1f}", end="")
        if self.key_levels['rsi_current'] > 70:
            print(" ⚠️ OVERBOUGHT")
        elif self.key_levels['rsi_current'] < 30:
            print(" ⚠️ OVERSOLD")
        else:
            print(" ✓ NEUTRAL")

        print("\nVOLUME ANALYSIS:")
        print(f"  POC (Point of Control): ${self.key_levels['poc']:.2f}")

        print(f"\n{'='*80}\n")


def main():
    """Generate charts for all bot watchlists"""
    import sys

    # All symbols from all bots
    all_symbols = [
        # Trend Rider
        "SPY", "QQQ", "AAPL", "MSFT", "NVDA", "GOOGL", "META", "AMZN", "TSLA", "AMD",
        # Mean Reversion
        "IWM", "DIA", "VOO", "JPM", "BAC", "WFC", "GS", "MS",
        # Breakout Scalper
        "TLT", "GLD", "SLV", "XLE", "XLF", "XLK", "XLV", "XLI",
        # Pairs Trader
        "KO", "PEP", "WMT", "TGT", "PFE", "JNJ", "CVX", "XOM",
        # Volatility Momentum
        "VXX", "UVXY", "SPXU", "TQQQ", "SQQQ", "UPRO", "TMF", "TNA",
        # Dividend Defensive
        "VZ", "T", "PM", "MO", "XEL", "DUK", "SO", "D",
        # Crypto
        "BTC-USD", "ETH-USD", "LTC-USD"
    ]

    # Get unique symbols
    symbols = sorted(set(all_symbols))

    # Create output directory
    output_dir = "data/charts"
    os.makedirs(output_dir, exist_ok=True)

    # Process command-line argument for specific symbol
    if len(sys.argv) > 1:
        symbols = [sys.argv[1].upper()]

    print(f"\n{'='*80}")
    print("KEY LEVELS CHART GENERATOR".center(80))
    print(f"Analyzing {len(symbols)} symbols".center(80))
    print(f"{'='*80}\n")

    for i, symbol in enumerate(symbols, 1):
        try:
            print(f"\n[{i}/{len(symbols)}] Processing {symbol}...")

            chart = KeyLevelsChart(symbol, period="3mo", interval="1d")
            chart.analyze_all()

            # Print summary
            chart.print_summary()

            # Generate and save chart
            save_path = f"{output_dir}/{symbol}_key_levels.png"
            chart.generate_chart(save_path=save_path)

            print(f"✓ Completed {symbol}")

        except Exception as e:
            print(f"✗ Error processing {symbol}: {str(e)}")
            continue

    print(f"\n{'='*80}")
    print("Chart generation complete!".center(80))
    print(f"Charts saved to {output_dir}/".center(80))
    print(f"{'='*80}\n")


if __name__ == "__main__":
    main()
