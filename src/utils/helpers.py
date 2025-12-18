"""
Utility functions and helpers for the stock agent
"""

import hashlib
import json
import os
import re
import uuid
from datetime import datetime, timedelta
from typing import Any, Dict, List, Optional, Tuple

import numpy as np
import pandas as pd


def safe_divide(numerator: float, denominator: float, default: float = 0.0) -> float:
    """Safely divide two numbers, returning default if denominator is zero"""
    try:
        return numerator / denominator if denominator != 0 else default
    except (ZeroDivisionError, TypeError):
        return default


def calculate_percentage_change(old_value: float, new_value: float) -> float:
    """Calculate percentage change between two values"""
    if old_value == 0:
        return 0.0 if new_value == 0 else (1.0 if new_value > 0 else -1.0)
    return (new_value - old_value) / abs(old_value)


def round_to_decimals(value: float, decimals: int = 2) -> float:
    """Round a float to specified decimal places"""
    try:
        return round(value, decimals)
    except (TypeError, ValueError):
        return 0.0


def format_currency(amount: float, currency: str = "$") -> str:
    """Format amount as currency string"""
    try:
        return ",.2f"
    except (TypeError, ValueError):
        return f"{currency}0.00"


def format_percentage(value: float, decimals: int = 2) -> str:
    """Format value as percentage string"""
    try:
        return f"{value:.{decimals}f}%"
    except (TypeError, ValueError):
        return "0.00%"


def validate_symbol(symbol: str) -> bool:
    """Validate stock symbol format"""
    if not symbol or not isinstance(symbol, str):
        return False

    # Basic validation: 1-5 uppercase letters, optionally followed by numbers
    pattern = r"^[A-Z]{1,5}(\.[A-Z]{1,2})?$"
    return bool(re.match(pattern, symbol.upper()))


def validate_date(date_str: str, date_format: str = "%Y-%m-%d") -> bool:
    """Validate date string format"""
    try:
        datetime.strptime(date_str, date_format)
        return True
    except (ValueError, TypeError):
        return False


def parse_date(date_str: str, date_format: str = "%Y-%m-%d") -> Optional[datetime]:
    """Parse date string to datetime object"""
    try:
        return datetime.strptime(date_str, date_format)
    except (ValueError, TypeError):
        return None


def get_date_range(start_date: datetime, end_date: datetime) -> List[datetime]:
    """Get list of dates between start and end dates"""
    if start_date > end_date:
        return []

    dates = []
    current = start_date
    while current <= end_date:
        dates.append(current)
        current += timedelta(days=1)

    return dates


def calculate_moving_average(data: List[float], window: int) -> List[float]:
    """Calculate simple moving average"""
    if len(data) < window or window <= 0:
        return []

    return [sum(data[i : i + window]) / window for i in range(len(data) - window + 1)]


def calculate_exponential_moving_average(data: List[float], span: int) -> List[float]:
    """Calculate exponential moving average"""
    if len(data) < span or span <= 0:
        return []

    ema = [sum(data[:span]) / span]  # Initial EMA

    multiplier = 2 / (span + 1)

    for price in data[span:]:
        ema.append((price * multiplier) + (ema[-1] * (1 - multiplier)))

    return ema


def calculate_volatility(prices: List[float], window: int = 20) -> List[float]:
    """Calculate rolling volatility (standard deviation)"""
    if len(prices) < window:
        return []

    volatilities = []
    for i in range(window - 1, len(prices)):
        window_prices = prices[i - window + 1 : i + 1]
        volatility = np.std(window_prices)
        volatilities.append(volatility)

    return volatilities


def calculate_sharpe_ratio(returns: List[float], risk_free_rate: float = 0.02) -> float:
    """Calculate Sharpe ratio"""
    if not returns or len(returns) < 2:
        return 0.0

    # Annualize
    avg_return = np.mean(returns)
    std_return = np.std(returns)

    if std_return == 0:
        return 0.0

    return (avg_return - risk_free_rate / 252) / std_return * np.sqrt(252)


def calculate_max_drawdown(prices: List[float]) -> float:
    """Calculate maximum drawdown"""
    if not prices:
        return 0.0

    peak = prices[0]
    max_drawdown = 0.0

    for price in prices:
        if price > peak:
            peak = price
        drawdown = (peak - price) / peak
        max_drawdown = max(max_drawdown, drawdown)

    return max_drawdown


def normalize_data(data: List[float]) -> List[float]:
    """Normalize data to 0-1 range"""
    if not data:
        return []

    min_val = min(data)
    max_val = max(data)

    if max_val == min_val:
        return [0.5] * len(data)

    return [(x - min_val) / (max_val - min_val) for x in data]


