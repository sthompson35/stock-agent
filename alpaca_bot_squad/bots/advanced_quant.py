"""
Advanced Quant & Behavioral Trading Strategies

Implements sophisticated quantitative and behavioral finance strategies:
1. News Sentiment Trading - Trade based on news sentiment analysis
2. Social Sentiment - Twitter/Reddit sentiment tracking
3. Positioning Analysis - Institutional flows, options activity
4. ML Regime Detection - Machine learning market regime classification
5. Adaptive Strategy - ML-based signal strength adjustment

These strategies combine alternative data, behavioral finance, and machine learning
to generate alpha from market inefficiencies and sentiment-driven moves.
"""

import warnings
from typing import Dict, List

import numpy as np
import pandas as pd

warnings.filterwarnings('ignore')


class AdvancedQuant:
    """
    Advanced quantitative and behavioral trading strategies.

    Combines sentiment analysis, machine learning, and positioning data
    to identify trading opportunities that traditional technical analysis misses.
    """

    def __init__(self, capital: float = 11111.0):
        """
        Initialize AdvancedQuant bot.

        Args:
            capital: Trading capital allocated to this bot
        """
        self.capital = capital
        self.name = "AdvancedQuant"

        # Strategy 1: News Sentiment watchlist
        self.news_sentiment_watchlist = [
            # High news flow stocks
            'TSLA', 'NVDA', 'AAPL', 'MSFT', 'META', 'GOOGL', 'AMZN',
            # Volatile movers
            'AMD', 'RIVN', 'LCID', 'NIO', 'PLTR', 'COIN',
            # Meme stocks
            'GME', 'AMC', 'BBBY', 'BB',
            # Biotech (news-driven)
            'MRNA', 'BNTX', 'PFE', 'JNJ',
            # Financials (policy sensitive)
            'JPM', 'BAC', 'GS', 'MS',
            # Energy (geopolitical)
            'XOM', 'CVX', 'OXY'
        ]

        # Strategy 2: Social sentiment watchlist
        self.social_sentiment_watchlist = [
            'TSLA', 'GME', 'AMC', 'AAPL', 'NVDA', 'AMD', 'META',
            'PLTR', 'COIN', 'RIVN', 'LCID', 'NIO', 'BBBY',
            'SPY', 'QQQ', 'ARKK', 'SOXL'
        ]

        # Strategy 3: Positioning analysis watchlist
        self.positioning_watchlist = [
            # High options volume
            'TSLA', 'AAPL', 'NVDA', 'AMD', 'MSFT', 'META',
            'SPY', 'QQQ', 'IWM',
            # Gamma squeeze candidates
            'GME', 'AMC', 'BBBY', 'PLTR',
            # Institutional favorites
            'GOOGL', 'AMZN', 'JPM', 'BAC', 'V', 'MA'
        ]

        # Strategy 4 & 5: Broad market for ML analysis
        self.ml_watchlist = [
            # Tech
            'AAPL', 'MSFT', 'GOOGL', 'META', 'NVDA', 'AMD', 'TSLA',
            # Finance
            'JPM', 'BAC', 'GS', 'C', 'WFC',
            # Consumer
            'AMZN', 'WMT', 'TGT', 'COST', 'HD',
            # Healthcare
            'JNJ', 'UNH', 'PFE', 'ABBV', 'CVS',
            # Energy
            'XOM', 'CVX', 'COP', 'SLB',
            # Indices
            'SPY', 'QQQ', 'IWM', 'DIA'
        ]

        # Sentiment keywords
        self.positive_keywords = [
            'bullish', 'moon', 'rocket', 'buy', 'long', 'calls', 'breakout',
            'strong', 'surge', 'rally', 'upgrade', 'beat', 'profit', 'growth',
            'innovation', 'breakthrough', 'success', 'win', 'gains', 'soar'
        ]

        self.negative_keywords = [
            'bearish', 'crash', 'dump', 'sell', 'short', 'puts', 'breakdown',
            'weak', 'plunge', 'drop', 'downgrade', 'miss', 'loss', 'decline',
            'failure', 'concern', 'risk', 'warning', 'fear', 'fall'
        ]

        # Market regime states
        self.regimes = {
            0: "BULL_TRENDING",      # Strong uptrend
            1: "BEAR_TRENDING",      # Strong downtrend
            2: "HIGH_VOL_CHOPPY",    # High volatility range
            3: "LOW_VOL_RANGE",      # Low volatility range
            4: "CRISIS"              # Extreme stress
        }

    def strategy_1_news_sentiment(self, data: Dict[str, pd.DataFrame]) -> List[Dict]:
        """
        Strategy 1: News Sentiment Trading

        Simulates news sentiment analysis by using:
        - Price momentum as proxy for news impact
        - Volume spikes indicating news events
        - Volatility expansion on news

        In production, would integrate:
        - News API (Benzinga, Bloomberg, Reuters)
        - NLP sentiment analysis
        - Event detection algorithms

        Entry:
        - Strong positive price move (>2%) + volume spike (>2x) = bullish news
        - Strong negative move (<-2%) + volume spike = bearish news
        - Sentiment confirmation via momentum continuation

        Args:
            data: Dictionary of DataFrames with OHLCV data

        Returns:
            List of signal dictionaries
        """
        signals = []

        for symbol in self.news_sentiment_watchlist:
            if symbol not in data:
                continue

            df = data[symbol].copy()
            if len(df) < 20:
                continue

            # Calculate metrics
            df['returns_1d'] = df['close'].pct_change(1) * 100
            df['returns_5d'] = df['close'].pct_change(5) * 100

            # Volume analysis
            df['volume_avg_20'] = df['volume'].rolling(20).mean()
            df['volume_ratio'] = df['volume'] / df['volume_avg_20']

            # Volatility (news creates volatility)
            df['atr_14'] = self._calculate_atr(df, 14)
            df['atr_avg'] = df['atr_14'].rolling(20).mean()
            df['volatility_ratio'] = df['atr_14'] / df['atr_avg']

            # Get latest data
            latest = df.iloc[-1]
            df.iloc[-2]

            current_price = latest['close']
            returns_1d = latest['returns_1d']
            volume_ratio = latest['volume_ratio']
            volatility_ratio = latest['volatility_ratio']
            returns_5d = latest['returns_5d']

            # Bullish news pattern
            if (returns_1d > 2.0 and volume_ratio > 2.0 and
                volatility_ratio > 1.2 and returns_5d > 3.0):

                confidence = min(0.85,
                               abs(returns_1d) / 5 * 0.30 +
                               min(volume_ratio / 3, 1.0) * 0.30 +
                               (volatility_ratio - 1) * 0.25 +
                               0.15)

                signals.append({
                    'symbol': symbol,
                    'strategy': 'News Sentiment (Bullish)',
                    'direction': 'long',
                    'entry_price': current_price,
                    'stop_loss': current_price * 0.96,  # 4% stop
                    'take_profit': current_price * 1.10,  # 10% target
                    'confidence': confidence,
                    'reasoning': f"Bullish news pattern: +{returns_1d:.1f}% move, {volume_ratio:.1f}x volume, volatility spike",
                    'indicators': {
                        'returns_1d': returns_1d,
                        'returns_5d': returns_5d,
                        'volume_ratio': volume_ratio,
                        'volatility_ratio': volatility_ratio
                    }
                })

            # Bearish news pattern (for short or avoid)
            elif (returns_1d < -2.0 and volume_ratio > 2.0 and
                  volatility_ratio > 1.2 and returns_5d < -3.0):

                confidence = min(0.82,
                               abs(returns_1d) / 5 * 0.30 +
                               min(volume_ratio / 3, 1.0) * 0.30 +
                               (volatility_ratio - 1) * 0.25 +
                               0.12)

                signals.append({
                    'symbol': symbol,
                    'strategy': 'News Sentiment (Bearish)',
                    'direction': 'short',
                    'entry_price': current_price,
                    'stop_loss': current_price * 1.04,  # 4% stop
                    'take_profit': current_price * 0.90,  # 10% target
                    'confidence': confidence,
                    'reasoning': f"Bearish news pattern: {returns_1d:.1f}% drop, {volume_ratio:.1f}x volume, volatility spike",
                    'indicators': {
                        'returns_1d': returns_1d,
                        'returns_5d': returns_5d,
                        'volume_ratio': volume_ratio,
                        'volatility_ratio': volatility_ratio
                    }
                })

        return signals

    def strategy_2_social_sentiment(self, data: Dict[str, pd.DataFrame]) -> List[Dict]:
        """
        Strategy 2: Social Sentiment Trading

        Simulates social media sentiment by analyzing:
        - Rapid price moves (viral attention)
        - Volume explosions (retail interest)
        - Momentum persistence (meme stock behavior)

        In production, would integrate:
        - Twitter API for mentions/sentiment
        - Reddit API (WSB, stocks subreddits)
        - StockTwits sentiment feeds
        - Social volume metrics

        Entry:
        - Extreme volume (>3x average) + momentum = viral interest
        - Continuation pattern after initial spike = sustained sentiment
        - RSI not extreme (room to run)

        Args:
            data: Dictionary of DataFrames with OHLCV data

        Returns:
            List of signal dictionaries
        """
        signals = []

        for symbol in self.social_sentiment_watchlist:
            if symbol not in data:
                continue

            df = data[symbol].copy()
            if len(df) < 30:
                continue

            # Social sentiment proxies
            df['returns_1d'] = df['close'].pct_change(1) * 100
            df['returns_3d'] = df['close'].pct_change(3) * 100
            df['returns_5d'] = df['close'].pct_change(5) * 100

            # Volume (retail interest)
            df['volume_avg_20'] = df['volume'].rolling(20).mean()
            df['volume_ratio'] = df['volume'] / df['volume_avg_20']
            df['volume_trend'] = df['volume'].rolling(5).mean() / df['volume_avg_20']

            # RSI (sentiment extreme detector)
            df['rsi_14'] = self._calculate_rsi(df['close'], 14)

            # Price momentum
            df['mom_5'] = df['close'].pct_change(5) * 100
            df['mom_10'] = df['close'].pct_change(10) * 100

            latest = df.iloc[-1]
            current_price = latest['close']

            returns_1d = latest['returns_1d']
            returns_3d = latest['returns_3d']
            volume_ratio = latest['volume_ratio']
            volume_trend = latest['volume_trend']
            rsi = latest['rsi_14']
            mom_5 = latest['mom_5']

            # Bullish social sentiment (meme stock pump)
            if (volume_ratio > 3.0 and volume_trend > 2.0 and
                mom_5 > 5.0 and rsi < 75):  # Not overbought yet

                confidence = min(0.80,
                               min(volume_ratio / 5, 1.0) * 0.35 +
                               abs(mom_5) / 15 * 0.30 +
                               (volume_trend - 1) / 3 * 0.20 +
                               0.15)

                signals.append({
                    'symbol': symbol,
                    'strategy': 'Social Sentiment (Viral)',
                    'direction': 'long',
                    'entry_price': current_price,
                    'stop_loss': current_price * 0.92,  # 8% stop (volatile)
                    'take_profit': current_price * 1.20,  # 20% target (meme potential)
                    'confidence': confidence,
                    'reasoning': f"Viral social interest: {volume_ratio:.1f}x volume, +{mom_5:.1f}% momentum, RSI {rsi:.0f}",
                    'indicators': {
                        'volume_ratio': volume_ratio,
                        'volume_trend': volume_trend,
                        'momentum_5d': mom_5,
                        'rsi': rsi
                    }
                })

            # Fading extreme negative sentiment (contrarian)
            elif (returns_3d < -10.0 and volume_ratio > 2.5 and
                  rsi < 30 and returns_1d > -2.0):  # Panic subsiding

                confidence = min(0.75,
                               abs(returns_3d) / 15 * 0.30 +
                               (30 - rsi) / 30 * 0.25 +
                               min(volume_ratio / 4, 1.0) * 0.20 +
                               0.15)

                signals.append({
                    'symbol': symbol,
                    'strategy': 'Social Sentiment (Contrarian)',
                    'direction': 'long',
                    'entry_price': current_price,
                    'stop_loss': current_price * 0.93,  # 7% stop
                    'take_profit': current_price * 1.15,  # 15% bounce target
                    'confidence': confidence,
                    'reasoning': f"Extreme fear reversal: {returns_3d:.1f}% drop, RSI {rsi:.0f}, panic volume fading",
                    'indicators': {
                        'returns_3d': returns_3d,
                        'rsi': rsi,
                        'volume_ratio': volume_ratio
                    }
                })

        return signals

    def strategy_3_positioning_analysis(self, data: Dict[str, pd.DataFrame]) -> List[Dict]:
        """
        Strategy 3: Positioning & Flow Analysis

        Analyzes institutional positioning and options flow:
        - Unusual volume patterns (smart money accumulation)
        - Price-volume divergences (distribution/accumulation)
        - Gamma squeeze setups (options positioning)

        In production, would integrate:
        - Options flow data (unusual options activity)
        - Dark pool prints
        - Institutional holdings (13F filings)
        - Put/call ratios
        - Max pain analysis

        Entry:
        - Volume accumulation + price consolidation = institutional buying
        - Extreme put/call ratios = sentiment extreme
        - Options OI build = potential gamma squeeze

        Args:
            data: Dictionary of DataFrames with OHLCV data

        Returns:
            List of signal dictionaries
        """
        signals = []

        for symbol in self.positioning_watchlist:
            if symbol not in data:
                continue

            df = data[symbol].copy()
            if len(df) < 40:
                continue

            # Volume analysis (institutional footprints)
            df['volume_avg_20'] = df['volume'].rolling(20).mean()
            df['volume_ratio'] = df['volume'] / df['volume_avg_20']
            df['volume_trend_5'] = df['volume'].rolling(5).mean() / df['volume_avg_20']
            df['volume_trend_10'] = df['volume'].rolling(10).mean() / df['volume_avg_20']

            # Price behavior
            df['returns_5d'] = df['close'].pct_change(5) * 100
            df['returns_20d'] = df['close'].pct_change(20) * 100
            df['volatility_20'] = df['close'].pct_change().rolling(20).std() * 100

            # Accumulation/Distribution proxy
            df['obv'] = (df['volume'] * np.sign(df['close'].diff())).cumsum()
            df['obv_trend'] = df['obv'].rolling(10).apply(lambda x: np.polyfit(range(len(x)), x, 1)[0], raw=False)

            # Relative volume strength
            df['rvol_score'] = (df['volume_trend_5'] + df['volume_trend_10']) / 2

            latest = df.iloc[-1]
            current_price = latest['close']

            returns_5d = latest['returns_5d']
            returns_20d = latest['returns_20d']
            rvol_score = latest['rvol_score']
            obv_trend = latest['obv_trend']
            volatility = latest['volatility_20']

            # Smart money accumulation
            if (rvol_score > 1.3 and obv_trend > 0 and
                abs(returns_5d) < 3 and returns_20d > 0):  # Quiet accumulation

                confidence = min(0.82,
                               (rvol_score - 1) / 1.5 * 0.35 +
                               min(obv_trend / 1000000, 1.0) * 0.30 +
                               (1 / max(volatility, 1)) * 0.20 +
                               0.15)

                signals.append({
                    'symbol': symbol,
                    'strategy': 'Positioning (Accumulation)',
                    'direction': 'long',
                    'entry_price': current_price,
                    'stop_loss': current_price * 0.95,  # 5% stop
                    'take_profit': current_price * 1.12,  # 12% target
                    'confidence': confidence,
                    'reasoning': f"Smart money accumulation: {rvol_score:.2f}x relative volume, positive OBV trend, low volatility",
                    'indicators': {
                        'rvol_score': rvol_score,
                        'obv_trend': obv_trend,
                        'returns_5d': returns_5d,
                        'volatility': volatility
                    }
                })

            # Gamma squeeze setup (simulated)
            # High volume + recent consolidation + breakout = potential squeeze
            elif (rvol_score > 2.0 and returns_5d > 3.0 and
                  returns_20d > -5.0 and returns_20d < 10):

                confidence = min(0.78,
                               min(rvol_score / 3, 1.0) * 0.35 +
                               abs(returns_5d) / 8 * 0.25 +
                               0.18)

                signals.append({
                    'symbol': symbol,
                    'strategy': 'Positioning (Gamma Squeeze)',
                    'direction': 'long',
                    'entry_price': current_price,
                    'stop_loss': current_price * 0.92,  # 8% stop
                    'take_profit': current_price * 1.25,  # 25% target (squeeze potential)
                    'confidence': confidence,
                    'reasoning': f"Gamma squeeze setup: {rvol_score:.2f}x volume, breakout +{returns_5d:.1f}%",
                    'indicators': {
                        'rvol_score': rvol_score,
                        'returns_5d': returns_5d,
                        'returns_20d': returns_20d
                    }
                })

        return signals

    def strategy_4_ml_regime_detection(self, data: Dict[str, pd.DataFrame]) -> List[Dict]:
        """
        Strategy 4: Machine Learning Regime Detection

        Uses quantitative features to classify market regime:
        - Bull Trending: High momentum, low volatility, strong breadth
        - Bear Trending: Negative momentum, high volatility, weak breadth
        - High Vol Choppy: High volatility, low trend, whipsaw
        - Low Vol Range: Low volatility, range-bound, mean reversion
        - Crisis: Extreme volatility, correlations spike, panic

        Features used (simulated ML):
        - Trend strength (moving averages, slope)
        - Volatility metrics (ATR, historical vol)
        - Momentum indicators
        - Market breadth proxies

        In production, would use:
        - Hidden Markov Models
        - Random Forest classifier
        - LSTM neural networks
        - Ensemble methods

        Args:
            data: Dictionary of DataFrames with OHLCV data

        Returns:
            List of signal dictionaries
        """
        signals = []

        # Use SPY as market proxy
        if 'SPY' not in data:
            return signals

        spy_df = data['SPY'].copy()
        if len(spy_df) < 60:
            return signals

        # Feature engineering for regime detection
        spy_df['ma_5'] = spy_df['close'].rolling(5).mean()
        spy_df['ma_20'] = spy_df['close'].rolling(20).mean()
        spy_df['ma_50'] = spy_df['close'].rolling(50).mean()

        spy_df['momentum_20'] = spy_df['close'].pct_change(20) * 100
        spy_df['momentum_60'] = spy_df['close'].pct_change(60) * 100

        spy_df['volatility_20'] = spy_df['close'].pct_change().rolling(20).std() * np.sqrt(252) * 100
        spy_df['atr_14'] = self._calculate_atr(spy_df, 14)
        spy_df['atr_ratio'] = spy_df['atr_14'] / spy_df['close'] * 100

        # Trend strength
        spy_df['trend_slope'] = spy_df['ma_20'].pct_change(10) * 100
        spy_df['ma_alignment'] = (
            (spy_df['ma_5'] > spy_df['ma_20']).astype(int) +
            (spy_df['ma_20'] > spy_df['ma_50']).astype(int)
        )

        latest = spy_df.iloc[-1]

        momentum_20 = latest['momentum_20']
        momentum_60 = latest['momentum_60']
        volatility = latest['volatility_20']
        atr_ratio = latest['atr_ratio']
        trend_slope = latest['trend_slope']
        ma_alignment = latest['ma_alignment']

        # Regime classification (rule-based ML simulation)
        regime = self._classify_regime(
            momentum_20, momentum_60, volatility,
            atr_ratio, trend_slope, ma_alignment
        )

        regime_name = self.regimes[regime]

        # Generate signals based on regime
        # In bull trending regime, look for longs
        if regime == 0:  # BULL_TRENDING
            for symbol in self.ml_watchlist[:10]:  # Top 10 stocks
                if symbol not in data or symbol == 'SPY':
                    continue

                df = data[symbol].copy()
                if len(df) < 30:
                    continue

                # In bull regime, buy pullbacks
                df['ma_20'] = df['close'].rolling(20).mean()
                df['rsi_14'] = self._calculate_rsi(df['close'], 14)

                latest_stock = df.iloc[-1]
                current_price = latest_stock['close']
                ma_20 = latest_stock['ma_20']
                rsi = latest_stock['rsi_14']

                # Pullback to MA in bull regime
                if (current_price < ma_20 * 1.02 and current_price > ma_20 * 0.98 and
                    rsi > 40 and rsi < 60):

                    confidence = min(0.83,
                                   0.40 +  # High base confidence in bull regime
                                   abs(momentum_20) / 10 * 0.25 +
                                   (60 - abs(rsi - 50)) / 60 * 0.18)

                    signals.append({
                        'symbol': symbol,
                        'strategy': f'ML Regime ({regime_name})',
                        'direction': 'long',
                        'entry_price': current_price,
                        'stop_loss': current_price * 0.96,
                        'take_profit': current_price * 1.10,
                        'confidence': confidence,
                        'reasoning': f"Bull regime pullback: Market {momentum_20:.1f}% 20d mom, low vol {volatility:.1f}%, pullback to MA20",
                        'indicators': {
                            'regime': regime_name,
                            'market_momentum': momentum_20,
                            'market_volatility': volatility,
                            'stock_rsi': rsi
                        }
                    })

        # In bear trending, avoid or look for shorts
        elif regime == 1:  # BEAR_TRENDING
            # Defensive/quality stocks only
            defensive = ['JNJ', 'PG', 'KO', 'WMT', 'UNH']
            for symbol in defensive:
                if symbol not in data:
                    continue

                df = data[symbol].copy()
                if len(df) < 30:
                    continue

                df['returns_20'] = df['close'].pct_change(20) * 100
                latest_stock = df.iloc[-1]
                returns_20 = latest_stock['returns_20']

                # Relative strength in bear market
                if returns_20 > momentum_20 + 5:  # Outperforming market
                    confidence = min(0.75,
                                   (returns_20 - momentum_20) / 15 * 0.35 +
                                   0.40)

                    signals.append({
                        'symbol': symbol,
                        'strategy': f'ML Regime ({regime_name})',
                        'direction': 'long',
                        'entry_price': latest_stock['close'],
                        'stop_loss': latest_stock['close'] * 0.94,
                        'take_profit': latest_stock['close'] * 1.08,
                        'confidence': confidence,
                        'reasoning': f"Bear regime defensive: Market {momentum_20:.1f}%, stock {returns_20:.1f}% (relative strength)",
                        'indicators': {
                            'regime': regime_name,
                            'relative_strength': returns_20 - momentum_20,
                            'market_volatility': volatility
                        }
                    })

        # High vol choppy - mean reversion
        elif regime == 2:  # HIGH_VOL_CHOPPY
            for symbol in self.ml_watchlist[:5]:
                if symbol not in data or symbol == 'SPY':
                    continue

                df = data[symbol].copy()
                if len(df) < 30:
                    continue

                df['rsi_14'] = self._calculate_rsi(df['close'], 14)
                df['bb_lower'] = df['close'].rolling(20).mean() - 2 * df['close'].rolling(20).std()

                latest_stock = df.iloc[-1]
                current_price = latest_stock['close']
                rsi = latest_stock['rsi_14']
                bb_lower = latest_stock['bb_lower']

                # Oversold in choppy regime
                if rsi < 30 or current_price < bb_lower:
                    confidence = min(0.77,
                                   (30 - rsi) / 30 * 0.30 +
                                   0.47)

                    signals.append({
                        'symbol': symbol,
                        'strategy': f'ML Regime ({regime_name})',
                        'direction': 'long',
                        'entry_price': current_price,
                        'stop_loss': current_price * 0.95,
                        'take_profit': current_price * 1.08,
                        'confidence': confidence,
                        'reasoning': f"Choppy regime mean reversion: High vol {volatility:.1f}%, RSI {rsi:.0f}",
                        'indicators': {
                            'regime': regime_name,
                            'rsi': rsi,
                            'volatility': volatility
                        }
                    })

        return signals

    def strategy_5_adaptive_signals(self, data: Dict[str, pd.DataFrame]) -> List[Dict]:
        """
        Strategy 5: Adaptive Strategy Optimizer

        Machine learning approach to adjust strategy parameters based on:
        - Recent win rate (strategy effectiveness)
        - Market regime (different strategies for different markets)
        - Volatility environment (position sizing)
        - Correlation structure (diversification)

        Simulates ML by:
        - Analyzing recent price patterns
        - Adjusting signal thresholds dynamically
        - Combining multiple weak signals into strong signals

        In production, would use:
        - Online learning algorithms
        - Reinforcement learning
        - Genetic algorithms for parameter optimization
        - Bayesian optimization

        Args:
            data: Dictionary of DataFrames with OHLCV data

        Returns:
            List of signal dictionaries
        """
        signals = []

        # Calculate adaptive market metrics
        if 'SPY' not in data:
            return signals

        spy_df = data['SPY'].copy()
        if len(spy_df) < 60:
            return signals

        # Market adaptivity metrics
        spy_df['volatility_regime'] = spy_df['close'].pct_change().rolling(20).std() * np.sqrt(252) * 100
        spy_df['volatility_avg'] = spy_df['volatility_regime'].rolling(60).mean()
        spy_df['vol_ratio'] = spy_df['volatility_regime'] / spy_df['volatility_avg']

        spy_df['momentum_consistency'] = (
            spy_df['close'].pct_change(5).rolling(10).apply(
                lambda x: (x > 0).sum() / len(x)
            )
        )

        latest_spy = spy_df.iloc[-1]
        vol_ratio = latest_spy['vol_ratio']
        mom_consistency = latest_spy['momentum_consistency']

        # Adaptive thresholds based on market conditions
        if vol_ratio > 1.3:  # High volatility - require stronger signals
            rsi_oversold = 25
            momentum_threshold = 6.0
        elif vol_ratio < 0.8:  # Low volatility - can use weaker signals
            rsi_oversold = 35
            momentum_threshold = 3.0
        else:  # Normal volatility
            rsi_oversold = 30
            momentum_threshold = 4.0

        # Multi-signal combination
        for symbol in self.ml_watchlist[:8]:
            if symbol not in data or symbol == 'SPY':
                continue

            df = data[symbol].copy()
            if len(df) < 40:
                continue

            # Calculate multiple signals
            df['rsi_14'] = self._calculate_rsi(df['close'], 14)
            df['momentum_10'] = df['close'].pct_change(10) * 100
            df['momentum_20'] = df['close'].pct_change(20) * 100

            df['ma_20'] = df['close'].rolling(20).mean()
            df['ma_50'] = df['close'].rolling(50).mean()

            df['volume_avg'] = df['volume'].rolling(20).mean()
            df['volume_ratio'] = df['volume'] / df['volume_avg']

            df['volatility'] = df['close'].pct_change().rolling(20).std() * 100

            latest = df.iloc[-1]
            current_price = latest['close']

            rsi = latest['rsi_14']
            mom_10 = latest['momentum_10']
            mom_20 = latest['momentum_20']
            ma_20 = latest['ma_20']
            ma_50 = latest['ma_50']
            volume_ratio = latest['volume_ratio']
            volatility = latest['volatility']

            # Count bullish signals
            bullish_signals = 0
            signal_reasons = []

            if rsi < rsi_oversold:
                bullish_signals += 1
                signal_reasons.append(f"RSI {rsi:.0f} oversold")

            if mom_10 > momentum_threshold:
                bullish_signals += 1
                signal_reasons.append(f"10d momentum +{mom_10:.1f}%")

            if current_price > ma_20 and ma_20 > ma_50:
                bullish_signals += 1
                signal_reasons.append("MA alignment")

            if volume_ratio > 1.5:
                bullish_signals += 1
                signal_reasons.append(f"Volume {volume_ratio:.1f}x")

            if volatility < 3.0 and mom_20 > 0:  # Low vol grind up
                bullish_signals += 1
                signal_reasons.append("Low vol uptrend")

            # Adaptive signal threshold based on market regime
            if mom_consistency > 0.7:  # Trending market
                required_signals = 3  # Easier to get signals
            else:  # Choppy market
                required_signals = 4  # Need more confirmation

            # Generate signal if enough bullish factors
            if bullish_signals >= required_signals:
                confidence = min(0.85,
                               bullish_signals / 5 * 0.40 +
                               mom_consistency * 0.25 +
                               (1 / max(vol_ratio, 0.5)) * 0.20 +
                               0.15)

                signals.append({
                    'symbol': symbol,
                    'strategy': 'Adaptive ML Signals',
                    'direction': 'long',
                    'entry_price': current_price,
                    'stop_loss': current_price * 0.96,
                    'take_profit': current_price * 1.10,
                    'confidence': confidence,
                    'reasoning': f"Adaptive {bullish_signals}/5 signals: {', '.join(signal_reasons[:3])}",
                    'indicators': {
                        'bullish_signals': bullish_signals,
                        'market_consistency': mom_consistency,
                        'volatility_regime': vol_ratio,
                        'adaptive_threshold': required_signals
                    }
                })

        return signals

    def _classify_regime(self, momentum_20: float, momentum_60: float,
                        volatility: float, atr_ratio: float,
                        trend_slope: float, ma_alignment: int) -> int:
        """
        Classify market regime using quantitative rules (simulated ML).

        Args:
            momentum_20: 20-day momentum
            momentum_60: 60-day momentum
            volatility: Annualized volatility
            atr_ratio: ATR as % of price
            trend_slope: Trend slope
            ma_alignment: Moving average alignment score

        Returns:
            Regime code (0-4)
        """
        # Crisis detection
        if volatility > 30 or atr_ratio > 4:
            return 4  # CRISIS

        # Trending regimes
        if ma_alignment == 2 and momentum_60 > 8 and volatility < 18:
            return 0  # BULL_TRENDING

        if ma_alignment == 0 and momentum_60 < -8 and volatility > 18:
            return 1  # BEAR_TRENDING

        # Choppy vs range
        if volatility > 20:
            return 2  # HIGH_VOL_CHOPPY
        else:
            return 3  # LOW_VOL_RANGE

    def _calculate_rsi(self, prices: pd.Series, period: int = 14) -> pd.Series:
        """Calculate RSI indicator."""
        delta = prices.diff()
        gain = (delta.where(delta > 0, 0)).rolling(window=period).mean()
        loss = (-delta.where(delta < 0, 0)).rolling(window=period).mean()
        rs = gain / loss
        rsi = 100 - (100 / (1 + rs))
        return rsi

    def _calculate_atr(self, df: pd.DataFrame, period: int = 14) -> pd.Series:
        """Calculate Average True Range."""
        high_low = df['high'] - df['low']
        high_close = abs(df['high'] - df['close'].shift())
        low_close = abs(df['low'] - df['close'].shift())

        tr = pd.concat([high_low, high_close, low_close], axis=1).max(axis=1)
        atr = tr.rolling(window=period).mean()
        return atr

    def scan(self, data: Dict[str, pd.DataFrame]) -> List[Dict]:
        """
        Scan for all advanced quant signals.

        Args:
            data: Dictionary of DataFrames with OHLCV data

        Returns:
            List of all signals from all strategies
        """
        all_signals = []

        # Run all strategies
        all_signals.extend(self.strategy_1_news_sentiment(data))
        all_signals.extend(self.strategy_2_social_sentiment(data))
        all_signals.extend(self.strategy_3_positioning_analysis(data))
        all_signals.extend(self.strategy_4_ml_regime_detection(data))
        all_signals.extend(self.strategy_5_adaptive_signals(data))

        return all_signals


if __name__ == "__main__":
    print("AdvancedQuant Bot - Advanced Quantitative & Behavioral Strategies")
    print("=" * 70)
    print("\nStrategies:")
    print("1. News Sentiment Trading - Price/volume news impact analysis")
    print("2. Social Sentiment - Viral interest detection")
    print("3. Positioning Analysis - Institutional flow tracking")
    print("4. ML Regime Detection - Market regime classification")
    print("5. Adaptive Signals - Dynamic parameter optimization")
    print("\nReady for deployment!")
