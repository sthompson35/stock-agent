"""
Mean Reversion Bot
Comprehensive statistical mean reversion strategies:
- RSI/Z-Score Mean Reversion
- VWAP Reversion (intraday fade)
- Bollinger Band Reversion
- Gap Fill Strategy
- Support & Resistance Bounce
"""

from datetime import datetime

import yfinance as yf


class MeanReversion:
    """Comprehensive statistical mean reversion strategies"""

    def __init__(self, client):
        self.client = client
        self.name = "Mean Reversion"
        self.watchlist = [
            # Major indices
            "SPY", "QQQ", "IWM", "DIA", "VOO",
            # Large cap tech
            "AAPL", "MSFT", "GOOGL", "AMZN", "META", "NVDA", "TSLA",
            # Finance
            "JPM", "BAC", "WFC", "GS", "MS", "C",
            # Consumer
            "WMT", "HD", "NKE", "MCD", "PEP"
        ]
        self.stats = {'trades': 0, 'win_rate': 0.0, 'pnl': 0.0}

    def scan(self, capital):
        """Scan for mean reversion opportunities across all strategies"""
        signals = []

        for symbol in self.watchlist:
            try:
                ticker = yf.Ticker(symbol)
                # Get more data for comprehensive analysis
                data = ticker.history(period="90d", interval="1d")
                data_intraday = ticker.history(period="5d", interval="5m")  # For VWAP

                if len(data) < 30:
                    continue

                current_price = data['Close'].iloc[-1]
                prev_close = data['Close'].iloc[-2]

                # === CORE INDICATORS ===

                # Bollinger Bands (20-day, 2 std)
                sma_20 = data['Close'].rolling(window=20).mean().iloc[-1]
                std_20 = data['Close'].rolling(window=20).std().iloc[-1]
                upper_band = sma_20 + (2 * std_20)
                lower_band = sma_20 - (2 * std_20)
                bb_position = ((current_price - lower_band) / (upper_band - lower_band)) * 100

                # RSI (14-period)
                delta = data['Close'].diff()
                gain = (delta.where(delta > 0, 0)).rolling(window=14).mean()
                loss = (-delta.where(delta < 0, 0)).rolling(window=14).mean()
                rs = gain / loss
                rsi = 100 - (100 / (1 + rs))
                current_rsi = rsi.iloc[-1]

                # Z-Score (30-day rolling)
                rolling_mean = data['Close'].rolling(window=30).mean().iloc[-1]
                rolling_std = data['Close'].rolling(window=30).std().iloc[-1]
                z_score = (current_price - rolling_mean) / rolling_std if rolling_std > 0 else 0

                # VWAP (intraday - using 5-day 5-min data)
                if len(data_intraday) > 10:
                    vwap = (data_intraday['Close'] * data_intraday['Volume']).sum() / data_intraday['Volume'].sum()
                    vwap_deviation = ((current_price - vwap) / vwap) * 100
                else:
                    vwap = current_price
                    vwap_deviation = 0

                # Gap detection
                gap_percent = ((current_price - prev_close) / prev_close) * 100

                # Support & Resistance (20-day highs/lows)
                support_level = data['Low'].tail(20).min()
                resistance_level = data['High'].tail(20).max()
                dist_from_support = ((current_price - support_level) / support_level) * 100
                dist_from_resistance = ((resistance_level - current_price) / current_price) * 100

                # === STRATEGY 1: RSI/Z-SCORE MEAN REVERSION ===
                if current_rsi < 35 and z_score < -1.0:
                    # Oversold on both RSI and Z-score
                    confidence = min(0.90, (35 - current_rsi) * 0.02 + abs(z_score) * 0.15)

                    signals.append({
                        'symbol': symbol,
                        'action': 'BUY',
                        'strategy': 'RSI_ZSCORE_OVERSOLD',
                        'price': current_price,
                        'rsi': current_rsi,
                        'z_score': z_score,
                        'bb_position': bb_position,
                        'confidence': confidence,
                        'stop_loss': current_price * 0.97,  # 3% stop
                        'take_profit': rolling_mean,  # Target: mean reversion
                        'timestamp': datetime.now()
                    })

                elif current_rsi > 65 and z_score > 1.0:
                    # Overbought - potential short/exit
                    signals.append({
                        'symbol': symbol,
                        'action': 'SELL',
                        'strategy': 'RSI_ZSCORE_OVERBOUGHT',
                        'price': current_price,
                        'rsi': current_rsi,
                        'z_score': z_score,
                        'confidence': 0.75,
                        'timestamp': datetime.now()
                    })

                # === STRATEGY 2: VWAP REVERSION ===
                # Fade price when stretched far from VWAP
                if abs(vwap_deviation) > 1.5:  # More than 1.5% from VWAP
                    if vwap_deviation < -1.8:  # Price below VWAP
                        confidence = min(0.85, abs(vwap_deviation) * 0.15 + 0.50)

                        signals.append({
                            'symbol': symbol,
                            'action': 'BUY',
                            'strategy': 'VWAP_REVERSION',
                            'price': current_price,
                            'vwap': vwap,
                            'vwap_deviation': vwap_deviation,
                            'confidence': confidence,
                            'stop_loss': current_price * 0.98,  # 2% stop
                            'take_profit': vwap,  # Target: VWAP
                            'timestamp': datetime.now()
                        })

                    elif vwap_deviation > 1.8:  # Price above VWAP
                        signals.append({
                            'symbol': symbol,
                            'action': 'SELL',
                            'strategy': 'VWAP_FADE',
                            'price': current_price,
                            'vwap': vwap,
                            'vwap_deviation': vwap_deviation,
                            'confidence': 0.78,
                            'timestamp': datetime.now()
                        })

                # === STRATEGY 3: BOLLINGER BAND REVERSION ===
                # Trade reversals at outer bands
                if current_price < lower_band:
                    # Price below lower band - oversold
                    deviation = ((lower_band - current_price) / sma_20) * 100
                    confidence = min(0.88, deviation * 0.20 + 0.40)

                    signals.append({
                        'symbol': symbol,
                        'action': 'BUY',
                        'strategy': 'BB_LOWER_BOUNCE',
                        'price': current_price,
                        'bb_position': bb_position,
                        'lower_band': lower_band,
                        'target': sma_20,
                        'confidence': confidence,
                        'stop_loss': lower_band * 0.97,  # 3% below lower band
                        'take_profit': sma_20,  # Target: middle band
                        'timestamp': datetime.now()
                    })

                elif current_price > upper_band:
                    # Price above upper band - overbought
                    deviation = ((current_price - upper_band) / sma_20) * 100

                    signals.append({
                        'symbol': symbol,
                        'action': 'SELL',
                        'strategy': 'BB_UPPER_FADE',
                        'price': current_price,
                        'bb_position': bb_position,
                        'upper_band': upper_band,
                        'confidence': 0.80,
                        'timestamp': datetime.now()
                    })

                # === STRATEGY 4: GAP FILL STRATEGY ===
                # Trade stocks that gap expecting partial retrace
                if abs(gap_percent) > 1.5:  # Significant gap (lowered from 2.0)
                    if gap_percent > 2.0:  # Gap up (lowered from 3.0)
                        # Expect partial fill (fade the gap)
                        confidence = min(0.82, (gap_percent / 5) * 0.30 + 0.45)

                        signals.append({
                            'symbol': symbol,
                            'action': 'SELL',
                            'strategy': 'GAP_FILL_FADE',
                            'price': current_price,
                            'gap_percent': gap_percent,
                            'prev_close': prev_close,
                            'target': prev_close + (current_price - prev_close) * 0.5,  # 50% gap fill
                            'confidence': confidence,
                            'timestamp': datetime.now()
                        })

                    elif gap_percent < -2.0:  # Gap down (lowered from -3.0)
                        # Expect bounce/partial fill
                        confidence = min(0.84, (abs(gap_percent) / 5) * 0.30 + 0.45)

                        signals.append({
                            'symbol': symbol,
                            'action': 'BUY',
                            'strategy': 'GAP_FILL_BOUNCE',
                            'price': current_price,
                            'gap_percent': gap_percent,
                            'prev_close': prev_close,
                            'confidence': confidence,
                            'stop_loss': current_price * 0.98,  # 2% stop
                            'take_profit': prev_close + (current_price - prev_close) * 0.5,  # 50% gap fill
                            'timestamp': datetime.now()
                        })

                # === STRATEGY 5: SUPPORT & RESISTANCE BOUNCE ===
                # Buy near demand zones, sell near supply zones
                if dist_from_support < 2.0 and dist_from_support > 0:  # Near support
                    # Price near support - potential bounce
                    confidence = min(0.86, (2.0 - dist_from_support) * 0.20 + 0.50)

                    signals.append({
                        'symbol': symbol,
                        'action': 'BUY',
                        'strategy': 'SUPPORT_BOUNCE',
                        'price': current_price,
                        'support_level': support_level,
                        'dist_from_support': dist_from_support,
                        'confidence': confidence,
                        'stop_loss': support_level * 0.98,  # 2% below support
                        'take_profit': support_level + (resistance_level - support_level) * 0.618,  # 61.8% to resistance
                        'timestamp': datetime.now()
                    })

                elif dist_from_resistance < 2.0:  # Near resistance
                    # Price near resistance - potential rejection
                    confidence = min(0.78, (2.0 - dist_from_resistance) * 0.15 + 0.50)

                    signals.append({
                        'symbol': symbol,
                        'action': 'SELL',
                        'strategy': 'RESISTANCE_REJECTION',
                        'price': current_price,
                        'resistance_level': resistance_level,
                        'dist_from_resistance': dist_from_resistance,
                        'confidence': confidence,
                        'timestamp': datetime.now()
                    })

            except Exception:
                continue

        # Sort by confidence and filter buy signals
        buy_signals = [s for s in signals if s['action'] == 'BUY']
        buy_signals.sort(key=lambda x: x.get('confidence', 0), reverse=True)

        return buy_signals[:8]  # Top 8 mean reversion opportunities

    def get_stats(self):
        """Return performance stats"""
        return self.stats