def standardize_data(data: List[float]) -> List[float]:
    """Standardize data (z-score normalization)"""
    if not data or len(data) < 2:
        return data

    mean_val = np.mean(data)
    std_val = np.std(data)

    if std_val == 0:
        return [0.0] * len(data)

    return [(x - mean_val) / std_val for x in data]


def resample_time_series(data: pd.DataFrame, freq: str = "D") -> pd.DataFrame:
    """Resample time series data"""
    try:
        if data.empty:
            return data

        # Set datetime index if not already
        if not isinstance(data.index, pd.DatetimeIndex):
            data.index = pd.to_datetime(data.index)

        # Resample
        resampled = (
            data.resample(freq)
            .agg(
                {
                    "open": "first",
                    "high": "max",
                    "low": "min",
                    "close": "last",
                    "volume": "sum",
                }
            )
            .dropna()
        )

        return resampled

    except Exception:
        return data


def detect_outliers(
    data: List[float], method: str = "iqr", threshold: float = 1.5
) -> List[bool]:
    """Detect outliers in data"""
    if not data or len(data) < 4:
        return [False] * len(data)

    if method == "iqr":
        q1 = np.percentile(data, 25)
        q3 = np.percentile(data, 75)
        iqr = q3 - q1
        lower_bound = q1 - threshold * iqr
        upper_bound = q3 + threshold * iqr

        return [x < lower_bound or x > upper_bound for x in data]

    elif method == "zscore":
        z_scores = standardize_data(data)
        return [abs(z) > threshold for z in z_scores]

    else:
        return [False] * len(data)


def generate_unique_id(prefix: str = "") -> str:
    """Generate unique identifier"""
    return f"{prefix}{uuid.uuid4().hex[:8]}"


def hash_string(text: str) -> str:
    """Generate SHA256 hash of string"""
    return hashlib.sha256(text.encode()).hexdigest()


def load_json_file(file_path: str) -> Dict[str, Any]:
    """Load JSON file safely"""
    try:
        with open(file_path, encoding="utf-8") as f:
            return json.load(f)
    except (FileNotFoundError, json.JSONDecodeError):
        return {}


def save_json_file(file_path: str, data: Dict[str, Any]) -> bool:
    """Save data to JSON file safely"""
    try:
        os.makedirs(os.path.dirname(file_path), exist_ok=True)
        with open(file_path, "w", encoding="utf-8") as f:
            json.dump(data, f, indent=2, default=str)
        return True
    except Exception:
        return False


def ensure_directory(path: str) -> None:
    """Ensure directory exists"""
    os.makedirs(path, exist_ok=True)


def get_file_size_mb(file_path: str) -> float:
    """Get file size in MB"""
    try:
        return os.path.getsize(file_path) / (1024 * 1024)
    except (OSError, TypeError):
        return 0.0


def truncate_string(text: str, max_length: int = 100, suffix: str = "...") -> str:
    """Truncate string to max length"""
    if len(text) <= max_length:
        return text
    return text[: max_length - len(suffix)] + suffix


def clean_text(text: str) -> str:
    """Clean and normalize text"""
    if not text:
        return ""

    # Remove extra whitespace
    text = re.sub(r"\s+", " ", text.strip())

    # Remove special characters but keep basic punctuation
    text = re.sub(r"[^\w\s.,!?-]", "", text)

    return text


def calculate_correlation(series1: List[float], series2: List[float]) -> float:
    """Calculate Pearson correlation coefficient"""
    if len(series1) != len(series2) or len(series1) < 2:
        return 0.0

    try:
        return np.corrcoef(series1, series2)[0, 1]
    except (ValueError, TypeError):
        return 0.0


def find_peaks_and_valleys(
    data: List[float], threshold: float = 0.01
) -> Tuple[List[int], List[int]]:
    """Find peaks and valleys in data series"""
    if len(data) < 3:
        return [], []

    peaks = []
    valleys = []

    for i in range(1, len(data) - 1):
        if data[i] > data[i - 1] and data[i] > data[i + 1]:
            # Check if significant peak
            if data[i] > data[i - 1] * (1 + threshold):
                peaks.append(i)

        elif data[i] < data[i - 1] and data[i] < data[i + 1]:
            # Check if significant valley
            if data[i] < data[i - 1] * (1 - threshold):
                valleys.append(i)

    return peaks, valleys


def interpolate_missing_values(
    data: List[float], method: str = "linear"
) -> List[float]:
    """Interpolate missing values in data series"""
    if not data:
        return data

    # Find None/NaN values
    df = pd.Series(data)
    interpolated = (
        df.interpolate(method=method).fillna(method="bfill").fillna(method="ffill")
    )

    return interpolated.tolist()


