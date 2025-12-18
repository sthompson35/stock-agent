import time
from datetime import datetime, timedelta
from typing import Any, Dict, List, Optional

import feedparser
import pandas as pd
import requests

from config.logging_config import get_logger
from config.settings import NEWS_API_KEY

logger = get_logger(__name__)


class NewsScraper:
    """Scrape news articles from various sources"""

    def __init__(self):
        self.news_api_key = NEWS_API_KEY
        self.base_url = "https://newsapi.org/v2"

    def get_news_api_articles(
        self,
        query: str,
        from_date: datetime = None,
        to_date: datetime = None,
        language: str = "en",
        sort_by: str = "relevancy",
    ) -> List[Dict[str, Any]]:
        """Fetch articles from News API"""
        if not self.news_api_key:
            logger.warning("News API key not configured")
            return []

        try:
            params = {
                "q": query,
                "apiKey": self.news_api_key,
                "language": language,
                "sortBy": sort_by,
                "pageSize": 100,
            }

            if from_date:
                params["from"] = from_date.strftime("%Y-%m-%d")
            if to_date:
                params["to"] = to_date.strftime("%Y-%m-%d")

            url = f"{self.base_url}/everything"
            response = requests.get(url, params=params)
            response.raise_for_status()

            data = response.json()
            articles = data.get("articles", [])

            logger.info(f"Fetched {len(articles)} articles for query: {query}")
            return articles

        except Exception as e:
            logger.error(f"Error fetching News API articles: {str(e)}")
            return []

    def get_top_headlines(
        self, country: str = "us", category: str = None
    ) -> List[Dict[str, Any]]:
        """Fetch top headlines from News API"""
        if not self.news_api_key:
            logger.warning("News API key not configured")
            return []

        try:
            params = {"apiKey": self.news_api_key, "country": country, "pageSize": 100}

            if category:
                params["category"] = category

            url = f"{self.base_url}/top-headlines"
            response = requests.get(url, params=params)
            response.raise_for_status()

            data = response.json()
            articles = data.get("articles", [])

            logger.info(f"Fetched {len(articles)} top headlines")
            return articles

        except Exception as e:
            logger.error(f"Error fetching top headlines: {str(e)}")
            return []

    def get_rss_feed(
        self, rss_url: str, max_articles: int = 50
    ) -> List[Dict[str, Any]]:
        """Parse RSS feed"""
        try:
            feed = feedparser.parse(rss_url)
            articles = []

            for entry in feed.entries[:max_articles]:
                article = {
                    "title": entry.title,
                    "content": getattr(entry, "summary", ""),
                    "url": entry.link,
                    "source": (
                        feed.feed.title if hasattr(feed.feed, "title") else "RSS Feed"
                    ),
                    "published_at": self._parse_rss_date(entry),
                    "author": getattr(entry, "author", ""),
                }
                articles.append(article)

            logger.info(f"Fetched {len(articles)} articles from RSS feed")
            return articles

        except Exception as e:
            logger.error(f"Error parsing RSS feed {rss_url}: {str(e)}")
            return []

    def _parse_rss_date(self, entry) -> Optional[datetime]:
        """Parse RSS date formats"""
        date_fields = ["published", "pubDate", "updated", "created"]

        for field in date_fields:
            if hasattr(entry, field):
                try:
                    return pd.to_datetime(getattr(entry, field))
                except:
                    continue

        return datetime.utcnow()

    def get_financial_news_sources(self) -> List[str]:
        """Get RSS URLs for financial news sources"""
        return [
            "https://feeds.finance.yahoo.com/rss/2.0/headline?s=AAPL&region=US&lang=en-US",
            "https://www.investing.com/rss/news.rss",
            "https://feeds.marketwatch.com/marketwatch/marketpulse/",
            "https://feeds.bloomberg.com/markets/news.rss",
            "https://feeds.reuters.com/reuters/businessNews",
            "https://feeds.reuters.com/reuters/companyNews",
        ]

    def search_stock_news(
        self, symbol: str, days_back: int = 7
    ) -> List[Dict[str, Any]]:
        """Search for news related to a specific stock"""
        from_date = datetime.utcnow() - timedelta(days=days_back)

        # Search using News API
        articles = self.get_news_api_articles(
            query=symbol, from_date=from_date, sort_by="relevancy"
        )

        # Also try RSS feeds
        rss_articles = []
        for rss_url in self.get_financial_news_sources():
            rss_articles.extend(self.get_rss_feed(rss_url, max_articles=20))

        # Filter RSS articles by symbol
        filtered_rss = [
            article
            for article in rss_articles
            if symbol.upper() in article["title"].upper()
            or symbol.upper() in article["content"].upper()
        ]

        all_articles = articles + filtered_rss
        logger.info(f"Found {len(all_articles)} articles for {symbol}")
        return all_articles

    def get_market_news(self, days_back: int = 1) -> List[Dict[str, Any]]:
        """Get general market news"""
        from_date = datetime.utcnow() - timedelta(days=days_back)

        queries = ["stock market", "financial markets", "economy"]

        all_articles = []
        for query in queries:
            articles = self.get_news_api_articles(
                query=query, from_date=from_date, sort_by="publishedAt"
            )
            all_articles.extend(articles)
            time.sleep(1)  # Rate limiting

        logger.info(f"Fetched {len(all_articles)} market news articles")
        return all_articles
