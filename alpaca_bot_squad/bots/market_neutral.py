"""
Market-Neutral & Hedge Bot
Comprehensive market-neutral and statistical arbitrage strategies:
- Pairs Trading (long/short correlated pairs)
- Statistical Arbitrage (exploit pricing inefficiencies)
- Market-Neutral Long/Short (long strong, short weak)
"""

from datetime import datetime

import numpy as np
import yfinance as yf


class MarketNeutral:
    """Market-neutral and statistical arbitrage strategies"""

    def __init__(self, client):
        self.client = client
        self.name = "Market Neutral"

        # Pairs by sector (historically correlated)
        self.pairs = [
            # Tech giants
            ('AAPL', 'MSFT'),
            ('GOOGL', 'META'),
            ('NVDA', 'AMD'),

            # Banks
            ('JPM', 'BAC'),
            ('GS', 'MS'),
            ('WFC', 'C'),

            # Oil majors
            ('XOM', 'CVX'),
            ('COP', 'SLB'),

            # Consumer
            ('KO', 'PEP'),
            ('WMT', 'TGT'),
            ('MCD', 'YUM'),

            # Healthcare
            ('JNJ', 'PFE'),
            ('UNH', 'CVS'),
            ('ABBV', 'BMY'),

            # Industrials
            ('CAT', 'DE'),
            ('BA', 'LMT'),

            # Payment processors
            ('V', 'MA'),

            # Auto
            ('GM', 'F'),
            ('TSLA', 'RIVN'),

            # Telecom
            ('T', 'VZ'),
        ]

        # Extended watchlist for stat arb and long/short
        self.watchlist = [
            # All pair symbols
            'AAPL', 'MSFT', 'GOOGL', 'META', 'NVDA', 'AMD',
            'JPM', 'BAC', 'GS', 'MS', 'WFC', 'C',
            'XOM', 'CVX', 'COP', 'SLB',
            'KO', 'PEP', 'WMT', 'TGT', 'MCD', 'YUM',
            'JNJ', 'PFE', 'UNH', 'CVS', 'ABBV', 'BMY',
            'CAT', 'DE', 'BA', 'LMT', 'V', 'MA',
            'GM', 'F', 'TSLA', 'RIVN', 'T', 'VZ',
            # Additional liquid names
            'AMZN', 'NFLX', 'DIS', 'HD', 'LOW', 'NKE', 'COST'
        ]

        self.stats = {'trades': 0, 'win_rate': 0.0, 'pnl': 0.0}

    def calculate_correlation(self, data1, data2, period=60):
        """Calculate correlation between two price series"""
        if len(data1) < period or len(data2) < period:
            return None, None

        returns1 = np.log(data1 / data1.shift(1)).dropna()
        returns2 = np.log(data2 / data2.shift(1)).dropna()

        # Align data
        min_len = min(len(returns1), len(returns2))
        returns1 = returns1.iloc[-min_len:]
        returns2 = returns2.iloc[-min_len:]

        if len(returns1) < period:
            return None, None

        # Correlation
        correlation = returns1.tail(period).corr(returns2.tail(period))

        # Cointegration test (simplified)
        # Calculate spread
        ratio = (data1.tail(period) / data2.tail(period)).mean()
        spread = data1.tail(period) - ratio * data2.tail(period)

        # Z-score of spread
        spread_mean = spread.mean()
        spread_std = spread.std()
        current_spread = data1.iloc[-1] - ratio * data2.iloc[-1]
        z_score = (current_spread - spread_mean) / spread_std if spread_std > 0 else 0

        return correlation, z_score

    def calculate_beta(self, stock_returns, market_returns):
        """Calculate stock beta vs market"""
        if len(stock_returns) < 20 or len(market_returns) < 20:
            return 1.0

        # Align data
        min_len = min(len(stock_returns), len(market_returns))
        stock_returns = stock_returns.iloc[-min_len:]
        market_returns = market_returns.iloc[-min_len:]

        covariance = np.cov(stock_returns, market_returns)[0][1]
        market_variance = np.var(market_returns)

        beta = covariance / market_variance if market_variance > 0 else 1.0
        return beta

    def scan(self, capital):
        """Scan for market-neutral opportunities"""
        signals = []

        # Get market data (SPY for beta calculations)
        try:
            spy = yf.Ticker('SPY')
            spy_data = spy.history(period="90d")
            spy_returns = np.log(spy_data['Close'] / spy_data['Close'].shift(1)).dropna()
        except:
            spy_data = None
            spy_returns = None

        # === STRATEGY 1: PAIRS TRADING ===
        # Long/short correlated pairs when spread diverges

        for symbol1, symbol2 in self.pairs:
            try:
                ticker1 = yf.Ticker(symbol1)
                ticker2 = yf.Ticker(symbol2)

                data1 = ticker1.history(period="90d")
                data2 = ticker2.history(period="90d")

                if len(data1) < 60 or len(data2) < 60:
                    continue

                price1 = data1['Close'].iloc[-1]
                price2 = data2['Close'].iloc[-1]

                # Calculate correlation and spread z-score
                correlation, z_score = self.calculate_correlation(
                    data1['Close'], data2['Close'], period=60
                )

                if correlation is None or abs(correlation) < 0.6:
                    continue  # Need strong correlation

                # Pairs trade signals
                # Long spread (long stock1, short stock2) when z-score < -2
                # Short spread (short stock1, long stock2) when z-score > 2

                if z_score < -2.0:  # Spread compressed, expect expansion
                    # Long stock1, short stock2
                    confidence = min(0.88,
                                   abs(z_score) / 3 * 0.40 +  # Spread divergence
                                   abs(correlation) * 0.35 +   # Correlation strength
                                   0.13)

                    signals.append({
                        'symbol': f"{symbol1}/{symbol2}",
                        'action': 'PAIR_TRADE',
                        'long': symbol1,
                        'short': symbol2,
                        'long_price': price1,
                        'short_price': price2,
                        'strategy': 'PAIRS_TRADING',
                        'correlation': correlation,
                        'z_score': z_score,
                        'confidence': confidence,
                        'stop_loss_z': z_score - 1.0,  # Exit if spread moves more against us
                        'take_profit_z': 0.0,  # Target: spread mean reversion
                        'timestamp': datetime.now()
                    })

                elif z_score > 2.0:  # Spread expanded, expect compression
                    # Short stock1, long stock2
                    confidence = min(0.88,
                                   abs(z_score) / 3 * 0.40 +
                                   abs(correlation) * 0.35 +
                                   0.13)

                    signals.append({
                        'symbol': f"{symbol1}/{symbol2}",
                        'action': 'PAIR_TRADE',
                        'long': symbol2,
                        'short': symbol1,
                        'long_price': price2,
                        'short_price': price1,
                        'strategy': 'PAIRS_TRADING',
                        'correlation': correlation,
                        'z_score': z_score,
                        'confidence': confidence,
                        'stop_loss_z': z_score + 1.0,
                        'take_profit_z': 0.0,
                        'timestamp': datetime.now()
                    })

            except Exception:
                continue

        # === STRATEGY 2: STATISTICAL ARBITRAGE ===
        # Exploit short-term pricing inefficiencies using multiple signals

        stat_arb_data = {}
        for symbol in self.watchlist:
            try:
                ticker = yf.Ticker(symbol)
                data = ticker.history(period="30d")

                if len(data) < 20:
                    continue

                price = data['Close'].iloc[-1]

                # Multiple mean reversion signals
                # 1. Intraday price vs VWAP
                data_5min = ticker.history(period="5d", interval="5m")
                if len(data_5min) >= 78:  # 1 day of 5-min data
                    vwap = (data_5min['Close'] * data_5min['Volume']).sum() / data_5min['Volume'].sum()
                    vwap_dev = ((price - vwap) / vwap) * 100
                else:
                    vwap_dev = 0

                # 2. Short-term mean reversion (5-day vs 20-day MA)
                ma_5 = data['Close'].tail(5).mean()
                ma_20 = data['Close'].tail(20).mean()
                ma_deviation = ((ma_5 - ma_20) / ma_20) * 100

                # 3. RSI extremes
                delta = data['Close'].diff()
                gain = (delta.where(delta > 0, 0)).rolling(window=14).mean()
                loss = (-delta.where(delta < 0, 0)).rolling(window=14).mean()
                rs = gain / loss
                rsi = 100 - (100 / (1 + rs.iloc[-1])) if loss.iloc[-1] != 0 else 50

                # 4. Volume anomaly
                volume_avg = data['Volume'].tail(20).mean()
                volume_ratio = data['Volume'].iloc[-1] / volume_avg if volume_avg > 0 else 1

                # 5. Price momentum (short-term reversal)
                returns_1d = ((price / data['Close'].iloc[-2]) - 1) * 100
                returns_5d = ((price / data['Close'].iloc[-6]) - 1) * 100 if len(data) >= 6 else 0

                stat_arb_data[symbol] = {
                    'price': price,
                    'vwap_dev': vwap_dev,
                    'ma_deviation': ma_deviation,
                    'rsi': rsi,
                    'volume_ratio': volume_ratio,
                    'returns_1d': returns_1d,
                    'returns_5d': returns_5d
                }

            except:
                continue

        # Find stat arb opportunities (multiple signals aligned)
        for symbol, data in stat_arb_data.items():
            # Long setup: Oversold + volume spike + negative short-term returns
            oversold = data['rsi'] < 30
            volume_spike = data['volume_ratio'] > 1.5
            negative_momentum = data['returns_1d'] < -1.5
            below_vwap = data['vwap_dev'] < -1.0

            if sum([oversold, volume_spike, negative_momentum, below_vwap]) >= 3:
                # Statistical arbitrage long
                signal_count = sum([oversold, volume_spike, negative_momentum, below_vwap])

                confidence = min(0.82,
                               signal_count / 4 * 0.40 +  # Signal alignment
                               abs(data['vwap_dev']) / 3 * 0.20 +
                               (100 - data['rsi']) / 100 * 0.15 +
                               0.07)

                signals.append({
                    'symbol': symbol,
                    'action': 'BUY',
                    'strategy': 'STATISTICAL_ARBITRAGE',
                    'price': data['price'],
                    'signal_count': signal_count,
                    'rsi': data['rsi'],
                    'vwap_dev': data['vwap_dev'],
                    'volume_ratio': data['volume_ratio'],
                    'confidence': confidence,
                    'stop_loss': data['price'] * 0.98,  # Tight 2% stop (arb play)
                    'take_profit': data['price'] * 1.03,  # Quick 3% target
                    'timestamp': datetime.now()
                })

            # Short setup: Overbought + volume spike + positive short-term returns
            overbought = data['rsi'] > 70
            volume_spike = data['volume_ratio'] > 1.5
            positive_momentum = data['returns_1d'] > 1.5
            above_vwap = data['vwap_dev'] > 1.0

            if sum([overbought, volume_spike, positive_momentum, above_vwap]) >= 3:
                signal_count = sum([overbought, volume_spike, positive_momentum, above_vwap])

                confidence = min(0.82,
                               signal_count / 4 * 0.40 +
                               abs(data['vwap_dev']) / 3 * 0.20 +
                               data['rsi'] / 100 * 0.15 +
                               0.07)

                signals.append({
                    'symbol': symbol,
                    'action': 'SELL_SHORT',
                    'strategy': 'STATISTICAL_ARBITRAGE',
                    'price': data['price'],
                    'signal_count': signal_count,
                    'rsi': data['rsi'],
                    'vwap_dev': data['vwap_dev'],
                    'volume_ratio': data['volume_ratio'],
                    'confidence': confidence,
                    'stop_loss': data['price'] * 1.02,  # Stop above
                    'take_profit': data['price'] * 0.97,  # Cover lower
                    'timestamp': datetime.now()
                })

        # === STRATEGY 3: MARKET-NEUTRAL LONG/SHORT ===
        # Long strong stocks, short weak stocks (hedged portfolio)

        if spy_returns is not None:
            long_candidates = []
            short_candidates = []

            for symbol in self.watchlist:
                try:
                    ticker = yf.Ticker(symbol)
                    data = ticker.history(period="90d")

                    if len(data) < 60:
                        continue

                    price = data['Close'].iloc[-1]
                    returns = np.log(data['Close'] / data['Close'].shift(1)).dropna()

                    # Calculate metrics
                    # 1. Beta
                    beta = self.calculate_beta(returns, spy_returns)

                    # 2. Alpha (excess return vs expected)
                    stock_return_60d = ((data['Close'].iloc[-1] / data['Close'].iloc[-61]) - 1) * 100 if len(data) >= 61 else 0
                    spy_return_60d = ((spy_data['Close'].iloc[-1] / spy_data['Close'].iloc[-61]) - 1) * 100 if len(spy_data) >= 61 else 0
                    expected_return = beta * spy_return_60d
                    alpha = stock_return_60d - expected_return

                    # 3. Momentum (20-day, 60-day)
                    momentum_20d = ((price / data['Close'].iloc[-21]) - 1) * 100 if len(data) >= 21 else 0
                    momentum_60d = stock_return_60d

                    # 4. Volatility
                    volatility = returns.tail(20).std() * np.sqrt(252) * 100

                    # 5. Sharpe-like score
                    sharpe = (momentum_60d / volatility) if volatility > 0 else 0

                    # Composite strength score
                    strength_score = (
                        alpha * 0.35 +           # Alpha is key
                        momentum_20d * 0.25 +    # Recent momentum
                        sharpe * 10 * 0.20 +     # Risk-adjusted returns
                        (1 / volatility) * 50 * 0.20  # Lower vol is better
                    )

                    # Collect for long/short baskets
                    if alpha > 5 and momentum_20d > 3:  # Strong stocks
                        long_candidates.append({
                            'symbol': symbol,
                            'price': price,
                            'alpha': alpha,
                            'beta': beta,
                            'momentum_20d': momentum_20d,
                            'strength_score': strength_score,
                            'volatility': volatility
                        })

                    elif alpha < -5 and momentum_20d < -3:  # Weak stocks
                        short_candidates.append({
                            'symbol': symbol,
                            'price': price,
                            'alpha': alpha,
                            'beta': beta,
                            'momentum_20d': momentum_20d,
                            'strength_score': strength_score,
                            'volatility': volatility
                        })

                except:
                    continue

            # Create market-neutral pairs (long best, short worst)
            if long_candidates and short_candidates:
                # Sort by strength
                long_candidates.sort(key=lambda x: x['strength_score'], reverse=True)
                short_candidates.sort(key=lambda x: x['strength_score'])

                # Create up to 3 long/short pairs
                num_pairs = min(3, len(long_candidates), len(short_candidates))

                for i in range(num_pairs):
                    long_stock = long_candidates[i]
                    short_stock = short_candidates[i]

                    # Beta-neutral sizing (adjust for beta differences)
                    beta_ratio = short_stock['beta'] / long_stock['beta'] if long_stock['beta'] != 0 else 1.0

                    confidence = min(0.85,
                                   abs(long_stock['alpha']) / 20 * 0.25 +
                                   abs(short_stock['alpha']) / 20 * 0.25 +
                                   long_stock['momentum_20d'] / 20 * 0.15 +
                                   abs(short_stock['momentum_20d']) / 20 * 0.15 +
                                   0.20)

                    signals.append({
                        'symbol': f"{long_stock['symbol']}/{short_stock['symbol']}",
                        'action': 'MARKET_NEUTRAL',
                        'long': long_stock['symbol'],
                        'short': short_stock['symbol'],
                        'long_price': long_stock['price'],
                        'short_price': short_stock['price'],
                        'strategy': 'MARKET_NEUTRAL_LONG_SHORT',
                        'long_alpha': long_stock['alpha'],
                        'short_alpha': short_stock['alpha'],
                        'long_beta': long_stock['beta'],
                        'short_beta': short_stock['beta'],
                        'beta_ratio': beta_ratio,
                        'confidence': confidence,
                        'stop_loss': -5.0,  # % loss on combined position
                        'take_profit': 8.0,  # % gain on combined position
                        'timestamp': datetime.now()
                    })

        # Sort by confidence
        signals.sort(key=lambda x: x.get('confidence', 0), reverse=True)

        return signals[:12]  # Top 12 market-neutral opportunities

    def get_stats(self):
        """Return performance stats"""
        return self.stats
