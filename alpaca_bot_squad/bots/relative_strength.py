"""
Relative Strength Bot
Buys stocks with strong relative strength vs market and sector
Implements RS and RSM (Relative Strength Momentum) strategies
"""

from datetime import datetime

import yfinance as yf


class RelativeStrength:
    """Relative strength strategy - outperformance vs market/sector"""

    def __init__(self, client):
        self.client = client
        self.name = "Relative Strength"

        # Focus on liquid stocks across sectors
        self.watchlist = [
            # Tech
            "AAPL", "MSFT", "NVDA", "GOOGL", "META", "AVGO", "AMD", "QCOM",
            # Growth
            "TSLA", "AMZN", "NFLX", "CRM", "SHOP", "SQ", "SNOW", "DDOG",
            # Finance
            "JPM", "BAC", "GS", "MS", "V", "MA", "BLK", "SCHW",
            # Healthcare
            "UNH", "LLY", "JNJ", "ABBV", "MRK", "TMO", "DHR", "ISRG",
            # Consumer
            "HD", "NKE", "SBUX", "MCD", "TGT", "LOW", "COST", "WMT"
        ]

        self.stats = {'trades': 0, 'win_rate': 0.0, 'pnl': 0.0}

    def calculate_rs_rating(self, stock_data, market_data, timeframes=[5, 20, 60, 120]):
        """
        Calculate RS Rating (0-100) like IBD's RS Rating
        Compares stock performance vs market over multiple timeframes
        """
        rs_scores = []

        for period in timeframes:
            if len(stock_data) >= period and len(market_data) >= period:
                # Stock return
                stock_return = ((stock_data['Close'].iloc[-1] /
                               stock_data['Close'].iloc[-period]) - 1) * 100

                # Market return
                market_return = ((market_data['Close'].iloc[-1] /
                                market_data['Close'].iloc[-period]) - 1) * 100

                # Relative performance
                relative_perf = stock_return - market_return
                rs_scores.append(relative_perf)

        if not rs_scores:
            return 0

        # Weighted average (more weight on recent performance)
        weights = [0.4, 0.3, 0.2, 0.1][:len(rs_scores)]
        weighted_rs = sum(s * w for s, w in zip(rs_scores, weights))

        # Normalize to 0-100 scale (assume -50 to +50 range)
        rs_rating = max(0, min(100, ((weighted_rs + 50) / 100) * 100))

        return rs_rating

    def calculate_price_strength(self, data):
        """Calculate price strength indicator"""
        if len(data) < 50:
            return 0

        current_price = data['Close'].iloc[-1]

        # Distance from 52-week high
        high_52w = data['High'].tail(252).max() if len(data) >= 252 else data['High'].max()
        pct_from_high = ((current_price / high_52w) - 1) * 100

        # Above key moving averages
        sma_10 = data['Close'].rolling(window=10).mean().iloc[-1]
        sma_20 = data['Close'].rolling(window=20).mean().iloc[-1]
        sma_50 = data['Close'].rolling(window=50).mean().iloc[-1]

        # Alignment bonus
        alignment_score = 0
        if current_price > sma_10 > sma_20 > sma_50:
            alignment_score = 100
        elif current_price > sma_20 > sma_50:
            alignment_score = 70
        elif current_price > sma_50:
            alignment_score = 40

        # Price momentum
        returns_20d = ((current_price / data['Close'].iloc[-20]) - 1) * 100

        # Composite strength
        price_strength = (
            pct_from_high * 0.2 +
            alignment_score * 0.4 +
            returns_20d * 0.4
        )

        return price_strength

    def scan(self, capital):
        """Scan for relative strength opportunities"""
        signals = []

        # Get market benchmark (SPY)
        try:
            spy = yf.Ticker("SPY")
            spy_data = spy.history(period="1y")
        except:
            print("Warning: Could not fetch SPY data")
            spy_data = None
            return signals

        # Get sector benchmarks
        sector_etfs = {
            'XLK': 'Tech',
            'XLF': 'Finance',
            'XLV': 'Healthcare',
            'XLY': 'Consumer',
            'XLE': 'Energy'
        }

        sector_data = {}
        for etf in sector_etfs:
            try:
                ticker = yf.Ticker(etf)
                sector_data[etf] = ticker.history(period="1y")
            except:
                continue

        # Scan all stocks
        for symbol in self.watchlist:
            try:
                ticker = yf.Ticker(symbol)
                data = ticker.history(period="1y")

                if len(data) < 60:
                    continue

                current_price = data['Close'].iloc[-1]

                # Calculate RS Rating vs market
                rs_rating = self.calculate_rs_rating(data, spy_data)

                # Calculate price strength
                price_strength = self.calculate_price_strength(data)

                # Volume analysis
                vol_20 = data['Volume'].tail(20).mean()
                vol_50 = data['Volume'].tail(50).mean()
                volume_trend = ((vol_20 / vol_50) - 1) * 100 if vol_50 > 0 else 0

                # RSI for overbought check
                delta = data['Close'].diff()
                gain = (delta.where(delta > 0, 0)).rolling(window=14).mean()
                loss = (-delta.where(delta < 0, 0)).rolling(window=14).mean()
                rs = gain / loss
                rsi = 100 - (100 / (1 + rs))
                current_rsi = rsi.iloc[-1]

                # Moving averages
                sma_20 = data['Close'].rolling(window=20).mean().iloc[-1]
                data['Close'].rolling(window=50).mean().iloc[-1]

                # High RS rating stocks that aren't overbought
                if (rs_rating >= 75 and  # Strong relative strength
                    price_strength > 50 and  # Strong price action
                    current_price > sma_20 and  # Above 20-day MA
                    current_rsi < 75):  # Not extremely overbought

                    confidence = min(0.92,
                                   rs_rating / 100 * 0.5 +
                                   price_strength / 100 * 0.3 +
                                   (volume_trend / 50) * 0.2)

                    signals.append({
                        'symbol': symbol,
                        'action': 'BUY',
                        'price': current_price,
                        'rs_rating': rs_rating,
                        'price_strength': price_strength,
                        'rsi': current_rsi,
                        'volume_trend': volume_trend,
                        'confidence': confidence,
                        'stop_loss': sma_20 * 0.97,  # 3% below 20-day MA
                        'take_profit': current_price * 1.15,  # 15% target
                        'timestamp': datetime.now()
                    })

            except Exception:
                continue

        # Sort by RS rating
        signals.sort(key=lambda x: x['rs_rating'], reverse=True)
        return signals[:7]  # Top 7 RS leaders

    def get_stats(self):
        """Return performance stats"""
        return self.stats
