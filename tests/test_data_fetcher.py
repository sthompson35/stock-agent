#!/usr/bin/env python3
"""
Unit tests for data fetching components
"""

import sys
import unittest
from pathlib import Path
from unittest.mock import Mock, patch

import pandas as pd

# Add src to path
sys.path.insert(0, str(Path(__file__).parent / 'src'))

from data import DataFetcher, MarketData, NewsScraper, SentimentAnalyzer


class TestDataFetcher(unittest.TestCase):
    """Test cases for DataFetcher class"""

    def setUp(self):
        """Set up test fixtures"""
        self.fetcher = DataFetcher()

    def test_initialization(self):
        """Test data fetcher initialization"""
        self.assertIsNotNone(self.fetcher.market_data)
        self.assertIsNotNone(self.fetcher.news_scraper)
        self.assertIsNotNone(self.fetcher.sentiment_analyzer)
        self.assertIsNotNone(self.fetcher.db_manager)

    @patch('data.data_fetcher.DatabaseManager')
    def test_update_all_stocks(self, mock_db):
        """Test updating all stocks"""
        mock_db_instance = Mock()
        mock_db.return_value = mock_db_instance

        symbols = ['AAPL', 'MSFT']
        result = self.fetcher.update_all_stocks(symbols)

        # The method returns None, so we can't assert True
        # Just check it doesn't raise an exception
        self.assertIsNone(result)

    def test_get_historical_data(self):
        """Test getting historical data"""
        # Mock data
        mock_data = pd.DataFrame({
            'date': pd.date_range('2023-01-01', periods=5),
            'close': [100, 101, 102, 103, 104]
        })

        # Mock the db_manager methods
        with patch.object(self.fetcher.db_manager, 'get_stock') as mock_get_stock:
            with patch.object(self.fetcher.db_manager, 'get_stock_prices') as mock_get_prices:
                mock_stock = Mock()
                mock_stock.id = 1
                mock_get_stock.return_value = mock_stock
                mock_get_prices.return_value = mock_data

                result = self.fetcher.get_historical_data('AAPL')

                self.assertIsInstance(result, pd.DataFrame)
                self.assertEqual(len(result), 5)
                mock_get_stock.assert_called_once_with('AAPL')
                mock_get_prices.assert_called_once_with(1, None, None)

    def test_get_fundamental_data(self):
        """Test getting fundamental data"""
        # Mock the db_manager's get_stock method
        with patch.object(self.fetcher.db_manager, 'get_stock', return_value=None):
            mock_data = {
                'market_cap': 2000000000,
                'pe_ratio': 25.5,
                'pb_ratio': 3.2
            }
            # Mock the market_data call
            with patch.object(self.fetcher.market_data, 'get_fundamental_data', return_value=mock_data):
                result = self.fetcher.get_fundamental_data('AAPL')

        self.assertIsInstance(result, dict)
        self.assertEqual(result['market_cap'], 2000000000)

