"""
Momentum Rotation Bot
Rotates capital into strongest performing stocks/sectors
Implements sector rotation and relative strength momentum
"""

from datetime import datetime

import numpy as np
import yfinance as yf


class MomentumRotation:
    """Momentum rotation strategy - buy the strongest, sell the weakest"""

    def __init__(self, client):
        self.client = client
        self.name = "Momentum Rotation"

        # Universe: Major stocks across sectors
        self.universe = {
            'Tech': ["AAPL", "MSFT", "NVDA", "GOOGL", "META", "AVGO", "AMD", "CRM"],
            'Finance': ["JPM", "BAC", "WFC", "GS", "MS", "V", "MA", "AXP"],
            'Healthcare': ["UNH", "JNJ", "LLY", "ABBV", "MRK", "TMO", "ABT"],
            'Consumer': ["AMZN", "TSLA", "HD", "MCD", "NKE", "SBUX", "TGT"],
            'Energy': ["XOM", "CVX", "COP", "SLB", "EOG", "MPC", "PSX"],
            'Industrial': ["CAT", "BA", "UNP", "HON", "RTX", "LMT", "GE"],
            'Comm': ["DIS", "CMCSA", "VZ", "T", "NFLX", "TMUS"]
        }

        # Flatten universe
        self.watchlist = [stock for sector in self.universe.values() for stock in sector]
        self.stats = {'trades': 0, 'win_rate': 0.0, 'pnl': 0.0}

    def calculate_momentum_score(self, data, periods=[5, 10, 20, 60]):
        """Calculate multi-period momentum score"""
        if len(data) < max(periods):
            return 0

        scores = []
        current_price = data['Close'].iloc[-1]

        for period in periods:
            if len(data) >= period:
                past_price = data['Close'].iloc[-period]
                return_pct = ((current_price / past_price) - 1) * 100
                scores.append(return_pct)

        # Weighted average (more weight on recent periods)
        weights = [0.4, 0.3, 0.2, 0.1][:len(scores)]
        momentum_score = sum(s * w for s, w in zip(scores, weights))

        return momentum_score

    def calculate_relative_strength(self, stock_data, market_data):
        """Calculate relative strength vs market (SPY)"""
        if len(stock_data) < 60 or len(market_data) < 60:
            return 0

        # 3-month returns
        stock_return = ((stock_data['Close'].iloc[-1] / stock_data['Close'].iloc[-60]) - 1) * 100
        market_return = ((market_data['Close'].iloc[-1] / market_data['Close'].iloc[-60]) - 1) * 100

        # Relative strength = stock return - market return
        rs = stock_return - market_return

        return rs

    def scan(self, capital):
        """Scan for momentum rotation opportunities"""
        signals = []

        # Get market benchmark (SPY)
        try:
            spy = yf.Ticker("SPY")
            spy_data = spy.history(period="6mo")
        except:
            spy_data = None

        # Score all stocks
        stock_scores = []

        for symbol in self.watchlist:
            try:
                ticker = yf.Ticker(symbol)
                data = ticker.history(period="6mo")

                if len(data) < 60:
                    continue

                current_price = data['Close'].iloc[-1]

                # Calculate momentum score
                momentum_score = self.calculate_momentum_score(data)

                # Calculate relative strength vs market
                rs_score = 0
                if spy_data is not None:
                    rs_score = self.calculate_relative_strength(data, spy_data)

                # Volume trend (increasing volume = stronger)
                vol_20 = data['Volume'].tail(20).mean()
                vol_60 = data['Volume'].tail(60).mean()
                volume_trend = ((vol_20 / vol_60) - 1) * 100 if vol_60 > 0 else 0

                # Price above key moving averages
                sma_20 = data['Close'].rolling(window=20).mean().iloc[-1]
                sma_50 = data['Close'].rolling(window=50).mean().iloc[-1]
                ma_score = 0
                if current_price > sma_20 > sma_50:
                    ma_score = 50  # Bonus for aligned MAs
                elif current_price > sma_20:
                    ma_score = 25

                # Composite score
                composite_score = (
                    momentum_score * 0.4 +
                    rs_score * 0.3 +
                    volume_trend * 0.1 +
                    ma_score * 0.2
                )

                stock_scores.append({
                    'symbol': symbol,
                    'composite_score': composite_score,
                    'momentum_score': momentum_score,
                    'rs_score': rs_score,
                    'volume_trend': volume_trend,
                    'price': current_price,
                    'sma_20': sma_20,
                    'sma_50': sma_50
                })

            except Exception:
                continue

        # Sort by composite score
        stock_scores.sort(key=lambda x: x['composite_score'], reverse=True)

        # Top momentum stocks (top 10%)
        top_count = max(5, int(len(stock_scores) * 0.1))
        top_stocks = stock_scores[:top_count]

        # Generate signals for top performers
        for stock in top_stocks:
            if stock['composite_score'] > 10:  # Threshold for entry

                confidence = min(0.90, (stock['composite_score'] / 100) + 0.5)

                signals.append({
                    'symbol': stock['symbol'],
                    'action': 'BUY',
                    'price': stock['price'],
                    'composite_score': stock['composite_score'],
                    'momentum_score': stock['momentum_score'],
                    'rs_score': stock['rs_score'],
                    'confidence': confidence,
                    'stop_loss': stock['sma_20'],  # Stop at 20-day MA
                    'take_profit': stock['price'] * 1.12,  # 12% target
                    'timestamp': datetime.now()
                })

        return signals[:8]  # Top 8 rotation candidates

    def get_sector_rotation(self):
        """Identify strongest rotating sectors"""
        sector_scores = {}

        for sector, stocks in self.universe.items():
            sector_momentum = []

            for symbol in stocks:
                try:
                    ticker = yf.Ticker(symbol)
                    data = ticker.history(period="3mo")

                    if len(data) >= 60:
                        momentum = self.calculate_momentum_score(data)
                        sector_momentum.append(momentum)
                except:
                    continue

            if sector_momentum:
                sector_scores[sector] = np.mean(sector_momentum)

        # Sort sectors by strength
        sorted_sectors = sorted(sector_scores.items(), key=lambda x: x[1], reverse=True)

        return sorted_sectors

    def get_stats(self):
        """Return performance stats"""
        return self.stats