def create_sliding_windows(
    data: List[float], window_size: int, step: int = 1
) -> List[List[float]]:
    """Create sliding windows from data series"""
    if len(data) < window_size:
        return []

    windows = []
    for i in range(0, len(data) - window_size + 1, step):
        windows.append(data[i : i + window_size])

    return windows


def calculate_entropy(data: List[float], bins: int = 10) -> float:
    """Calculate Shannon entropy of data distribution"""
    if not data or len(data) < 2:
        return 0.0

    try:
        hist, _ = np.histogram(data, bins=bins, density=True)
        hist = hist[hist > 0]  # Remove zeros
        entropy = -np.sum(hist * np.log2(hist))
        return entropy
    except (ValueError, TypeError):
        return 0.0


# ============================================================================
# TRADING UTILITIES
# ============================================================================

def get_trading_client():
    """Create and return Alpaca trading client using centralized settings"""
    try:
        # Try to import from config.settings
        try:
            from config.settings import settings
        except ImportError:
            # Fallback: try to load environment variables directly
            import os

            from dotenv import load_dotenv
            load_dotenv()

            class FallbackSettings:
                alpaca_paper_api_key = os.getenv('ALPACA_PAPER_API_KEY')
                alpaca_api_key = os.getenv('ALPACA_API_KEY')
                alpaca_paper_secret_key = os.getenv('ALPACA_PAPER_API_SECRET')
                alpaca_secret_key = os.getenv('ALPACA_SECRET_KEY')
                alpaca_paper_base_url = os.getenv('ALPACA_PAPER_BASE_URL', 'https://paper-api.alpaca.markets')
                alpaca_base_url = os.getenv('ALPACA_BASE_URL', 'https://api.alpaca.markets')

            settings = FallbackSettings()

        from alpaca.trading.client import TradingClient

        api_key = settings.alpaca_paper_api_key or settings.alpaca_api_key
        api_secret = settings.alpaca_paper_secret_key or settings.alpaca_secret_key
        base_url = settings.alpaca_paper_base_url if settings.alpaca_paper_api_key else settings.alpaca_base_url

        if not api_key or not api_secret:
            raise ValueError("Alpaca API credentials not found in settings")

        return TradingClient(api_key, api_secret, url_override=base_url)
    except ImportError as e:
        raise ImportError(f"Failed to import required modules: {e}")
    except Exception as e:
        raise RuntimeError(f"Failed to create trading client: {e}")


def get_logger(name: str):
    """Get logger using centralized logging configuration"""
    try:
        from config.logging_config import get_logger
        return get_logger(name)
    except ImportError:
        # Fallback to basic logging
        import logging
        logging.basicConfig(level=logging.INFO)
        return logging.getLogger(name)


# ============================================================================
# ERROR HANDLING UTILITIES
# ============================================================================

class TradingError(Exception):
    """Base exception for trading-related errors"""
    pass


class APIError(TradingError):
    """Exception for API-related errors"""
    pass


class ValidationError(TradingError):
    """Exception for data validation errors"""
    pass


class ConfigurationError(TradingError):
    """Exception for configuration-related errors"""
    pass


def handle_api_error(func):
    """Decorator to handle API errors consistently"""
    def wrapper(*args, **kwargs):
        try:
            return func(*args, **kwargs)
        except Exception as e:
            logger = get_logger(func.__module__)
            logger.error(f"API error in {func.__name__}: {e}")
            raise APIError(f"API operation failed: {e}") from e
    return wrapper


def validate_symbol_list(symbols: List[str]) -> List[str]:
    """Validate and clean list of stock symbols"""
    if not symbols:
        raise ValidationError("Symbol list cannot be empty")

    cleaned_symbols = []
    for symbol in symbols:
        if not isinstance(symbol, str):
            raise ValidationError(f"Symbol must be string, got {type(symbol)}")
        cleaned = symbol.upper().strip()
        if not validate_symbol(cleaned):
            raise ValidationError(f"Invalid symbol format: {symbol}")
        cleaned_symbols.append(cleaned)

    return cleaned_symbols


def safe_api_call(api_func, *args, max_retries: int = 3, backoff: float = 1.0, **kwargs):
    """Safely call API function with retry logic"""
    import time

    logger = get_logger(__name__)
    last_exception = None

    for attempt in range(max_retries):
        try:
            return api_func(*args, **kwargs)
        except Exception as e:
            last_exception = e
            if attempt < max_retries - 1:
                wait_time = backoff * (2 ** attempt)  # Exponential backoff
                logger.warning(f"API call failed (attempt {attempt + 1}/{max_retries}): {e}. Retrying in {wait_time}s...")
                time.sleep(wait_time)
            else:
                logger.error(f"API call failed after {max_retries} attempts: {e}")

    raise APIError(f"API call failed after {max_retries} retries") from last_exception
