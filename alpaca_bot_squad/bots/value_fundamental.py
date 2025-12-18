"""
Value & Fundamental Bot
Comprehensive fundamental and value-based strategies:
- Value Investing (undervalued stocks using P/E, P/B, P/S)
- Quality Factor (high ROE, low debt, stable earnings)
- Dividend Yield (high-quality dividend payers)
- Multi-Factor (combine value, momentum, size, quality)
- Sector Rotation (fundamental-based sector allocation)
"""

from datetime import datetime

import yfinance as yf


class ValueFundamental:
    """Fundamental analysis and value investing strategies"""

    def __init__(self, client):
        self.client = client
        self.name = "Value & Fundamental"

        # Comprehensive watchlist across all sectors
        self.watchlist = [
            # Mega cap value
            "AAPL", "MSFT", "GOOGL", "AMZN", "BRK-B", "JNJ", "XOM", "JPM",
            # Large cap value
            "WMT", "PG", "KO", "PEP", "MCD", "CVX", "BAC", "WFC",
            # Mid cap value
            "CAT", "DE", "HON", "MMM", "GE", "BA", "UNH", "HD",
            # Dividend aristocrats
            "JNJ", "PG", "KO", "MCD", "LOW", "TGT", "ABT", "MMM",
            # Quality growth
            "MSFT", "AAPL", "V", "MA", "NVDA", "GOOGL", "UNH", "LLY",
            # Financial value
            "JPM", "BAC", "WFC", "GS", "MS", "C", "USB", "PNC",
            # Energy value
            "XOM", "CVX", "COP", "SLB", "EOG", "MPC", "PSX", "VLO",
            # Industrial value
            "CAT", "DE", "HON", "UPS", "BA", "GE", "LMT", "RTX",
            # Healthcare value
            "JNJ", "UNH", "PFE", "ABBV", "MRK", "LLY", "TMO", "ABT",
            # Consumer staples
            "WMT", "PG", "KO", "PEP", "COST", "CL", "KMB", "GIS"
        ]

        # Remove duplicates
        self.watchlist = list(set(self.watchlist))

        self.stats = {'trades': 0, 'win_rate': 0.0, 'pnl': 0.0}

    def get_fundamental_data(self, ticker):
        """Extract comprehensive fundamental metrics"""
        try:
            info = ticker.info

            # Valuation metrics
            pe_ratio = info.get('trailingPE', info.get('forwardPE', None))
            pb_ratio = info.get('priceToBook', None)
            ps_ratio = info.get('priceToSalesTrailing12Months', None)
            peg_ratio = info.get('pegRatio', None)

            # Quality metrics
            roe = info.get('returnOnEquity', None)
            if roe: roe = roe * 100  # Convert to percentage

            profit_margin = info.get('profitMargins', None)
            if profit_margin: profit_margin = profit_margin * 100

            debt_to_equity = info.get('debtToEquity', None)
            current_ratio = info.get('currentRatio', None)

            # Growth metrics
            revenue_growth = info.get('revenueGrowth', None)
            if revenue_growth: revenue_growth = revenue_growth * 100

            earnings_growth = info.get('earningsGrowth', None)
            if earnings_growth: earnings_growth = earnings_growth * 100

            # Dividend metrics
            dividend_yield = info.get('dividendYield', None)
            if dividend_yield: dividend_yield = dividend_yield * 100

            payout_ratio = info.get('payoutRatio', None)
            if payout_ratio: payout_ratio = payout_ratio * 100

            # Size metrics
            market_cap = info.get('marketCap', None)

            # Analyst metrics
            target_price = info.get('targetMeanPrice', None)
            recommendation = info.get('recommendationKey', None)

            return {
                'pe': pe_ratio,
                'pb': pb_ratio,
                'ps': ps_ratio,
                'peg': peg_ratio,
                'roe': roe,
                'profit_margin': profit_margin,
                'debt_to_equity': debt_to_equity,
                'current_ratio': current_ratio,
                'revenue_growth': revenue_growth,
                'earnings_growth': earnings_growth,
                'dividend_yield': dividend_yield,
                'payout_ratio': payout_ratio,
                'market_cap': market_cap,
                'target_price': target_price,
                'recommendation': recommendation
            }
        except:
            return None

    def scan(self, capital):
        """Scan for value and fundamental opportunities"""
        signals = []

        # Collect fundamental data for all symbols
        fundamental_data = {}
        for symbol in self.watchlist:
            try:
                ticker = yf.Ticker(symbol)
                data = ticker.history(period="90d", interval="1d")

                if len(data) < 30:
                    continue

                current_price = data['Close'].iloc[-1]

                # Get fundamental metrics
                fundamentals = self.get_fundamental_data(ticker)
                if not fundamentals:
                    continue

                # Calculate price momentum for multi-factor
                price_change_20d = ((current_price / data['Close'].iloc[-21]) - 1) * 100 if len(data) >= 21 else 0
                price_change_60d = ((current_price / data['Close'].iloc[-61]) - 1) * 100 if len(data) >= 61 else 0

                # Volume
                volume_avg = data['Volume'].rolling(window=20).mean().iloc[-1]

                fundamental_data[symbol] = {
                    'ticker': ticker,
                    'price': current_price,
                    'fundamentals': fundamentals,
                    'momentum_20d': price_change_20d,
                    'momentum_60d': price_change_60d,
                    'volume_avg': volume_avg
                }
            except:
                continue

        # === STRATEGY 1: VALUE INVESTING ===
        # Classic value: Low P/E, P/B, P/S ratios
        for symbol, data in fundamental_data.items():
            f = data['fundamentals']
            price = data['price']

            # Value criteria
            pe = f.get('pe')
            pb = f.get('pb')
            ps = f.get('ps')

            if pe and pb and ps:
                # Compare to market (S&P 500 avg: P/E ~20, P/B ~4, P/S ~3)
                pe_discount = max(0, (20 - pe) / 20 * 100) if pe > 0 else 0
                pb_discount = max(0, (4 - pb) / 4 * 100) if pb > 0 else 0
                ps_discount = max(0, (3 - ps) / 3 * 100) if ps > 0 else 0

                avg_discount = (pe_discount + pb_discount + ps_discount) / 3

                # Value criteria: All ratios below market average
                if pe < 20 and pb < 4 and ps < 3 and avg_discount > 15:
                    # Additional quality check
                    roe = f.get('roe', 0)
                    debt_to_equity = f.get('debt_to_equity', 999)

                    quality_score = 0
                    if roe and roe > 10:
                        quality_score += 0.3
                    if debt_to_equity and debt_to_equity < 100:
                        quality_score += 0.2

                    confidence = min(0.88,
                                   avg_discount / 100 * 0.40 +  # Value discount
                                   quality_score +                # Quality bonus
                                   0.15)                          # Base

                    signals.append({
                        'symbol': symbol,
                        'action': 'BUY',
                        'strategy': 'VALUE_INVESTING',
                        'price': price,
                        'pe_ratio': pe,
                        'pb_ratio': pb,
                        'ps_ratio': ps,
                        'avg_discount': avg_discount,
                        'roe': roe,
                        'confidence': confidence,
                        'stop_loss': price * 0.92,  # 8% stop
                        'take_profit': price * 1.25,  # 25% target (value realization)
                        'timestamp': datetime.now()
                    })

        # === STRATEGY 2: QUALITY FACTOR ===
        # High ROE, low debt, stable earnings
        for symbol, data in fundamental_data.items():
            f = data['fundamentals']
            price = data['price']

            roe = f.get('roe')
            debt_to_equity = f.get('debt_to_equity')
            profit_margin = f.get('profit_margin')
            current_ratio = f.get('current_ratio')

            if roe and debt_to_equity is not None and profit_margin:
                # Quality criteria
                high_roe = roe > 15  # Strong profitability
                low_debt = debt_to_equity < 80  # Conservative balance sheet
                good_margin = profit_margin > 10  # Solid margins
                good_liquidity = current_ratio and current_ratio > 1.2

                quality_count = sum([high_roe, low_debt, good_margin, good_liquidity])

                if quality_count >= 3:  # At least 3 of 4 quality metrics
                    # Quality score
                    quality_score = (
                        min(roe / 30, 1.0) * 0.30 +  # ROE contribution
                        (1 - min(debt_to_equity / 100, 1.0)) * 0.25 +  # Low debt bonus
                        min(profit_margin / 20, 1.0) * 0.20 +  # Margin contribution
                        0.25  # Base
                    )

                    confidence = min(0.85, quality_score)

                    signals.append({
                        'symbol': symbol,
                        'action': 'BUY',
                        'strategy': 'QUALITY_FACTOR',
                        'price': price,
                        'roe': roe,
                        'debt_to_equity': debt_to_equity,
                        'profit_margin': profit_margin,
                        'current_ratio': current_ratio,
                        'quality_count': quality_count,
                        'confidence': confidence,
                        'stop_loss': price * 0.90,  # 10% stop
                        'take_profit': price * 1.30,  # 30% target (quality premium)
                        'timestamp': datetime.now()
                    })

        # === STRATEGY 3: DIVIDEND YIELD ===
        # High-quality dividend payers
        for symbol, data in fundamental_data.items():
            f = data['fundamentals']
            price = data['price']

            div_yield = f.get('dividend_yield')
            payout_ratio = f.get('payout_ratio')
            roe = f.get('roe')

            if div_yield and payout_ratio:
                # Dividend criteria
                attractive_yield = div_yield > 2.5  # Above market average
                sustainable_payout = payout_ratio < 75  # Sustainable

                if attractive_yield and sustainable_payout:
                    # Dividend quality score
                    yield_score = min(div_yield / 6, 1.0) * 0.35  # Cap at 6% yield
                    sustainability = (1 - payout_ratio / 100) * 0.25
                    quality = min(roe / 20, 1.0) * 0.20 if roe else 0

                    confidence = min(0.82,
                                   yield_score + sustainability + quality + 0.20)

                    signals.append({
                        'symbol': symbol,
                        'action': 'BUY',
                        'strategy': 'DIVIDEND_YIELD',
                        'price': price,
                        'dividend_yield': div_yield,
                        'payout_ratio': payout_ratio,
                        'roe': roe,
                        'confidence': confidence,
                        'stop_loss': price * 0.88,  # 12% stop (dividend stocks less volatile)
                        'take_profit': price * 1.20,  # 20% target + dividends
                        'timestamp': datetime.now()
                    })

        # === STRATEGY 4: MULTI-FACTOR ===
        # Combine value, momentum, quality, size
        for symbol, data in fundamental_data.items():
            f = data['fundamentals']
            price = data['price']

            # Factor scores (0-100 each)
            factor_scores = {}

            # Value factor
            pe = f.get('pe')
            if pe and pe > 0:
                value_score = max(0, 100 - (pe / 25 * 100))  # Lower P/E = higher score
                factor_scores['value'] = value_score

            # Momentum factor
            momentum = data['momentum_60d']
            momentum_score = min(max(momentum + 50, 0), 100)  # -50% to +50% → 0-100
            factor_scores['momentum'] = momentum_score

            # Quality factor
            roe = f.get('roe')
            if roe:
                quality_score = min(roe / 30 * 100, 100)  # 30% ROE = 100 score
                factor_scores['quality'] = quality_score

            # Size factor (prefer mid-cap)
            market_cap = f.get('market_cap')
            if market_cap:
                # Mid-cap sweet spot: $2B - $50B
                if 2e9 <= market_cap <= 50e9:
                    size_score = 80
                elif 50e9 < market_cap <= 200e9:
                    size_score = 60
                else:
                    size_score = 40
                factor_scores['size'] = size_score

            # Need at least 3 factors
            if len(factor_scores) >= 3:
                # Composite factor score
                composite = sum(factor_scores.values()) / len(factor_scores)

                if composite > 65:  # Strong multi-factor score
                    confidence = min(0.87,
                                   composite / 100 * 0.60 +  # Factor composite
                                   0.25)                      # Base

                    signals.append({
                        'symbol': symbol,
                        'action': 'BUY',
                        'strategy': 'MULTI_FACTOR',
                        'price': price,
                        'composite_score': composite,
                        'factor_scores': factor_scores,
                        'confidence': confidence,
                        'stop_loss': price * 0.90,  # 10% stop
                        'take_profit': price * 1.35,  # 35% target
                        'timestamp': datetime.now()
                    })

        # === STRATEGY 5: FUNDAMENTAL SECTOR ROTATION ===
        # Allocate to sectors with best fundamentals

        # Define sector mappings
        sector_map = {
            'Technology': ['AAPL', 'MSFT', 'GOOGL', 'NVDA'],
            'Financials': ['JPM', 'BAC', 'WFC', 'GS', 'MS', 'C'],
            'Energy': ['XOM', 'CVX', 'COP', 'SLB'],
            'Industrials': ['CAT', 'DE', 'HON', 'BA', 'GE'],
            'Healthcare': ['JNJ', 'UNH', 'PFE', 'ABBV', 'MRK', 'LLY'],
            'Consumer Staples': ['WMT', 'PG', 'KO', 'PEP', 'COST']
        }

        # Calculate sector scores
        sector_scores = {}
        for sector, symbols in sector_map.items():
            sector_metrics = []
            for symbol in symbols:
                if symbol in fundamental_data:
                    data = fundamental_data[symbol]
                    f = data['fundamentals']

                    # Sector score components
                    roe = f.get('roe', 0)
                    revenue_growth = f.get('revenue_growth', 0)
                    profit_margin = f.get('profit_margin', 0)
                    momentum = data['momentum_60d']

                    sector_score = (
                        (roe / 30 * 100 if roe else 0) * 0.30 +
                        (revenue_growth if revenue_growth else 0) * 0.25 +
                        (profit_margin / 20 * 100 if profit_margin else 0) * 0.20 +
                        (momentum + 50 if momentum else 50) * 0.25
                    )

                    sector_metrics.append(sector_score)

            if sector_metrics:
                sector_scores[sector] = sum(sector_metrics) / len(sector_metrics)

        # Find top 2 sectors
        if sector_scores:
            sorted_sectors = sorted(sector_scores.items(), key=lambda x: x[1], reverse=True)
            top_sectors = sorted_sectors[:2]

            for sector, score in top_sectors:
                if score > 60:  # Strong sector fundamentals
                    # Pick best stock from sector
                    best_symbol = None
                    best_score = 0

                    for symbol in sector_map[sector]:
                        if symbol in fundamental_data:
                            data = fundamental_data[symbol]
                            f = data['fundamentals']

                            # Individual score
                            roe = f.get('roe', 0)
                            pe = f.get('pe', 999)

                            individual_score = (roe / 30 * 50 if roe else 0) + (100 - min(pe, 30) / 30 * 50 if pe else 0)

                            if individual_score > best_score:
                                best_score = individual_score
                                best_symbol = symbol

                    if best_symbol:
                        data = fundamental_data[best_symbol]
                        confidence = min(0.84,
                                       score / 100 * 0.50 +  # Sector strength
                                       best_score / 100 * 0.25 +
                                       0.15)

                        signals.append({
                            'symbol': best_symbol,
                            'action': 'BUY',
                            'strategy': 'SECTOR_ROTATION',
                            'price': data['price'],
                            'sector': sector,
                            'sector_score': score,
                            'individual_score': best_score,
                            'confidence': confidence,
                            'stop_loss': data['price'] * 0.90,  # 10% stop
                            'take_profit': data['price'] * 1.30,  # 30% target
                            'timestamp': datetime.now()
                        })

        # Sort by confidence
        signals.sort(key=lambda x: x.get('confidence', 0), reverse=True)

        return signals[:10]  # Top 10 fundamental opportunities

    def get_stats(self):
        """Return performance stats"""
        return self.stats