class TestMarketData(unittest.TestCase):
    """Test cases for MarketData class"""

    def setUp(self):
        """Set up test fixtures"""
        self.market_data = MarketData()

    @patch('data.market_data.yf')
    def test_get_stock_data_yahoo(self, mock_yf):
        """Test getting stock data from Yahoo Finance"""
        # Mock ticker
        mock_ticker = Mock()
        mock_yf.Ticker.return_value = mock_ticker

        # Mock data with proper structure
        mock_data = pd.DataFrame({
            'Open': [100, 101, 102],
            'High': [105, 106, 107],
            'Low': [95, 96, 97],
            'Close': [102, 103, 104],
            'Volume': [1000000, 1100000, 1200000],
            'Adj Close': [102, 103, 104]
        }, index=pd.date_range('2023-01-01', periods=3))

        mock_ticker.history.return_value = mock_data

        result = self.market_data.get_stock_data_yahoo('AAPL')

        self.assertIsInstance(result, pd.DataFrame)
        self.assertIn('open', result.columns)
        self.assertEqual(len(result), 3)
        self.assertIn('close', result.columns)
        self.assertEqual(len(result), 3)

    @patch('data.market_data.requests.get')
    def test_get_stock_data_alpha_vantage(self, mock_get):
        """Test getting stock data from Alpha Vantage"""
        # Mock response
        mock_response = Mock()
        mock_response.json.return_value = {
            'Time Series (Daily)': {
                '2023-01-03': {
                    '1. open': '100.00',
                    '2. high': '105.00',
                    '3. low': '95.00',
                    '4. close': '102.00',
                    '5. adjusted close': '102.00',
                    '6. volume': '1000000'
                },
                '2023-01-02': {
                    '1. open': '101.00',
                    '2. high': '106.00',
                    '3. low': '96.00',
                    '4. close': '103.00',
                    '5. adjusted close': '103.00',
                    '6. volume': '1100000'
                }
            }
        }
        mock_get.return_value = mock_response

        result = self.market_data.get_stock_data_alpha_vantage('AAPL')

        self.assertIsInstance(result, pd.DataFrame)
        self.assertIn('open', result.columns)
        self.assertIn('close', result.columns)
        self.assertEqual(len(result), 2)

    @patch('data.market_data.yf.Ticker')
    def test_get_fundamental_data(self, mock_ticker):
        """Test getting fundamental data"""
        # Mock ticker
        mock_ticker_instance = Mock()
        mock_ticker.return_value = mock_ticker_instance
        mock_ticker_instance.info = {
            'marketCap': 2000000000000,
            'trailingPE': 25.50,
            'priceToBook': 3.20,
            'debtToEquity': 1.5,
            'returnOnEquity': 0.50,
            'returnOnAssets': 0.15,
            'totalRevenue': 100000000000,
            'netIncomeToCommon': 25000000000,
            'trailingEps': 5.00,
            'dividendYield': 0.005,
            'beta': 1.20
        }

        result = self.market_data.get_fundamental_data('AAPL')

        self.assertIsInstance(result, dict)
        self.assertEqual(result['market_cap'], 2000000000000)
        self.assertEqual(result['pe_ratio'], 25.50)

    def test_get_intraday_data(self):
        """Test getting intraday data"""
        with patch('data.market_data.yf.Ticker') as mock_ticker:
            mock_ticker_instance = Mock()
            mock_ticker.return_value = mock_ticker_instance
            
            # Mock the history method to return data
            mock_df = pd.DataFrame({
                'Datetime': pd.date_range('2023-01-01 09:30:00', periods=2, freq='5min'),
                'Open': [100, 101],
                'High': [105, 106],
                'Low': [95, 96],
                'Close': [102, 103],
                'Volume': [1000000, 1100000],
                'Adj Close': [102, 103]
            })
            mock_ticker_instance.history.return_value = mock_df

            result = self.market_data.get_intraday_data('AAPL', '5min')

            self.assertIsInstance(result, pd.DataFrame)
            self.assertIn('open', result.columns)
            self.assertIn('close', result.columns)
            self.assertEqual(len(result), 2)

