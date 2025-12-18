"""
Data validation utilities for the stock agent
"""

import re
from datetime import datetime
from typing import Any, Dict, List, Optional, Tuple, Union

import numpy as np
import pandas as pd

from .helpers import validate_date, validate_symbol


class DataValidator:
    """Validate data integrity and quality"""

    @staticmethod
    def validate_market_data(data: pd.DataFrame) -> Tuple[bool, List[str]]:
        """Validate market data DataFrame"""
        errors = []

        if data.empty:
            errors.append("DataFrame is empty")
            return False, errors

        required_columns = ["open", "high", "low", "close", "volume"]
        missing_columns = [col for col in required_columns if col not in data.columns]
        if missing_columns:
            errors.append(f"Missing required columns: {missing_columns}")
            return False, errors

        # Check for null values
        null_counts = data.isnull().sum()
        columns_with_nulls = null_counts[null_counts > 0]
        if not columns_with_nulls.empty:
            for col, count in columns_with_nulls.items():
                errors.append(f"Column '{col}' has {count} null values")

        # Validate price data
        price_columns = ["open", "high", "low", "close"]
        for col in price_columns:
            if data[col].dtype not in ["float64", "int64"]:
                errors.append(f"Column '{col}' should be numeric")

            # Check for negative prices
            negative_prices = (data[col] < 0).sum()
            if negative_prices > 0:
                errors.append(f"Column '{col}' has {negative_prices} negative values")

            # Check for unrealistic prices
            max_price = data[col].max()
            if max_price > 1000000:  # Arbitrary high limit
                errors.append(
                    f"Column '{col}' has unrealistically high values (max: {max_price})"
                )

        # Validate OHLC relationships
        invalid_ohlc = (
            (data["high"] < data["low"])
            | (data["open"] > data["high"])
            | (data["open"] < data["low"])
            | (data["close"] > data["high"])
            | (data["close"] < data["low"])
        ).sum()
        if invalid_ohlc > 0:
            errors.append(f"{invalid_ohlc} rows have invalid OHLC relationships")

        # Validate volume
        if data["volume"].dtype not in ["float64", "int64"]:
            errors.append("Volume column should be numeric")

        negative_volume = (data["volume"] < 0).sum()
        if negative_volume > 0:
            errors.append(f"Volume has {negative_volume} negative values")

        # Check for duplicate indices
        if data.index.duplicated().any():
            dup_count = data.index.duplicated().sum()
            errors.append(f"Index has {dup_count} duplicate values")

        return len(errors) == 0, errors

    @staticmethod
    def validate_fundamental_data(data: Dict[str, Any]) -> Tuple[bool, List[str]]:
        """Validate fundamental data"""
        errors = []

        if not data:
            errors.append("Fundamental data is empty")
            return False, errors

        # Required fields for basic validation (optional for financial metrics only)
        if "symbol" in data or "date" in data:
            required_fields = ["symbol", "date"]
            for field in required_fields:
                if field not in data:
                    errors.append(f"Missing required field: {field}")

            # Validate symbol
            if "symbol" in data and not validate_symbol(data["symbol"]):
                errors.append(f"Invalid symbol format: {data['symbol']}")

            # Validate date
            if "date" in data:
                if isinstance(data["date"], str):
                    if not validate_date(data["date"]):
                        errors.append(f"Invalid date format: {data['date']}")
                elif not isinstance(data["date"], datetime):
                    errors.append("Date should be string or datetime object")

        # Validate financial metrics (always required for fundamental data)
        financial_required = [
            "market_cap",
            "pe_ratio",
            "pb_ratio",
            "debt_to_equity",
            "roe",
        ]
        for field in financial_required:
            if field not in data:
                errors.append(f"Missing required financial field: {field}")
            else:
                try:
                    value = float(data[field])
                    if field in ["market_cap", "pe_ratio", "pb_ratio"] and value <= 0:
                        errors.append(f"Field '{field}' must be positive")
                    elif field == "debt_to_equity" and value < 0:
                        errors.append(f"Field '{field}' must be non-negative")
                    elif field == "roe" and (value < -1 or value > 1):
                        errors.append(f"Field '{field}' must be between -1 and 1")
                except (ValueError, TypeError):
                    errors.append(f"Field '{field}' should be numeric")

        # Validate optional financial metrics
        financial_fields = [
            "revenue",
            "net_income",
            "total_assets",
            "total_liabilities",
        ]
        for field in financial_fields:
            if field in data:
                try:
                    value = float(data[field])
                    if value < 0 and field not in [
                        "net_income"
                    ]:  # Net income can be negative
                        errors.append(f"Field '{field}' should not be negative")
                except (ValueError, TypeError):
                    errors.append(f"Field '{field}' should be numeric")

        return len(errors) == 0, errors

    @staticmethod
    def validate_sentiment_data(data: Dict[str, Any]) -> Tuple[bool, List[str]]:
        """Validate sentiment data"""
        errors = []

        if not data:
            errors.append("Sentiment data is empty")
            return False, errors

        # Validate sentiment scores
        sentiment_fields = ["news_sentiment", "social_sentiment", "overall_sentiment"]
        for field in sentiment_fields:
            if field in data:
                try:
                    score = float(data[field])
                    if not -1 <= score <= 1:
                        errors.append(f"Field '{field}' should be between -1 and 1")
                except (ValueError, TypeError):
                    errors.append(f"Field '{field}' should be numeric")

        # Validate article data
        if "articles" in data:
            articles = data["articles"]
            if isinstance(articles, list):
                for i, article in enumerate(articles):
                    if not isinstance(article, dict):
                        errors.append(f"Article {i} should be a dictionary")
                    elif "title" not in article or "content" not in article:
                        errors.append(f"Article {i} missing required fields")
            else:
                errors.append("Articles should be a list")

        return len(errors) == 0, errors

    @staticmethod
    def validate_portfolio_data(data: Dict[str, Any]) -> Tuple[bool, List[str]]:
        """Validate portfolio data"""
        errors = []

        if not data:
            errors.append("Portfolio data is empty")
            return False, errors

        # Validate total value
        if "total_value" in data:
            try:
                value = float(data["total_value"])
                if value < 0:
                    errors.append("Total value cannot be negative")
            except (ValueError, TypeError):
                errors.append("Total value should be numeric")

        # Validate positions
        if "positions" in data:
            positions = data["positions"]
            if isinstance(positions, list):
                for i, position in enumerate(positions):
                    if not isinstance(position, dict):
                        errors.append(f"Position {i} should be a dictionary")
                        continue

                    required_pos_fields = ["symbol", "quantity", "price"]
                    for field in required_pos_fields:
                        if field not in position:
                            errors.append(
                                f"Position {i} missing required field: {field}"
                            )

                    # Validate quantity
                    if "quantity" in position:
                        try:
                            qty = float(position["quantity"])
                            if qty < 0:
                                errors.append(
                                    f"Position {i} quantity cannot be negative"
                                )
                        except (ValueError, TypeError):
                            errors.append(f"Position {i} quantity should be numeric")

                    # Validate price
                    if "price" in position:
                        try:
                            price = float(position["price"])
                            if price <= 0:
                                errors.append(f"Position {i} price should be positive")
                        except (ValueError, TypeError):
                            errors.append(f"Position {i} price should be numeric")
            else:
                errors.append("Positions should be a list")

        return len(errors) == 0, errors

    @staticmethod
    def validate_trade_data(trade: Dict[str, Any]) -> Tuple[bool, List[str]]:
        """Validate trade data"""
        errors = []

        if not trade:
            errors.append("Trade data is empty")
            return False, errors

        required_fields = ["symbol", "action", "quantity", "price", "timestamp"]
        for field in required_fields:
            if field not in trade:
                errors.append(f"Missing required field: {field}")

        # Validate action
        if "action" in trade:
            valid_actions = ["BUY", "SELL"]
            if trade["action"] not in valid_actions:
                errors.append(
                    f"Invalid action: {trade['action']}. Must be one of {valid_actions}"
                )

        # Validate quantity
        if "quantity" in trade:
            try:
                qty = int(trade["quantity"])
                if qty <= 0:
                    errors.append("Quantity must be positive")
            except (ValueError, TypeError):
                errors.append("Quantity should be an integer")

        # Validate price
        if "price" in trade:
            try:
                price = float(trade["price"])
                if price <= 0:
                    errors.append("Price must be positive")
            except (ValueError, TypeError):
                errors.append("Price should be numeric")

        # Validate symbol
        if "symbol" in trade and not validate_symbol(trade["symbol"]):
            errors.append(f"Invalid symbol format: {trade['symbol']}")

        # Validate timestamp
        if "timestamp" in trade:
            if isinstance(trade["timestamp"], str):
                try:
                    datetime.fromisoformat(trade["timestamp"].replace("Z", "+00:00"))
                except ValueError:
                    errors.append("Invalid timestamp format")
            elif not isinstance(trade["timestamp"], datetime):
                errors.append("Timestamp should be string or datetime object")

        return len(errors) == 0, errors


