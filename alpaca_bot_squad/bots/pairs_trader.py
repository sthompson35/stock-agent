"""
Pairs Trader Bot
Market-neutral pairs trading with correlation analysis
"""

from datetime import datetime

import yfinance as yf


class PairsTrader:
    """Statistical arbitrage via pairs trading"""

    def __init__(self, client):
        self.client = client
        self.name = "Pairs Trader"
        self.pairs = [
            ("KO", "PEP"),      # Coke vs Pepsi
            ("WMT", "TGT"),     # Walmart vs Target
            ("JPM", "BAC"),     # JPMorgan vs BofA
            ("T", "VZ"),        # AT&T vs Verizon
            ("XOM", "CVX"),     # Exxon vs Chevron
            ("PG", "CL"),       # P&G vs Colgate
            ("DIS", "CMCSA"),   # Disney vs Comcast
        ]
        self.stats = {'trades': 0, 'win_rate': 0.0, 'pnl': 0.0}

    def scan(self, capital):
        """Scan for pairs trading opportunities"""
        signals = []

        for stock1, stock2 in self.pairs:
            try:
                ticker1 = yf.Ticker(stock1)
                ticker2 = yf.Ticker(stock2)

                data1 = ticker1.history(period="90d")
                data2 = ticker2.history(period="90d")

                if len(data1) < 60 or len(data2) < 60:
                    continue

                # Align data
                prices1 = data1['Close']
                prices2 = data2['Close']

                # Calculate spread
                ratio = prices1 / prices2
                ratio_mean = ratio.rolling(window=60).mean().iloc[-1]
                ratio_std = ratio.rolling(window=60).std().iloc[-1]
                current_ratio = ratio.iloc[-1]

                z_score = (current_ratio - ratio_mean) / ratio_std

                # Correlation check
                correlation = prices1.tail(60).corr(prices2.tail(60))

                if correlation > 0.7:  # Strong correlation required
                    # Divergence detected
                    if z_score > 2.0:  # Ratio too high - short stock1, long stock2
                        signals.append({
                            'pair': f"{stock1}/{stock2}",
                            'action': 'HEDGE',
                            'leg1': {'symbol': stock1, 'action': 'SELL', 'price': prices1.iloc[-1]},
                            'leg2': {'symbol': stock2, 'action': 'BUY', 'price': prices2.iloc[-1]},
                            'z_score': z_score,
                            'correlation': correlation,
                            'confidence': min(0.80, abs(z_score) * 0.2),
                            'timestamp': datetime.now()
                        })

                    elif z_score < -2.0:  # Ratio too low - long stock1, short stock2
                        signals.append({
                            'pair': f"{stock1}/{stock2}",
                            'action': 'HEDGE',
                            'leg1': {'symbol': stock1, 'action': 'BUY', 'price': prices1.iloc[-1]},
                            'leg2': {'symbol': stock2, 'action': 'SELL', 'price': prices2.iloc[-1]},
                            'z_score': z_score,
                            'correlation': correlation,
                            'confidence': min(0.80, abs(z_score) * 0.2),
                            'timestamp': datetime.now()
                        })

            except Exception:
                continue

        # Sort by abs z-score
        signals.sort(key=lambda x: abs(x['z_score']), reverse=True)
        return signals[:4]  # Top 4 pair opportunities

    def get_stats(self):
        """Return performance stats"""
        return self.stats