class TestNewsScraper(unittest.TestCase):
    """Test cases for NewsScraper class"""

    def setUp(self):
        """Set up test fixtures"""
        self.scraper = NewsScraper()

    @patch('data.news_scraper.requests.get')
    def test_get_news_api_articles(self, mock_get):
        """Test getting news from News API"""
        # Mock response
        mock_response = Mock()
        mock_response.json.return_value = {
            'articles': [
                {
                    'title': 'Apple Stock Rises',
                    'description': 'Apple stock increased by 5%',
                    'publishedAt': '2023-01-01T10:00:00Z',
                    'url': 'https://example.com/article1',
                    'source': {'name': 'Financial Times'}
                },
                {
                    'title': 'Tech Stocks Performance',
                    'description': 'Technology sector shows growth',
                    'publishedAt': '2023-01-02T11:00:00Z',
                    'url': 'https://example.com/article2',
                    'source': {'name': 'Bloomberg'}
                }
            ]
        }
        mock_get.return_value = mock_response

        articles = self.scraper.get_news_api_articles('AAPL')

        self.assertIsInstance(articles, list)
        self.assertEqual(len(articles), 2)
        self.assertIn('title', articles[0])
        self.assertIn('description', articles[0])
        self.assertIn('publishedAt', articles[0])

    @patch('data.news_scraper.feedparser.parse')
    def test_get_rss_feed(self, mock_parse):
        """Test getting news from RSS feed"""
        # Mock feed
        mock_feed = Mock()
        
        # Mock entry as object with attributes
        mock_entry = Mock()
        mock_entry.title = 'Apple News'
        mock_entry.summary = 'Latest Apple updates'
        mock_entry.published = 'Mon, 01 Jan 2023 10:00:00 GMT'
        mock_entry.link = 'https://example.com/rss1'
        
        mock_feed.entries = [mock_entry]
        mock_parse.return_value = mock_feed

        articles = self.scraper.get_rss_feed('https://example.com/rss')

        self.assertIsInstance(articles, list)
        self.assertEqual(len(articles), 1)
        self.assertIn('title', articles[0])

    def test_search_stock_news(self):
        """Test searching stock news"""
        with patch.object(self.scraper, 'get_news_api_articles') as mock_api:
            with patch.object(self.scraper, 'get_rss_feed') as mock_rss:
                mock_api.return_value = [{'title': 'Apple news', 'content': 'Apple content'}]
                mock_rss.return_value = [{'title': 'Tech news', 'content': 'Tech content'}]

                results = self.scraper.search_stock_news('AAPL')

                self.assertIsInstance(results, list)
                self.assertGreater(len(results), 0)

class TestSentimentAnalyzer(unittest.TestCase):
    """Test cases for SentimentAnalyzer class"""

    def setUp(self):
        """Set up test fixtures"""
        self.analyzer = SentimentAnalyzer()

    def test_analyze_text_textblob(self):
        """Test sentiment analysis with TextBlob"""
        text = "Apple stock is performing very well and shows great potential"

        result = self.analyzer.analyze_textblob(text)

        self.assertIsInstance(result, dict)
        self.assertIn('polarity', result)
        self.assertIn('subjectivity', result)
        self.assertGreater(result['polarity'], 0)  # Should be positive

    def test_analyze_text_vader(self):
        """Test sentiment analysis with VADER"""
        text = "Apple stock is performing very well and shows great potential"

        result = self.analyzer.analyze_vader(text)

        self.assertIsInstance(result, dict)
        self.assertIn('compound', result)
        self.assertIn('positive', result)
        self.assertIn('negative', result)
        self.assertIn('neutral', result)
        self.assertGreater(result['compound'], 0)  # Should be positive

    @patch('transformers.pipeline')
    def test_analyze_text_transformer(self, mock_pipeline):
        """Test sentiment analysis with transformer"""
        # Create analyzer with transformers enabled
        analyzer = SentimentAnalyzer(enable_transformers=True)

        # Mock pipeline
        mock_pipeline_instance = Mock()
        mock_pipeline_instance.return_value = [[{'label': '5 stars', 'score': 0.9}]]
        mock_pipeline.return_value = mock_pipeline_instance
        
        # Mock the pipeline attribute directly to avoid initialization issues
        analyzer.sentiment_pipeline = mock_pipeline_instance
        analyzer._transformers_initialized = True

        text = "Apple stock is performing very well"

        result = analyzer.analyze_transformers(text)

        self.assertIsInstance(result, dict)
        self.assertIn('sentiment_score', result)
        self.assertIn('confidence', result)
        self.assertGreater(result['sentiment_score'], 0)

    def test_analyze_article_sentiment(self):
        """Test analyzing article sentiment"""
        article = {
            'title': 'Apple Stock Surges',
            'content': 'Apple stock increased significantly due to strong earnings'
        }

        result = self.analyzer.analyze_article(article['title'], article['content'])

        self.assertIsInstance(result, dict)
        self.assertIn('overall_sentiment', result)
        self.assertIn('confidence', result)
        self.assertIn('methods', result)

if __name__ == '__main__':
    # Setup logging for tests
    import logging
    logging.basicConfig(level=logging.WARNING)

    # Run tests
    unittest.main()
