"""
Dividend Defensive Bot
Accumulates high-dividend quality stocks for income
"""

from datetime import datetime

import yfinance as yf


class DividendDefensive:
    """Conservative dividend income strategy"""

    def __init__(self, client):
        self.client = client
        self.name = "Dividend Defensive"
        self.watchlist = [
            "JEPI", "JEPQ", "SCHD", "VYM", "QYLD",
            "O", "T", "VZ", "KO", "PEP",
            "JNJ", "PG", "MO", "BTI", "ENB"
        ]
        self.stats = {'trades': 0, 'win_rate': 0.0, 'pnl': 0.0}

    def scan(self, capital):
        """Scan for dividend opportunities"""
        signals = []

        for symbol in self.watchlist:
            try:
                ticker = yf.Ticker(symbol)
                info = ticker.info
                data = ticker.history(period="30d")

                if data.empty:
                    continue

                current_price = data['Close'].iloc[-1]
                div_yield = info.get('dividendYield', 0)

                if div_yield and div_yield > 0.03:  # >3% yield
                    # Check if price is reasonable (not too extended)
                    sma_30 = data['Close'].mean()
                    price_vs_avg = (current_price / sma_30 - 1) * 100

                    # Buy on dips or fair value
                    if price_vs_avg < 5:  # Within 5% of 30-day average
                        confidence = min(0.90, div_yield * 10 + (0.05 - price_vs_avg) * 0.02)

                        signals.append({
                            'symbol': symbol,
                            'action': 'BUY',
                            'price': current_price,
                            'div_yield': div_yield * 100,
                            'price_vs_avg': price_vs_avg,
                            'confidence': confidence,
                            'stop_loss': current_price * 0.92,  # 8% stop
                            'take_profit': None,  # Hold for income
                            'timestamp': datetime.now()
                        })

            except Exception:
                continue

        # Sort by dividend yield
        signals.sort(key=lambda x: x['div_yield'], reverse=True)
        return signals[:8]  # Top 8 dividend plays

    def get_stats(self):
        """Return performance stats"""
        return self.stats
