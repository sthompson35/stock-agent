"""
Stock Agent Models Module

This module contains machine learning models and prediction engines for the stock trading agent.
Uses lazy imports to avoid loading heavy ML libraries during initialization.
"""

# Lazy imports to avoid loading heavy ML libraries on module import
def __getattr__(name):
    """Lazy load model classes only when accessed"""
    if name == "BacktestingEngine":
        from .backtesting import BacktestingEngine
        return BacktestingEngine
    elif name == "BacktestResult":
        from .backtesting import BacktestResult
        return BacktestResult
    elif name == "Portfolio":
        from .backtesting import Portfolio
        return Portfolio
    elif name == "PricePredictionModel":
        from .ml_models import PricePredictionModel
        return PricePredictionModel
    elif name == "RiskAssessmentModel":
        from .ml_models import RiskAssessmentModel
        return RiskAssessmentModel
    elif name == "PredictionEngine":
        from .prediction_engine import PredictionEngine
        return PredictionEngine
    raise AttributeError(f"module {__name__!r} has no attribute {name!r}")

__all__ = [
    "PricePredictionModel",
    "RiskAssessmentModel",
    "PredictionEngine",
    "BacktestingEngine",
    "BacktestResult",
    "Portfolio",
]
