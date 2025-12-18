"""
Volatility & Event-Driven Bot
Comprehensive volatility and catalyst-driven strategies:
- Earnings Momentum (breakouts after earnings surprises)
- Post-Earnings Drift (PEAD - multi-week continuation)
- Volatility Expansion (breakouts after low volatility)
- News Catalyst Trading (FDA, contracts, mergers, guidance)
- Opening Range Breakout (ORB - first 15-60 min range)
"""

from datetime import datetime

import numpy as np
import pandas as pd
import yfinance as yf


class VolatilityMomentum:
    """Event-driven and volatility expansion strategies"""

    def __init__(self, client):
        self.client = client
        self.name = "Volatility & Events"
        self.watchlist = [
            # High volatility tech
            "TSLA", "NVDA", "AMD", "SMCI", "ARM",
            # Crypto/blockchain
            "COIN", "MSTR", "RIOT", "MARA", "HOOD",
            # High beta growth
            "PLTR", "RBLX", "SOFI", "UPST", "LCID", "RIVN",
            # Biotech (earnings/FDA catalysts)
            "MRNA", "BNTX", "REGN", "VRTX", "GILD",
            # Mega cap (earnings)
            "AAPL", "MSFT", "GOOGL", "META", "AMZN", "NFLX"
        ]
        self.stats = {'trades': 0, 'win_rate': 0.0, 'pnl': 0.0}

    def scan(self, capital):
        """Scan for volatility expansion and event-driven opportunities"""
        signals = []

        for symbol in self.watchlist:
            try:
                ticker = yf.Ticker(symbol)

                # Get multiple timeframes
                data = ticker.history(period="90d", interval="1d")  # Daily
                data_intraday = ticker.history(period="5d", interval="5m")  # For ORB

                if len(data) < 30:
                    continue

                current_price = data['Close'].iloc[-1]
                prev_close = data['Close'].iloc[-2]

                # === CORE VOLATILITY INDICATORS ===

                # Historical Volatility (20-day rolling, annualized)
                returns = np.log(data['Close'] / data['Close'].shift(1))
                volatility = returns.rolling(window=20).std() * np.sqrt(252) * 100
                current_vol = volatility.iloc[-1]
                avg_vol = volatility.iloc[-60:-20].mean() if len(volatility) >= 60 else volatility.mean()
                (volatility.iloc[-20:] < current_vol).sum() / 20 * 100

                # ATR (Average True Range) for stops/targets
                high_low = data['High'] - data['Low']
                high_close = np.abs(data['High'] - data['Close'].shift())
                low_close = np.abs(data['Low'] - data['Close'].shift())
                ranges = pd.concat([high_low, high_close, low_close], axis=1)
                true_range = ranges.max(axis=1)
                atr = true_range.rolling(window=14).mean().iloc[-1]

                # Bollinger Band Width (volatility squeeze indicator)
                sma_20 = data['Close'].rolling(window=20).mean().iloc[-1]
                std_20 = data['Close'].rolling(window=20).std().iloc[-1]
                bb_width = (std_20 * 4 / sma_20) * 100  # (upper - lower) / sma
                bb_width_avg = ((data['Close'].rolling(window=20).std() * 4) /
                               data['Close'].rolling(window=20).mean()).iloc[-60:-20].mean() * 100

                # Price momentum
                price_change_1d = ((current_price / prev_close) - 1) * 100
                price_change_5d = ((current_price / data['Close'].iloc[-6]) - 1) * 100 if len(data) >= 6 else 0
                ((current_price / data['Close'].iloc[-21]) - 1) * 100 if len(data) >= 21 else 0

                # Volume analysis
                volume_avg_20 = data['Volume'].rolling(window=20).mean().iloc[-1]
                current_volume = data['Volume'].iloc[-1]
                volume_ratio = current_volume / volume_avg_20 if volume_avg_20 > 0 else 1

                # === EARNINGS DETECTION ===
                # Proxy: Large gap + volume spike (actual earnings calendar would be better)
                earnings_gap = abs(price_change_1d) > 5.0 and volume_ratio > 2.0
                earnings_direction = 'positive' if price_change_1d > 5.0 else 'negative'

                # Days since potential earnings (large gap)
                days_since_earnings = 0
                for i in range(1, min(30, len(data))):
                    daily_change = ((data['Close'].iloc[-i] / data['Close'].iloc[-i-1]) - 1) * 100
                    if abs(daily_change) > 5.0:
                        days_since_earnings = i
                        break

                # === STRATEGY 1: EARNINGS MOMENTUM ===
                # Buy stocks breaking out after earnings surprises
                if earnings_gap and earnings_direction == 'positive':
                    confidence = min(0.92,
                                   (price_change_1d / 10) * 0.30 +
                                   (volume_ratio / 3) * 0.25 +
                                   0.35)

                    signals.append({
                        'symbol': symbol,
                        'action': 'BUY',
                        'strategy': 'EARNINGS_MOMENTUM',
                        'price': current_price,
                        'earnings_gap': price_change_1d,
                        'volume_ratio': volume_ratio,
                        'confidence': confidence,
                        'stop_loss': current_price - (atr * 2),  # 2 ATR stop
                        'take_profit': current_price + (atr * 4),  # 4 ATR target
                        'timestamp': datetime.now()
                    })

                # === STRATEGY 2: POST-EARNINGS DRIFT (PEAD) ===
                # Ride multi-week continuation after earnings
                if 1 <= days_since_earnings <= 5 and price_change_5d > 3:
                    # Recently had earnings, continuing upward
                    pead_strength = price_change_5d / days_since_earnings  # Drift per day

                    if pead_strength > 0.8:  # At least 0.8% per day drift
                        confidence = min(0.88,
                                       (pead_strength / 2) * 0.35 +
                                       (volume_ratio - 1) * 0.15 +
                                       0.38)

                        signals.append({
                            'symbol': symbol,
                            'action': 'BUY',
                            'strategy': 'POST_EARNINGS_DRIFT',
                            'price': current_price,
                            'days_since_earnings': days_since_earnings,
                            'drift_per_day': pead_strength,
                            'total_drift': price_change_5d,
                            'confidence': confidence,
                            'stop_loss': current_price * 0.97,  # 3% stop
                            'take_profit': current_price * 1.10,  # 10% target
                            'timestamp': datetime.now()
                        })

                # === STRATEGY 3: VOLATILITY EXPANSION ===
                # Trade breakouts after periods of low volatility (squeeze)
                if bb_width < bb_width_avg * 0.7:  # BB width compressed
                    # Volatility squeeze detected
                    if (price_change_1d > 2.0 and  # Breaking out
                        volume_ratio > 1.5 and      # Volume confirmation
                        current_vol > avg_vol * 1.2):  # Volatility expanding

                        expansion_strength = (current_vol / avg_vol - 1) * 100
                        confidence = min(0.90,
                                       expansion_strength * 0.02 +
                                       price_change_1d * 0.08 +
                                       0.40)

                        signals.append({
                            'symbol': symbol,
                            'action': 'BUY',
                            'strategy': 'VOLATILITY_EXPANSION',
                            'price': current_price,
                            'bb_width': bb_width,
                            'vol_expansion': expansion_strength,
                            'price_breakout': price_change_1d,
                            'confidence': confidence,
                            'stop_loss': current_price - (atr * 1.5),  # 1.5 ATR stop
                            'take_profit': current_price + (atr * 3.5),  # 3.5 ATR target
                            'timestamp': datetime.now()
                        })

                # === STRATEGY 4: NEWS CATALYST TRADING ===
                # Proxy: Unusual volume + large price move (real news API would be better)
                # Look for FDA approvals, contracts, M&A, guidance changes
                if (volume_ratio > 3.0 and  # Exceptional volume
                    abs(price_change_1d) > 3.0):  # Significant price move

                    # Determine catalyst type by magnitude
                    if volume_ratio > 5.0 and abs(price_change_1d) > 10:
                        catalyst_type = 'MAJOR_NEWS'  # FDA, M&A
                    elif volume_ratio > 4.0:
                        catalyst_type = 'CONTRACT_WIN'
                    else:
                        catalyst_type = 'GUIDANCE_CHANGE'

                    if price_change_1d > 3.0:  # Positive catalyst
                        confidence = min(0.87,
                                       (volume_ratio / 5) * 0.30 +
                                       (price_change_1d / 10) * 0.25 +
                                       0.32)

                        signals.append({
                            'symbol': symbol,
                            'action': 'BUY',
                            'strategy': 'NEWS_CATALYST',
                            'price': current_price,
                            'catalyst_type': catalyst_type,
                            'volume_surge': volume_ratio,
                            'price_move': price_change_1d,
                            'confidence': confidence,
                            'stop_loss': current_price * 0.96,  # 4% stop
                            'take_profit': current_price * 1.12,  # 12% target
                            'timestamp': datetime.now()
                        })

                # === STRATEGY 5: OPENING RANGE BREAKOUT (ORB) ===
                # Trade break of first 15-60 minute range
                if len(data_intraday) >= 12:  # Need at least 1 hour of data
                    # Get today's data (last ~78 bars = 1 day at 5-min intervals)
                    today_data = data_intraday.tail(78)

                    if len(today_data) >= 12:  # At least 1 hour
                        # Opening range: first 60 minutes (12 bars of 5-min)
                        opening_range = today_data.head(12)
                        or_high = opening_range['High'].max()
                        or_low = opening_range['Low'].min()
                        or_range_pct = ((or_high - or_low) / or_low) * 100

                        # Current price vs opening range
                        if current_price > or_high * 1.002:  # Breaking above OR
                            # ORB long setup
                            breakout_pct = ((current_price - or_high) / or_high) * 100

                            if volume_ratio > 1.2 and or_range_pct > 0.5:  # Valid range
                                confidence = min(0.86,
                                               breakout_pct * 0.20 +
                                               volume_ratio * 0.15 +
                                               (or_range_pct / 2) * 0.10 +
                                               0.40)

                                signals.append({
                                    'symbol': symbol,
                                    'action': 'BUY',
                                    'strategy': 'OPENING_RANGE_BREAKOUT',
                                    'price': current_price,
                                    'or_high': or_high,
                                    'or_low': or_low,
                                    'or_range_pct': or_range_pct,
                                    'breakout_pct': breakout_pct,
                                    'confidence': confidence,
                                    'stop_loss': or_low * 0.998,  # Just below OR low
                                    'take_profit': current_price + (or_high - or_low) * 2,  # 2x range
                                    'timestamp': datetime.now()
                                })

                        elif current_price < or_low * 0.998:  # Breaking below OR
                            # ORB short setup (could be exit signal)
                            signals.append({
                                'symbol': symbol,
                                'action': 'SELL',
                                'strategy': 'ORB_BREAKDOWN',
                                'price': current_price,
                                'or_low': or_low,
                                'confidence': 0.75,
                                'timestamp': datetime.now()
                            })

            except Exception:
                continue

        # Sort by confidence and filter buy signals
        buy_signals = [s for s in signals if s['action'] == 'BUY']
        buy_signals.sort(key=lambda x: x.get('confidence', 0), reverse=True)

        return buy_signals[:8]  # Top 8 event-driven opportunities

    def get_stats(self):
        """Return performance stats"""
        return self.stats


import pandas as pd  # Add missing import
