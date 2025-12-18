"""
Breakout Scalper Bot
Advanced breakout trading with multi-level volume confirmation
- Volume-confirmed resistance breakouts
- Price level confirmation (consolidation breakouts)
- Relative volume analysis
- Multi-timeframe confirmation
"""

from datetime import datetime

import yfinance as yf


class BreakoutScalper:
    """Enhanced breakout scalping with volume confirmation"""

    def __init__(self, client):
        self.client = client
        self.name = "Breakout Scalper"
        self.watchlist = [
            "NVDA", "AMD", "TSLA", "COIN", "MSTR",
            "PLTR", "HOOD", "RBLX", "SMCI", "RIOT",
            "AVGO", "ARM", "SQ", "SOFI", "MARA"
        ]
        self.stats = {'trades': 0, 'win_rate': 0.0, 'pnl': 0.0}

    def scan(self, capital):
        """Scan for high-probability volume-confirmed breakouts"""
        signals = []

        for symbol in self.watchlist:
            try:
                ticker = yf.Ticker(symbol)
                data = ticker.history(period="60d")

                if len(data) < 30:
                    continue

                current_price = data['Close'].iloc[-1]
                current_volume = data['Volume'].iloc[-1]

                # Multi-timeframe resistance levels
                high_10 = data['High'].tail(10).max()
                high_20 = data['High'].rolling(window=20).max().iloc[-2]  # Exclude today
                high_50 = data['High'].tail(50).max() if len(data) >= 50 else high_20

                # Advanced volume analysis
                volume_avg = data['Volume'].rolling(window=20).mean().iloc[-1]
                vol_5 = data['Volume'].tail(5).mean()
                vol_20 = data['Volume'].tail(20).mean()

                # Relative volume ratios
                rel_vol_current = current_volume / volume_avg if volume_avg > 0 else 1
                rel_vol_5 = vol_5 / vol_20 if vol_20 > 0 else 1

                # Momentum indicators
                mom_5d = ((current_price / data['Close'].iloc[-5]) - 1) * 100 if len(data) >= 5 else 0
                sma_20 = data['Close'].rolling(window=20).mean().iloc[-1]

                # Consolidation detection
                recent_range = (data['High'].tail(5).max() - data['Low'].tail(5).min())
                older_range = (data['High'].tail(20).max() - data['Low'].tail(20).min())
                consolidation_ratio = recent_range / older_range if older_range > 0 else 1

                # === LEVEL 1: STRONG VOLUME BREAKOUT ===
                # Exceptional volume + clear breakout above 20-day resistance
                if (current_price > high_20 and  # Breaking 20-day high
                    rel_vol_current >= 2.0 and  # 2x volume surge
                    current_volume > volume_avg * 1.8):  # 1.8x average

                    breakout_pct = ((current_price - high_20) / high_20) * 100
                    volume_surge = current_volume / volume_avg

                    # Strong breakout criteria
                    if breakout_pct > 1.0 and volume_surge > 2.0:
                        volume_score = min(3.0, volume_surge)
                        confidence = min(0.92,
                                       (breakout_pct * 0.05 + volume_score * 0.15 + 0.30))

                        signals.append({
                            'symbol': symbol,
                            'action': 'BUY',
                            'strategy': 'STRONG_BREAKOUT',
                            'price': current_price,
                            'breakout_level': high_20,
                            'breakout_pct': breakout_pct,
                            'volume_surge': volume_surge,
                            'momentum_5d': mom_5d,
                            'confidence': confidence,
                            'stop_loss': high_20 * 0.98,  # 2% below breakout
                            'take_profit': current_price * 1.06,  # 6% target
                            'timestamp': datetime.now()
                        })

                # === LEVEL 2: CONSOLIDATION BREAKOUT ===
                # Price compression + volume pickup
                elif (current_price >= high_10 * 0.999 and  # Breaking 10-day high
                      consolidation_ratio < 0.5 and  # Price compressing
                      rel_vol_current >= 1.5 and  # Volume increasing
                      current_price > sma_20):  # Above support

                    compression_score = (0.5 - consolidation_ratio) * 2
                    confidence = min(0.86,
                                   (compression_score * 0.25 + rel_vol_current * 0.12 + 0.35))

                    signals.append({
                        'symbol': symbol,
                        'action': 'BUY',
                        'strategy': 'CONSOLIDATION_BREAKOUT',
                        'price': current_price,
                        'breakout_level': high_10,
                        'consolidation_ratio': consolidation_ratio,
                        'volume_surge': rel_vol_current,
                        'confidence': confidence,
                        'stop_loss': sma_20 * 0.97,  # 3% below MA
                        'take_profit': current_price * 1.08,  # 8% target
                        'timestamp': datetime.now()
                    })

                # === LEVEL 3: RESISTANCE BREAKOUT ===
                # Major resistance level with building volume
                elif (current_price >= high_50 * 0.995 and  # Near 50-day high
                      rel_vol_5 >= 1.3 and  # Volume trending up
                      mom_5d > 1.5):  # Momentum building

                    resistance_strength = ((high_50 - high_20) / high_20) * 100 if high_50 > high_20 else 0

                    if resistance_strength < 3:  # Tight resistance
                        confidence = min(0.84, (rel_vol_5 * 0.25 + 0.45))

                        signals.append({
                            'symbol': symbol,
                            'action': 'BUY',
                            'strategy': 'RESISTANCE_BREAKOUT',
                            'price': current_price,
                            'breakout_level': high_50,
                            'volume_trend': rel_vol_5,
                            'momentum_5d': mom_5d,
                            'confidence': confidence,
                            'stop_loss': high_20 * 0.97,  # 3% below recent high
                            'take_profit': current_price * 1.07,  # 7% target
                            'timestamp': datetime.now()
                        })

            except Exception:
                continue

        # Sort by confidence and volume
        signals.sort(key=lambda x: (x.get('confidence', 0), x.get('volume_surge', 0)),
                    reverse=True)
        return signals[:6]  # Top 6 breakout setups

    def get_stats(self):
        """Return performance stats"""
        return self.stats
