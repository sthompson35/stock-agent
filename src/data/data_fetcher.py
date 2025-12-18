from datetime import datetime, timedelta
from typing import Any, Dict, List, Optional

import pandas as pd
from database.db_manager import DatabaseManager

from config.logging_config import get_logger

from .market_data import MarketData
from .news_scraper import NewsScraper
from .sentiment_analyzer import SentimentAnalyzer

logger = get_logger(__name__)


class DataFetcher:
    """Unified interface for fetching all types of data with caching"""

    def __init__(self, cache_ttl_minutes: int = None):
        self.market_data = MarketData()
        self.news_scraper = NewsScraper()
        self.sentiment_analyzer = SentimentAnalyzer()
        self.db_manager = DatabaseManager()

        # Get cache settings from config
        try:
            from config.settings import settings
            cache_ttl_minutes = cache_ttl_minutes or settings.cache_ttl_minutes
            self.enable_caching = settings.enable_caching
        except ImportError:
            cache_ttl_minutes = cache_ttl_minutes or 15
            self.enable_caching = True

        # Simple in-memory cache
        self._cache = {}
        self._cache_ttl = timedelta(minutes=cache_ttl_minutes)

    def _get_cache_key(self, func_name: str, *args, **kwargs) -> str:
        """Generate cache key from function name and arguments"""
        key_parts = [func_name]
        key_parts.extend(str(arg) for arg in args)
        key_parts.extend(f"{k}:{v}" for k, v in sorted(kwargs.items()))
        return "|".join(key_parts)

    def _get_cached_result(self, key: str):
        """Get result from cache if valid"""
        if key in self._cache:
            cached_time, result = self._cache[key]
            if datetime.now() - cached_time < self._cache_ttl:
                logger.debug(f"Cache hit for {key}")
                return result
            else:
                # Expired, remove from cache
                del self._cache[key]
        return None

    def _set_cached_result(self, key: str, result):
        """Store result in cache"""
        self._cache[key] = (datetime.now(), result)
        logger.debug(f"Cached result for {key}")

    def fetch_stock_data(
        self,
        symbol: str,
        source: str = "yahoo",
        period: str = "2y",
        interval: str = "1d",
        use_cache: bool = True,
    ) -> pd.DataFrame:
        """Fetch stock price data with optional caching"""
        symbol = symbol.upper()

        # Check cache first
        if use_cache and self.enable_caching:
            cache_key = self._get_cache_key("fetch_stock_data", symbol, source, period, interval)
            cached_result = self._get_cached_result(cache_key)
            if cached_result is not None:
                return cached_result

        if source == "yahoo":
            df = self.market_data.get_stock_data_yahoo(symbol, period, interval)
        elif source == "alpha_vantage":
            df = self.market_data.get_stock_data_alpha_vantage(symbol)
        else:
            logger.error(f"Unknown data source: {source}")
            return pd.DataFrame()

        if not df.empty:
            # Store in database
            stock = self.db_manager.get_stock(symbol)
            if not stock:
                company_info = self.market_data.get_company_info(symbol)
                stock = self.db_manager.add_stock(
                    symbol=symbol,
                    name=company_info.get("name"),
                    sector=company_info.get("sector"),
                    industry=company_info.get("industry"),
                    exchange=company_info.get("exchange"),
                )

            self.db_manager.add_stock_prices(stock.id, df)

        # Cache the result
        if use_cache and self.enable_caching and not df.empty:
            self._set_cached_result(cache_key, df)

        return df

    def fetch_fundamental_data(self, symbol: str) -> Dict[str, Any]:
        """Fetch fundamental data for a stock"""
        symbol = symbol.upper()

        fundamentals = self.market_data.get_fundamental_data(symbol)

        if fundamentals:
            stock = self.db_manager.get_stock(symbol)
            if stock:
                self.db_manager.add_fundamental_data(stock.id, fundamentals)

        return fundamentals

    def fetch_news_and_sentiment(
        self, symbol: str, days_back: int = 7
    ) -> List[Dict[str, Any]]:
        """Fetch news and analyze sentiment"""
        symbol = symbol.upper()

        # Get news articles
        articles = self.news_scraper.search_stock_news(symbol, days_back)

        if not articles:
            return []

        # Analyze sentiment
        sentiment_analyses = self.sentiment_analyzer.analyze_multiple_articles(articles)

        # Store in database
        stock = self.db_manager.get_stock(symbol)
        if stock:
            for i, analysis in enumerate(sentiment_analyses):
                article = articles[i]
                self.db_manager.add_news_article(
                    stock_id=stock.id,
                    title=article.get("title"),
                    content=article.get("content") or article.get("description"),
                    url=article.get("url"),
                    source=(
                        article.get("source", {}).get("name")
                        if isinstance(article.get("source"), dict)
                        else article.get("source")
                    ),
                    published_at=pd.to_datetime(
                        article.get("publishedAt") or article.get("published_at")
                    ),
                    sentiment_score=analysis.get("combined_score"),
                    relevance_score=analysis.get("confidence", 0.5),
                )

        # Combine news with sentiment analysis
        results = []
        for article, analysis in zip(articles, sentiment_analyses):
            result = {**article, **analysis}
            results.append(result)

        logger.info(f"Fetched and analyzed {len(results)} news articles for {symbol}")
        return results

    def fetch_intraday_data(self, symbol: str, interval: str = "5m") -> pd.DataFrame:
        """Fetch intraday data"""
        return self.market_data.get_intraday_data(symbol, interval)

    def fetch_options_data(self, symbol: str) -> Dict[str, Any]:
        """Fetch options data"""
        return self.market_data.get_options_data(symbol)

    def fetch_market_overview(self) -> Dict[str, Any]:
        """Fetch market overview data"""
        indices = self.market_data.get_market_indices()
        market_news = self.news_scraper.get_market_news(days_back=1)

        # Analyze sentiment of market news
        if market_news:
            sentiment_analyses = self.sentiment_analyzer.analyze_multiple_articles(
                market_news
            )
            sentiment_summary = self.sentiment_analyzer.get_sentiment_summary(
                sentiment_analyses
            )
        else:
            sentiment_summary = {}

        return {
            "indices": indices,
            "market_news_count": len(market_news),
            "market_sentiment": sentiment_summary,
            "timestamp": datetime.utcnow(),
        }

    def update_all_stocks(self, symbols: List[str], force_update: bool = False):
        """Update data for multiple stocks"""
        logger.info(f"Starting update for {len(symbols)} stocks")

        for symbol in symbols:
            try:
                # Check if we need to update (simple check - update if no data in last 24h)
                if not force_update:
                    stock = self.db_manager.get_stock(symbol)
                    if stock:
                        last_price = (
                            self.db_manager.get_session()
                            .query(self.db_manager.models.StockPrice)
                            .filter(
                                self.db_manager.models.StockPrice.stock_id == stock.id
                            )
                            .order_by(self.db_manager.models.StockPrice.date.desc())
                            .first()
                        )

                        if (
                            last_price
                            and (datetime.utcnow() - last_price.date).days < 1
                        ):
                            logger.debug(f"Skipping {symbol} - data is recent")
                            continue

                # Fetch and store data
                self.fetch_stock_data(symbol)
                self.fetch_fundamental_data(symbol)
                self.fetch_news_and_sentiment(symbol, days_back=1)

                logger.info(f"Updated data for {symbol}")

            except Exception as e:
                logger.error(f"Error updating {symbol}: {str(e)}")
                continue

        logger.info("Completed stock data updates")

    def get_historical_data(
        self, symbol: str, start_date: datetime = None, end_date: datetime = None
    ) -> pd.DataFrame:
        """Get historical data from database"""
        stock = self.db_manager.get_stock(symbol)
        if not stock:
            logger.warning(f"No data found for {symbol}")
            return pd.DataFrame()

        return self.db_manager.get_stock_prices(stock.id, start_date, end_date)

    def get_fundamentals_history(self, symbol: str) -> List[Dict[str, Any]]:
        """Get fundamental data history"""
        stock = self.db_manager.get_stock(symbol)
        if not stock:
            return []

        # This would need to be implemented in db_manager
        # For now, return empty list
        return []

    def get_news_sentiment_history(
        self, symbol: str, days_back: int = 30
    ) -> List[Dict[str, Any]]:
        """Get news and sentiment history"""
        stock = self.db_manager.get_stock(symbol)
        if not stock:
            return []

        news_articles = self.db_manager.get_recent_news(stock.id, days_back)

        results = []
        for article in news_articles:
            results.append(
                {
                    "title": article.title,
                    "content": article.content,
                    "url": article.url,
                    "source": article.source,
                    "published_at": article.published_at,
                    "sentiment_score": article.sentiment_score,
                    "relevance_score": article.relevance_score,
                }
            )

        return results

    def search_stocks(self, query: str) -> List[Dict[str, str]]:
        """Search for stocks by name or symbol"""
        # This is a simplified implementation
        # In a real system, you'd use a stock search API
        stocks = self.db_manager.get_all_stocks()

        results = []
        query_lower = query.lower()

        for stock in stocks:
            if query_lower in stock.symbol.lower() or (
                stock.name and query_lower in stock.name.lower()
            ):
                results.append(
                    {
                        "symbol": stock.symbol,
                        "name": stock.name,
                        "sector": stock.sector,
                        "exchange": stock.exchange,
                    }
                )

        return results[:10]  # Limit results

    def get_fundamental_data(self, symbol: str) -> Optional[Dict[str, Any]]:
        """Get fundamental data for a symbol"""
        try:
            symbol = symbol.upper()

            # Try to get from database first
            stock = self.db_manager.get_stock(symbol)
            if stock and stock.fundamental_data:
                return {
                    "market_cap": stock.fundamental_data.market_cap,
                    "pe_ratio": stock.fundamental_data.pe_ratio,
                    "pb_ratio": stock.fundamental_data.pb_ratio,
                    "debt_to_equity": stock.fundamental_data.debt_to_equity,
                    "roe": stock.fundamental_data.roe,
                    "revenue": stock.fundamental_data.revenue,
                    "net_income": stock.fundamental_data.net_income,
                }

            # Fetch from external source
            fundamental_data = self.market_data.get_fundamental_data(symbol)
            if fundamental_data:
                # Store in database
                if stock:
                    self.db_manager.add_fundamental_data(stock.id, fundamental_data)
                return fundamental_data

            # Return mock data for testing
            logger.warning(
                f"No fundamental data found for {symbol}, returning mock data"
            )
            return {
                "market_cap": 1000000000,
                "pe_ratio": 15.5,
                "pb_ratio": 2.1,
                "debt_to_equity": 0.5,
                "roe": 0.12,
                "revenue": 50000000,
                "net_income": 6000000,
            }

        except Exception as e:
            logger.error(f"Error fetching fundamental data for {symbol}: {str(e)}")
            return None

    def get_sentiment_data(self, symbol: str) -> Optional[Dict[str, Any]]:
        """Get sentiment data for a symbol"""
        try:
            symbol = symbol.upper()

            # Try to get from database first
            # For now, return mock sentiment data
            logger.info(f"Returning mock sentiment data for {symbol}")

            return {
                "symbol": symbol,
                "sentiment_score": 0.5,  # Neutral sentiment
                "news_count": 10,
                "positive_mentions": 5,
                "negative_mentions": 3,
                "neutral_mentions": 2,
                "timestamp": datetime.utcnow(),
            }

        except Exception as e:
            logger.error(f"Error fetching sentiment data for {symbol}: {str(e)}")
            return None

    def update_all_data(self, symbols: Optional[List[str]] = None) -> Dict[str, Any]:
        """Update data for all tracked symbols or specified symbols

        Args:
            symbols: Optional list of symbols to update. If None, updates watchlist.

        Returns:
            Dict with update status and any errors
        """
        try:
            if symbols is None:
                # Get symbols from watchlist or use default
                symbols = ["AAPL", "MSFT", "GOOGL"]  # Default symbols

            results = {
                "updated": [],
                "failed": [],
                "timestamp": datetime.utcnow()
            }

            for symbol in symbols:
                try:
                    # Fetch stock data
                    df = self.fetch_stock_data(symbol, period="1mo")
                    if not df.empty:
                        results["updated"].append(symbol)
                    else:
                        results["failed"].append(symbol)
                except Exception as e:
                    logger.error(f"Error updating data for {symbol}: {str(e)}")
                    results["failed"].append(symbol)

            logger.info(f"Data update complete: {len(results['updated'])} succeeded, {len(results['failed'])} failed")
            return results

        except Exception as e:
            logger.error(f"Error in update_all_data: {str(e)}")
            return {"error": str(e), "updated": [], "failed": []}