class InputValidator:
    """Validate user inputs and API parameters"""

    @staticmethod
    def validate_api_key(api_key: str, service: str) -> bool:
        """Validate API key format"""
        if not api_key or not isinstance(api_key, str):
            return False

        # Service-specific validations
        if service.lower() == "alpha_vantage":
            return len(api_key) >= 10  # Alpha Vantage keys are typically longer
        elif service.lower() == "news_api":
            return len(api_key) >= 20  # News API keys are long
        elif service.lower() == "alpaca":
            return len(api_key) >= 10  # Alpaca keys have specific format

        # Generic validation
        return len(api_key.strip()) > 0

    @staticmethod
    def validate_date_range(
        start_date: Union[str, datetime], end_date: Union[str, datetime]
    ) -> Tuple[bool, List[str]]:
        """Validate date range"""
        errors = []

        # Convert to datetime if needed
        if isinstance(start_date, str):
            try:
                start_date = datetime.fromisoformat(start_date.replace("Z", "+00:00"))
            except ValueError:
                errors.append("Invalid start_date format")
                return False, errors

        if isinstance(end_date, str):
            try:
                end_date = datetime.fromisoformat(end_date.replace("Z", "+00:00"))
            except ValueError:
                errors.append("Invalid end_date format")
                return False, errors

        # Validate range
        if start_date >= end_date:
            errors.append("Start date must be before end date")

        # Check reasonable range
        max_days = 365 * 5  # 5 years
        if (end_date - start_date).days > max_days:
            errors.append(f"Date range too large (max {max_days} days)")

        # Check not in future
        now = datetime.utcnow()
        if end_date > now:
            errors.append("End date cannot be in the future")

        return len(errors) == 0, errors

    @staticmethod
    def validate_amount(
        amount: Union[int, float],
        min_value: float = 0,
        max_value: Optional[float] = None,
    ) -> Tuple[bool, List[str]]:
        """Validate monetary amount"""
        errors = []

        try:
            amt = float(amount)
        except (ValueError, TypeError):
            errors.append("Amount must be numeric")
            return False, errors

        if amt < min_value:
            errors.append(f"Amount must be at least {min_value}")

        if max_value is not None and amt > max_value:
            errors.append(f"Amount cannot exceed {max_value}")

        return len(errors) == 0, errors

    @staticmethod
    def validate_percentage(value: Union[int, float]) -> Tuple[bool, List[str]]:
        """Validate percentage value"""
        errors = []

        try:
            pct = float(value)
        except (ValueError, TypeError):
            errors.append("Percentage must be numeric")
            return False, errors

        if not 0 <= pct <= 100:
            errors.append("Percentage must be between 0 and 100")

        return len(errors) == 0, errors

    @staticmethod
    def validate_email(email: str) -> bool:
        """Validate email format"""
        if not email or not isinstance(email, str):
            return False

        pattern = r"^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$"
        return bool(re.match(pattern, email.strip()))

    @staticmethod
    def validate_url(url: str) -> bool:
        """Validate URL format"""
        if not url or not isinstance(url, str):
            return False

        pattern = r"^https?://(?:[-\w.])+(?:[:\d]+)?(?:/(?:[\w/_.])*(?:\?(?:[\w&=%.])*)?(?:#(?:\w*))*)?$"
        return bool(re.match(pattern, url.strip()))


