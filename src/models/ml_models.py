from typing import Any, Dict

import joblib
import numpy as np
import pandas as pd

from config.logging_config import get_logger

logger = get_logger(__name__)


class PricePredictionModel:
    """Machine learning model for price prediction with lazy sklearn imports"""

    def __init__(self, model_type: str = "random_forest"):
        self.model_type = model_type
        self.model = None
        from sklearn.preprocessing import StandardScaler
        self.scaler = StandardScaler()
        self.feature_columns = []
        self.target_column = "target"
        self.is_trained = False
        self._sklearn_loaded = False

    def _ensure_sklearn_loaded(self):
        """Lazy load sklearn modules only when needed"""
        if self._sklearn_loaded:
            return

        # Import sklearn modules only when actually training/predicting
        # Scaler is already initialized
        self._sklearn_loaded = True

    def prepare_features(self, df: pd.DataFrame) -> pd.DataFrame:
        """Prepare features for the model"""
        features_df = df.copy()

        # Technical indicators as features
        if "close" in features_df.columns:
            # Price-based features
            features_df["returns"] = features_df["close"].pct_change()
            features_df["log_returns"] = np.log(
                features_df["close"] / features_df["close"].shift(1)
            )

            # Moving averages
            features_df["sma_5"] = features_df["close"].rolling(5).mean()
            features_df["sma_10"] = features_df["close"].rolling(10).mean()
            features_df["sma_20"] = features_df["close"].rolling(20).mean()

            # Volatility
            features_df["volatility_5"] = features_df["returns"].rolling(5).std()
            features_df["volatility_20"] = features_df["returns"].rolling(20).std()

        if "volume" in features_df.columns:
            # Volume features
            features_df["volume_sma_5"] = features_df["volume"].rolling(5).mean()
            features_df["volume_ratio"] = (
                features_df["volume"] / features_df["volume_sma_5"]
            )

        # Lag features
        for lag in [1, 2, 3, 5]:
            if "close" in features_df.columns:
                features_df[f"close_lag_{lag}"] = features_df["close"].shift(lag)
            if "volume" in features_df.columns:
                features_df[f"volume_lag_{lag}"] = features_df["volume"].shift(lag)

        # Target variable (direction: 1 for up, 0 for down)
        if "close" in features_df.columns:
            features_df[self.target_column] = (
                features_df["close"].shift(-1) > features_df["close"]
            ).astype(int)

        # Drop NaN values
        features_df = features_df.dropna()

        return features_df

    def train(self, df: pd.DataFrame, test_size: float = 0.2) -> Dict[str, Any]:
        """Train the model"""
        # Lazy load sklearn modules
        self._ensure_sklearn_loaded()
        from sklearn.ensemble import GradientBoostingClassifier, RandomForestClassifier
        from sklearn.linear_model import LogisticRegression
        from sklearn.metrics import (
            accuracy_score,
            f1_score,
            precision_score,
            recall_score,
        )
        from sklearn.model_selection import train_test_split

        # Prepare features
        features_df = self.prepare_features(df)

        if features_df.empty:
            logger.error("No valid data for training")
            return {}

        # Define features (exclude target and non-feature columns)
        exclude_columns = [self.target_column, "date", "timestamp", "symbol"]
        self.feature_columns = [
            col for col in features_df.columns if col not in exclude_columns
        ]

        # Prepare training data
        X = features_df[self.feature_columns]
        y = features_df[self.target_column]

        # Scale features
        X_scaled = self.scaler.fit_transform(X)

        # Split data
        X_train, X_test, y_train, y_test = train_test_split(
            X_scaled, y, test_size=test_size, random_state=42, shuffle=False
        )

        # Initialize model
        if self.model_type == "random_forest":
            self.model = RandomForestClassifier(
                n_estimators=100, max_depth=10, random_state=42, n_jobs=-1
            )
        elif self.model_type == "gradient_boosting":
            self.model = GradientBoostingClassifier(
                n_estimators=100, max_depth=5, random_state=42
            )
        elif self.model_type == "linear":
            self.model = LogisticRegression(random_state=42)
        else:
            logger.error(f"Unknown model type: {self.model_type}")
            return {}

        # Train model
        self.model.fit(X_train, y_train)
        self.is_trained = True

        # Evaluate model
        train_pred = self.model.predict(X_train)
        test_pred = self.model.predict(X_test)

        metrics = {
            "train_accuracy": accuracy_score(y_train, train_pred),
            "test_accuracy": accuracy_score(y_test, test_pred),
            "train_precision": precision_score(y_train, train_pred, average='weighted'),
            "test_precision": precision_score(y_test, test_pred, average='weighted'),
            "train_recall": recall_score(y_train, train_pred, average='weighted'),
            "test_recall": recall_score(y_test, test_pred, average='weighted'),
            "train_f1": f1_score(y_train, train_pred, average='weighted'),
            "test_f1": f1_score(y_test, test_pred, average='weighted'),
            "feature_importance": self._get_feature_importance(),
        }

        logger.info(
            f"Trained {self.model_type} model - Test Accuracy: {metrics['test_accuracy']:.4f}"
        )
        return metrics

    def predict(self, df: pd.DataFrame) -> np.ndarray:
        """Make predictions"""
        if not self.is_trained:
            logger.error("Model not trained")
            return np.array([])

        # Prepare features
        features_df = self.prepare_features(df)

        if features_df.empty or len(features_df) == 0:
            return np.array([])

        # Ensure we have all required features
        missing_features = [
            col for col in self.feature_columns if col not in features_df.columns
        ]
        if missing_features:
            logger.error(f"Missing features: {missing_features}")
            return np.array([])

        X = features_df[self.feature_columns]
        X_scaled = self.scaler.transform(X)

        predictions = self.model.predict_proba(X_scaled)[:, 1]  # Probability of positive class (up)
        return predictions

    def evaluate(self, df: pd.DataFrame) -> Dict[str, float]:
        """Evaluate the model on the given data"""
        if not self.is_trained:
            logger.error("Model not trained")
            return {}

        # Prepare features
        features_df = self.prepare_features(df)

        if features_df.empty:
            return {}

        X = features_df[self.feature_columns]
        y_true = features_df[self.target_column]

        X_scaled = self.scaler.transform(X)
        y_pred = self.model.predict(X_scaled)

        from sklearn.metrics import (
            accuracy_score,
            f1_score,
            precision_score,
            recall_score,
        )

        metrics = {
            "accuracy": accuracy_score(y_true, y_pred),
            "precision": precision_score(y_true, y_pred, average='weighted'),
            "recall": recall_score(y_true, y_pred, average='weighted'),
            "f1_score": f1_score(y_true, y_pred, average='weighted'),
        }

        return metrics

    def predict_next_price(self, current_data: pd.DataFrame) -> float:
        """Predict the next price point"""
        predictions = self.predict(current_data)

        if len(predictions) > 0:
            return predictions[-1]

        return 0.0

    def _get_feature_importance(self) -> Dict[str, float]:
        """Get feature importance if available"""
        if not self.is_trained or not hasattr(self.model, "feature_importances_"):
            return {}

        importance_dict = {}
        for feature, importance in zip(
            self.feature_columns, self.model.feature_importances_
        ):
            importance_dict[feature] = importance

        # Sort by importance
        importance_dict = dict(
            sorted(importance_dict.items(), key=lambda x: x[1], reverse=True)
        )

        return importance_dict

    def save_model(self, model_path: str, scaler_path: str) -> bool:
        """Save model and scaler to files"""
        if not self.is_trained:
            return False

        try:
            model_data = {
                "model": self.model,
                "feature_columns": self.feature_columns,
                "target_column": self.target_column,
                "model_type": self.model_type,
            }
            joblib.dump(model_data, model_path)
            joblib.dump(self.scaler, scaler_path)
            logger.info(f"Model saved to {model_path}, scaler to {scaler_path}")
            return True
        except Exception as e:
            logger.error(f"Error saving model: {str(e)}")
            return False

    def load_model(self, model_path: str, scaler_path: str) -> bool:
        """Load model and scaler from files"""
        try:
            model_data = joblib.load(model_path)
            self.model = model_data["model"]
            self.feature_columns = model_data["feature_columns"]
            self.target_column = model_data["target_column"]
            self.model_type = model_data["model_type"]
            self.scaler = joblib.load(scaler_path)
            self.is_trained = True
            logger.info(f"Model loaded from {model_path}, scaler from {scaler_path}")
            return True
        except Exception as e:
            logger.error(f"Error loading model: {str(e)}")
            return False


