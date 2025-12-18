from datetime import datetime
from typing import Any, Dict, List

import pandas as pd
from database.db_manager import DatabaseManager

from config.logging_config import get_logger
from data.data_fetcher import DataFetcher

from .ml_models import PricePredictionModel, RiskAssessmentModel

logger = get_logger(__name__)


class PredictionEngine:
    """Engine for making price predictions and risk assessments with lazy model loading"""

    def __init__(self):
        self.data_fetcher = DataFetcher()
        self.db_manager = DatabaseManager()
        self.price_model = PricePredictionModel()
        self.risk_model = RiskAssessmentModel()
        self.models_cache = {}  # Cache trained models

    def _ensure_models_loaded(self):
        """Ensure ML models are properly initialized"""
        # This method ensures models are ready for use
        # Models are lazy-loaded when first needed, so this is mainly a placeholder
        # for future pre-loading logic if needed
        pass

    def predict_price(self, symbol: str, prediction_horizon: int = 1) -> Dict[str, Any]:
        """Predict future price for a symbol"""
        # Get historical data
        historical_data = self.data_fetcher.get_historical_data(symbol)

        if historical_data.empty:
            logger.warning(f"No historical data available for {symbol}")
            return {"error": "No historical data available"}

        # Check if we have a trained model for this symbol
        model_key = f"{symbol}_price"
        if model_key not in self.models_cache:
            # Train model
            metrics = self.price_model.train(historical_data)
            if not self.price_model.is_trained:
                return {"error": "Failed to train model"}

            self.models_cache[model_key] = {
                "model": self.price_model,
                "metrics": metrics,
                "trained_at": datetime.utcnow(),
            }

        # Make prediction
        current_data = historical_data.tail(50)  # Use recent data
        predicted_price = self.price_model.predict_next_price(current_data)

        if predicted_price == 0.0:
            return {"error": "Prediction failed"}

        current_price = historical_data["close"].iloc[-1]
        price_change = predicted_price - current_price
        price_change_pct = price_change / current_price

        # Get confidence based on model performance
        model_metrics = self.models_cache[model_key]["metrics"]
        confidence = model_metrics.get("test_r2", 0.5)

        prediction = {
            "symbol": symbol,
            "current_price": current_price,
            "predicted_price": predicted_price,
            "price_change": price_change,
            "price_change_pct": price_change_pct,
            "prediction_horizon": prediction_horizon,
            "confidence": confidence,
            "model_metrics": model_metrics,
            "timestamp": datetime.utcnow(),
        }

        logger.info(
            f"Price prediction for {symbol}: ${predicted_price:.2f} ({price_change_pct:.2%})"
        )
        return prediction

    def assess_risk(self, symbol: str) -> Dict[str, Any]:
        """Assess risk level for a symbol"""
        # Get historical data
        historical_data = self.data_fetcher.get_historical_data(symbol)

        if historical_data.empty:
            return {"error": "No historical data available"}

        # Check if we have a trained risk model for this symbol
        model_key = f"{symbol}_risk"
        if model_key not in self.models_cache:
            # Train risk model
            metrics = self.risk_model.train(historical_data)
            if not self.risk_model.is_trained:
                return {"error": "Failed to train risk model"}

            self.models_cache[model_key] = {
                "model": self.risk_model,
                "metrics": metrics,
                "trained_at": datetime.utcnow(),
            }

        # Assess risk
        current_data = historical_data.tail(50)
        risk_score = self.risk_model.assess_risk(current_data)

        # Interpret risk level
        if risk_score < 0.3:
            risk_level = "Low"
        elif risk_score < 0.7:
            risk_level = "Medium"
        else:
            risk_level = "High"

        assessment = {
            "symbol": symbol,
            "risk_score": risk_score,
            "risk_level": risk_level,
            "model_metrics": self.models_cache[model_key]["metrics"],
            "timestamp": datetime.utcnow(),
        }

        logger.info(f"Risk assessment for {symbol}: {risk_level} ({risk_score:.2f})")
        return assessment

    def generate_trading_signal(self, symbol: str) -> Dict[str, Any]:
        """Generate comprehensive trading signal"""
        # Get predictions and risk assessment
        price_prediction = self.predict_price(symbol)
        risk_assessment = self.assess_risk(symbol)

        if "error" in price_prediction or "error" in risk_assessment:
            return {"error": "Failed to generate signal"}

        # Combine signals
        price_change_pct = price_prediction["price_change_pct"]
        risk_score = risk_assessment["risk_score"]
        confidence = price_prediction["confidence"]

        # Signal logic
        if price_change_pct > 0.02 and risk_score < 0.6 and confidence > 0.6:
            signal = "BUY"
            strength = "Strong" if confidence > 0.8 else "Moderate"
        elif price_change_pct < -0.02 and risk_score < 0.6 and confidence > 0.6:
            signal = "SELL"
            strength = "Strong" if confidence > 0.8 else "Moderate"
        else:
            signal = "HOLD"
            strength = "Neutral"

        # Risk-adjusted position size
        if signal in ["BUY", "SELL"]:
            base_position_size = 0.1  # 10% of portfolio
            risk_adjustment = 1 - risk_score  # Lower risk = larger position
            position_size = base_position_size * risk_adjustment
        else:
            position_size = 0.0

        trading_signal = {
            "symbol": symbol,
            "signal": signal,
            "strength": strength,
            "position_size": position_size,
            "expected_return": price_change_pct,
            "risk_score": risk_score,
            "confidence": confidence,
            "price_prediction": price_prediction,
            "risk_assessment": risk_assessment,
            "generated_at": datetime.utcnow(),
        }

        logger.info(f"Trading signal for {symbol}: {signal} ({strength})")
        return trading_signal

    def backtest_signal(
        self, symbol: str, start_date: datetime, end_date: datetime
    ) -> Dict[str, Any]:
        """Backtest trading signals"""
        # Get historical data
        historical_data = self.data_fetcher.get_historical_data(
            symbol, start_date, end_date
        )

        if historical_data.empty:
            return {"error": "No historical data available"}

        # Generate signals for historical data
        portfolio_value = 10000  # Starting capital
        position = 0
        trades = []

        for i in range(
            50, len(historical_data) - 1
        ):  # Start after enough data for features
            window_data = historical_data.iloc[: i + 1]

            # Generate signal
            signal = self._generate_historical_signal(window_data)

            if signal["signal"] in ["BUY", "SELL"]:
                price = historical_data.iloc[i]["close"]
                next_price = historical_data.iloc[i + 1]["close"]

                if signal["signal"] == "BUY" and position == 0:
                    # Buy
                    shares = int((portfolio_value * signal["position_size"]) / price)
                    if shares > 0:
                        position = shares
                        portfolio_value -= shares * price
                        trades.append(
                            {
                                "type": "BUY",
                                "price": price,
                                "shares": shares,
                                "date": historical_data.index[i],
                            }
                        )

                elif signal["signal"] == "SELL" and position > 0:
                    # Sell
                    portfolio_value += position * price
                    trades.append(
                        {
                            "type": "SELL",
                            "price": price,
                            "shares": position,
                            "date": historical_data.index[i],
                        }
                    )
                    position = 0

                # Update portfolio value with current position
                portfolio_value += position * (next_price - price)

        # Calculate final portfolio value
        final_price = historical_data.iloc[-1]["close"]
        final_value = portfolio_value + position * final_price

        # Calculate performance metrics
        total_return = (final_value - 10000) / 10000
        buy_and_hold_return = (
            final_price - historical_data.iloc[50]["close"]
        ) / historical_data.iloc[50]["close"]

        backtest_results = {
            "symbol": symbol,
            "start_date": start_date,
            "end_date": end_date,
            "initial_capital": 10000,
            "final_value": final_value,
            "total_return": total_return,
            "buy_and_hold_return": buy_and_hold_return,
            "alpha": total_return - buy_and_hold_return,
            "total_trades": len(trades),
            "trades": trades,
        }

        logger.info(f"Backtest results for {symbol}: {total_return:.2%} return")
        return backtest_results

    def _generate_historical_signal(
        self, historical_data: pd.DataFrame
    ) -> Dict[str, Any]:
        """Generate signal from historical data (simplified)"""
        if len(historical_data) < 50:
            return {"signal": "HOLD", "position_size": 0.0}

        # Simple momentum strategy for backtesting
        recent_prices = historical_data["close"].tail(20)
        momentum = (
            recent_prices.iloc[-1] - recent_prices.iloc[0]
        ) / recent_prices.iloc[0]

        if momentum > 0.05:
            return {"signal": "BUY", "position_size": 0.1}
        elif momentum < -0.05:
            return {"signal": "SELL", "position_size": 0.1}
        else:
            return {"signal": "HOLD", "position_size": 0.0}

    def update_models(self, symbols: List[str]) -> Dict[str, Any]:
        """Update ML models for given symbols"""
        # Lazy load models when first needed
        self._ensure_models_loaded()

        results = {}

        for symbol in symbols:
            try:
                # Update price prediction model
                historical_data = self.data_fetcher.get_historical_data(symbol)
                if not historical_data.empty:
                    metrics = self.price_model.train(historical_data)
                    results[f"{symbol}_price"] = metrics

                    # Update risk model
                    risk_metrics = self.risk_model.train(historical_data)
                    results[f"{symbol}_risk"] = risk_metrics

                logger.info(f"Updated models for {symbol}")

            except Exception as e:
                logger.error(f"Error updating models for {symbol}: {str(e)}")
                results[symbol] = {"error": str(e)}

        return results

    def get_model_performance(self) -> Dict[str, Any]:
        """Get performance metrics for all cached models"""
        performance = {}

        for model_key, model_data in self.models_cache.items():
            performance[model_key] = {
                "metrics": model_data["metrics"],
                "trained_at": model_data["trained_at"],
                "age_hours": (
                    datetime.utcnow() - model_data["trained_at"]
                ).total_seconds()
                / 3600,
            }

        return performance

    def clear_model_cache(self) -> None:
        """Clear cached models"""
        self.models_cache = {}
        logger.info("Cleared model cache")