class BusinessLogicValidator:
    """Validate business logic and trading rules"""

    @staticmethod
    def validate_portfolio_allocation(
        current_allocation: float, new_allocation: float, max_allocation: float
    ) -> Tuple[bool, List[str]]:
        """Validate portfolio allocation"""
        errors = []

        if new_allocation < 0:
            errors.append("Allocation cannot be negative")

        if new_allocation > max_allocation:
            errors.append(f"Allocation exceeds maximum allowed: {max_allocation}")

        # Check for concentration risk
        if new_allocation > 0.5:  # 50% in single position
            errors.append("Single position allocation too high (>50%)")

        return len(errors) == 0, errors

    @staticmethod
    def validate_risk_limits(
        position_value: float, portfolio_value: float, risk_limits: Dict[str, Any]
    ) -> Tuple[bool, List[str]]:
        """Validate position against risk limits"""
        errors = []

        position_pct = position_value / portfolio_value if portfolio_value > 0 else 0

        # Check position size limit
        max_position_pct = risk_limits.get("max_position_size", 0.1)
        if position_pct > max_position_pct:
            errors.append(
                f"Position size {position_pct:.2%} exceeds limit {max_position_pct:.2%}"
            )

        # Check portfolio concentration
        if position_pct > 0.25:  # 25% concentration limit
            errors.append("Position creates excessive concentration risk")

        return len(errors) == 0, errors

    @staticmethod
    def validate_trading_hours() -> bool:
        """Validate current time is within trading hours"""
        now = datetime.now().time()
        start_time = datetime.strptime("09:30", "%H:%M").time()
        end_time = datetime.strptime("16:00", "%H:%M").time()

        # Check weekday
        today = datetime.now().weekday()
        if today >= 5:  # Saturday or Sunday
            return False

        return start_time <= now <= end_time

    @staticmethod
    def validate_order_parameters(
        symbol: str, action: str, quantity: int, price: float
    ) -> Tuple[bool, List[str]]:
        """Validate order parameters"""
        errors = []

        # Validate symbol
        if not validate_symbol(symbol):
            errors.append(f"Invalid symbol: {symbol}")

        # Validate action
        valid_actions = ["BUY", "SELL"]
        if action not in valid_actions:
            errors.append(f"Invalid action: {action}")

        # Validate quantity
        if quantity <= 0:
            errors.append("Quantity must be positive")

        if quantity > 1000000:  # Arbitrary large limit
            errors.append("Quantity too large")

        # Validate price
        if price <= 0:
            errors.append("Price must be positive")

        if price > 100000:  # Arbitrary high limit
            errors.append("Price unrealistically high")

        return len(errors) == 0, errors


