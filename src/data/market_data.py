from datetime import datetime
from typing import Any, Dict

import pandas as pd
import requests
import yfinance as yf

from config.logging_config import get_logger
from config.settings import ALPHA_VANTAGE_API_KEY, DEFAULT_PERIOD, DEFAULT_TIMEFRAME

logger = get_logger(__name__)


class MarketData:
    """Handle market data fetching from various sources"""

    def __init__(self):
        self.alpha_vantage_key = ALPHA_VANTAGE_API_KEY

    def get_stock_data_yahoo(
        self,
        symbol: str,
        period: str = DEFAULT_PERIOD,
        interval: str = DEFAULT_TIMEFRAME,
    ) -> pd.DataFrame:
        """Fetch stock data from Yahoo Finance"""
        try:
            ticker = yf.Ticker(symbol)
            df = ticker.history(period=period, interval=interval)

            if df.empty:
                logger.warning(f"No data found for {symbol}")
                return pd.DataFrame()

            # Reset index to make date a column
            df = df.reset_index()
            if "Date" in df.columns:
                df["date"] = pd.to_datetime(df["Date"])
                df = df.drop("Date", axis=1)
            elif "date" not in df.columns and isinstance(df.index, pd.DatetimeIndex):
                df["date"] = df.index
            else:
                # Fallback for testing
                df["date"] = pd.date_range(start="2023-01-01", periods=len(df), freq="D")

            # Rename columns to match our schema
            df = df.rename(
                columns={
                    "Open": "open",
                    "High": "high",
                    "Low": "low",
                    "Close": "close",
                    "Volume": "volume",
                    "Adj Close": "adj_close",
                }
            )

            logger.info(f"Fetched {len(df)} records for {symbol} from Yahoo Finance")
            return df

        except Exception as e:
            logger.error(f"Error fetching Yahoo data for {symbol}: {str(e)}")
            return pd.DataFrame()

    def get_stock_data_alpha_vantage(
        self, symbol: str, outputsize: str = "compact"
    ) -> pd.DataFrame:
        """Fetch stock data from Alpha Vantage"""
        if not self.alpha_vantage_key:
            logger.warning("Alpha Vantage API key not configured")
            return pd.DataFrame()

        try:
            url = f"https://www.alphavantage.co/query?function=TIME_SERIES_DAILY_ADJUSTED&symbol={symbol}&outputsize={outputsize}&apikey={self.alpha_vantage_key}"
            response = requests.get(url)
            data = response.json()

            if "Time Series (Daily)" not in data:
                logger.warning(f"No data found for {symbol} in Alpha Vantage")
                return pd.DataFrame()

            time_series = data["Time Series (Daily)"]
            records = []

            for date_str, values in time_series.items():
                record = {
                    "date": pd.to_datetime(date_str),
                    "open": float(values["1. open"]),
                    "high": float(values["2. high"]),
                    "low": float(values["3. low"]),
                    "close": float(values["4. close"]),
                    "adj_close": float(values["5. adjusted close"]),
                    "volume": int(values["6. volume"]),
                }
                records.append(record)

            df = pd.DataFrame(records)
            df = df.sort_values("date").reset_index(drop=True)

            logger.info(f"Fetched {len(df)} records for {symbol} from Alpha Vantage")
            return df

        except Exception as e:
            logger.error(f"Error fetching Alpha Vantage data for {symbol}: {str(e)}")
            return pd.DataFrame()

    def get_fundamental_data(self, symbol: str) -> Dict[str, Any]:
        """Fetch fundamental data for a stock"""
        try:
            ticker = yf.Ticker(symbol)
            info = ticker.info

            fundamentals = {
                "date": datetime.utcnow(),
                "market_cap": info.get("marketCap"),
                "pe_ratio": info.get("trailingPE"),
                "pb_ratio": info.get("priceToBook"),
                "debt_to_equity": info.get("debtToEquity"),
                "roe": info.get("returnOnEquity"),
                "roa": info.get("returnOnAssets"),
                "revenue": info.get("totalRevenue"),
                "net_income": info.get("netIncomeToCommon"),
                "eps": info.get("trailingEps"),
                "dividend_yield": info.get("dividendYield"),
                "beta": info.get("beta"),
            }

            logger.info(f"Fetched fundamental data for {symbol}")
            return fundamentals

        except Exception as e:
            logger.error(f"Error fetching fundamental data for {symbol}: {str(e)}")
            return {}

    def get_company_info(self, symbol: str) -> Dict[str, Any]:
        """Get company information"""
        try:
            ticker = yf.Ticker(symbol)
            info = ticker.info

            company_info = {
                "symbol": symbol.upper(),
                "name": info.get("longName", info.get("shortName")),
                "sector": info.get("sector"),
                "industry": info.get("industry"),
                "exchange": info.get("exchange"),
            }

            logger.info(f"Fetched company info for {symbol}")
            return company_info

        except Exception as e:
            logger.error(f"Error fetching company info for {symbol}: {str(e)}")
            return {}

    def get_intraday_data(self, symbol: str, interval: str = "5m") -> pd.DataFrame:
        """Fetch intraday data"""
        try:
            ticker = yf.Ticker(symbol)
            df = ticker.history(period="1d", interval=interval)

            if df.empty:
                logger.warning(f"No intraday data found for {symbol}")
                return pd.DataFrame()

            df = df.reset_index()
            df["date"] = pd.to_datetime(df["Datetime"])
            df = df.drop("Datetime", axis=1)

            df = df.rename(
                columns={
                    "Open": "open",
                    "High": "high",
                    "Low": "low",
                    "Close": "close",
                    "Volume": "volume",
                    "Adj Close": "adj_close",
                }
            )

            logger.info(f"Fetched {len(df)} intraday records for {symbol}")
            return df

        except Exception as e:
            logger.error(f"Error fetching intraday data for {symbol}: {str(e)}")
            return pd.DataFrame()

    def get_options_data(self, symbol: str) -> Dict[str, Any]:
        """Fetch options data"""
        try:
            ticker = yf.Ticker(symbol)
            options = ticker.options

            options_data = {}
            for expiry in options[:3]:  # Get first 3 expiry dates
                calls, puts = ticker.option_chain(expiry)
                options_data[expiry] = {
                    "calls": calls.to_dict("records"),
                    "puts": puts.to_dict("records"),
                }

            logger.info(f"Fetched options data for {symbol}")
            return options_data

        except Exception as e:
            logger.error(f"Error fetching options data for {symbol}: {str(e)}")
            return {}

    def get_market_indices(self) -> Dict[str, float]:
        """Get major market indices"""
        indices = {
            "^GSPC": "S&P 500",
            "^IXIC": "NASDAQ",
            "^DJI": "Dow Jones",
            "^VIX": "VIX",
        }

        market_data = {}
        for symbol, name in indices.items():
            try:
                ticker = yf.Ticker(symbol)
                df = ticker.history(period="1d")
                if not df.empty:
                    market_data[name] = df["Close"].iloc[-1]
            except Exception as e:
                logger.error(f"Error fetching {name}: {str(e)}")

        logger.info("Fetched market indices")
        return market_data