class RiskAssessmentModel:
    """Model for assessing trading risk with lazy loading"""

    def __init__(self):
        self.model = None
        self.scaler = None
        self._sklearn_loaded = False
        self.is_trained = False
        self.feature_columns = []

        # Initialize immediately
        self._ensure_sklearn_loaded()

    def _ensure_sklearn_loaded(self):
        """Lazy load sklearn modules only when needed"""
        if self._sklearn_loaded:
            return

        from sklearn.ensemble import RandomForestRegressor
        from sklearn.preprocessing import StandardScaler
        self.model = RandomForestRegressor(n_estimators=50, random_state=42)
        self.scaler = StandardScaler()
        self._sklearn_loaded = True

    def prepare_risk_features(self, df: pd.DataFrame) -> pd.DataFrame:
        """Prepare features for risk assessment"""
        features_df = df.copy()

        # Volatility measures
        features_df["daily_volatility"] = (
            features_df["close"].pct_change().rolling(20).std()
        )
        features_df["range_volatility"] = (
            features_df["high"] - features_df["low"]
        ) / features_df["close"]

        # Volume analysis
        features_df["volume_trend"] = (
            features_df["volume"].pct_change().rolling(5).mean()
        )

        # Price momentum
        features_df["momentum_5"] = (
            features_df["close"] / features_df["close"].shift(5) - 1
        )
        features_df["momentum_20"] = (
            features_df["close"] / features_df["close"].shift(20) - 1
        )

        # Technical indicators
        features_df["rsi"] = self._calculate_rsi(features_df["close"])
        features_df["bb_position"] = self._calculate_bb_position(features_df)

        # Target: future volatility (risk)
        features_df["future_volatility"] = (
            features_df["close"].pct_change().shift(-5).rolling(5).std()
        )

        features_df = features_df.dropna()

        return features_df

    def train(self, df: pd.DataFrame) -> Dict[str, Any]:
        """Train risk assessment model"""
        # Lazy load sklearn
        self._ensure_sklearn_loaded()
        from sklearn.metrics import mean_squared_error, r2_score
        from sklearn.model_selection import train_test_split

        features_df = self.prepare_risk_features(df)

        feature_cols = [
            "daily_volatility",
            "range_volatility",
            "volume_trend",
            "momentum_5",
            "momentum_20",
            "rsi",
            "bb_position",
        ]

        X = features_df[feature_cols]
        y = features_df["future_volatility"]

        X_scaled = self.scaler.fit_transform(X)

        X_train, X_test, y_train, y_test = train_test_split(
            X_scaled, y, test_size=0.2, random_state=42
        )

        self.model.fit(X_train, y_train)
        self.is_trained = True

        # Evaluate
        train_pred = self.model.predict(X_train)
        test_pred = self.model.predict(X_test)

        metrics = {
            "train_mse": mean_squared_error(y_train, train_pred),
            "test_mse": mean_squared_error(y_test, test_pred),
            "train_r2": r2_score(y_train, train_pred),
            "test_r2": r2_score(y_test, test_pred),
        }

        logger.info(f"Trained risk model - Test R²: {metrics['test_r2']:.4f}")
        return metrics

    def assess_risk(self, df: pd.DataFrame) -> float:
        """Assess risk level (0-1, higher = riskier)"""
        if not self.is_trained or df.empty:
            return 0.5

        features_df = self.prepare_risk_features(df)

        if features_df.empty:
            return 0.5

        feature_cols = [
            "daily_volatility",
            "range_volatility",
            "volume_trend",
            "momentum_5",
            "momentum_20",
            "rsi",
            "bb_position",
        ]

        X = features_df[feature_cols].iloc[-1:]  # Use latest data
        X_scaled = self.scaler.transform(X)

        risk_score = self.model.predict(X_scaled)[0]

        # Normalize to 0-1 scale (assuming max volatility of 10%)
        normalized_risk = min(risk_score / 0.10, 1.0)

        return normalized_risk

    def _calculate_rsi(self, prices: pd.Series, period: int = 14) -> pd.Series:
        """Calculate RSI"""
        delta = prices.diff()
        gain = (delta.where(delta > 0, 0)).rolling(window=period).mean()
        loss = (-delta.where(delta < 0, 0)).rolling(window=period).mean()
        rs = gain / loss
        rsi = 100 - (100 / (1 + rs))
        return rsi

    def _calculate_bb_position(self, df: pd.DataFrame, period: int = 20) -> pd.Series:
        """Calculate Bollinger Band position"""
        sma = df["close"].rolling(window=period).mean()
        std = df["close"].rolling(window=period).std()
        upper = sma + 2 * std
        lower = sma - 2 * std

        bb_position = (df["close"] - lower) / (upper - lower)
        return bb_position