class DataQualityChecker:
    """Check data quality and detect anomalies"""

    @staticmethod
    def check_data_completeness(
        data: pd.DataFrame, threshold: float = 0.8
    ) -> Tuple[bool, Dict[str, float]]:
        """Check data completeness"""
        if data.empty:
            return False, {}

        completeness = {}
        is_complete = True

        for column in data.columns:
            non_null = data[column].notna().sum()
            total = len(data[column])
            completeness_pct = non_null / total if total > 0 else 0
            completeness[column] = completeness_pct

            if completeness_pct < threshold:
                is_complete = False

        return is_complete, completeness

    @staticmethod
    def detect_data_anomalies(
        data: pd.DataFrame, column: str, method: str = "iqr"
    ) -> List[int]:
        """Detect anomalous data points"""
        if column not in data.columns or data[column].empty:
            return []

        values = data[column].dropna().values

        if method == "iqr":
            q1 = np.percentile(values, 25)
            q3 = np.percentile(values, 75)
            iqr = q3 - q1
            lower_bound = q1 - 1.5 * iqr
            upper_bound = q3 + 1.5 * iqr

            anomalies = [
                i
                for i, val in enumerate(values)
                if val < lower_bound or val > upper_bound
            ]

        elif method == "zscore":
            mean_val = np.mean(values)
            std_val = np.std(values)
            z_scores = [(val - mean_val) / std_val for val in values]
            anomalies = [i for i, z in enumerate(z_scores) if abs(z) > 3]

        else:
            anomalies = []

        return anomalies

    @staticmethod
    def check_data_consistency(data: pd.DataFrame) -> Tuple[bool, List[str]]:
        """Check data consistency rules"""
        issues = []

        if data.empty:
            return True, issues  # Empty data is consistent by definition

        # Check OHLC consistency
        if all(col in data.columns for col in ["open", "high", "low", "close"]):
            ohlc_consistent = (
                (data["high"] >= data["low"])
                & (data["open"] >= data["low"])
                & (data["open"] <= data["high"])
                & (data["close"] >= data["low"])
                & (data["close"] <= data["high"])
            )

            inconsistent_count = (~ohlc_consistent).sum()
            if inconsistent_count > 0:
                issues.append(
                    f"{inconsistent_count} rows have inconsistent OHLC values"
                )

        # Check volume consistency
        if "volume" in data.columns:
            negative_volume = (data["volume"] < 0).sum()
            if negative_volume > 0:
                issues.append(f"{negative_volume} rows have negative volume")

        # Check for price gaps (sudden large changes)
        if "close" in data.columns:
            returns = data["close"].pct_change()
            large_changes = (abs(returns) > 0.5).sum()  # 50% change
            if large_changes > 0:
                issues.append(
                    f"{large_changes} rows have unusually large price changes"
                )

        return len(issues) == 0, issues

    @staticmethod
    def validate_fundamental_data(data: Dict[str, Any]) -> Tuple[bool, List[str]]:
        """Validate fundamental data dictionary"""
        errors = []

        if not isinstance(data, dict):
            errors.append("Fundamental data must be a dictionary")
            return False, errors

        if not data:
            errors.append("Fundamental data is empty")
            return False, errors

        # Required fields
        required_fields = [
            "market_cap",
            "pe_ratio",
            "pb_ratio",
            "debt_to_equity",
            "roe",
        ]
        missing_fields = [field for field in required_fields if field not in data]
        if missing_fields:
            errors.append(f"Missing required fields: {missing_fields}")
            return False, errors

        # Validate market_cap
        market_cap = data.get("market_cap")
        if not isinstance(market_cap, (int, float)) or market_cap <= 0:
            errors.append("market_cap must be a positive number")

        # Validate pe_ratio
        pe_ratio = data.get("pe_ratio")
        if not isinstance(pe_ratio, (int, float)) or pe_ratio <= 0:
            errors.append("pe_ratio must be a positive number")

        # Validate pb_ratio
        pb_ratio = data.get("pb_ratio")
        if not isinstance(pb_ratio, (int, float)) or pb_ratio <= 0:
            errors.append("pb_ratio must be a positive number")

        # Validate debt_to_equity
        debt_to_equity = data.get("debt_to_equity")
        if not isinstance(debt_to_equity, (int, float)) or debt_to_equity < 0:
            errors.append("debt_to_equity must be a non-negative number")

        # Validate roe
        roe = data.get("roe")
        if not isinstance(roe, (int, float)) or roe < -1 or roe > 1:
            errors.append("roe must be between -1 and 1")

        return len(errors) == 0, errors
