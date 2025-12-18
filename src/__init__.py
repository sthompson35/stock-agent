"""
Stock Agent - Automated Stock Trading System

A comprehensive stock trading agent with ML capabilities, real-time data processing,
technical/fundamental analysis, risk management, and automated execution.

Modules:
- agent: Core agent logic, decision engine, and strategy management
- data: Data collection from multiple sources (market data, news, sentiment)
- analysis: Technical and fundamental analysis tools
- trading: Broker integration, order management, portfolio optimization, risk control
- models: Machine learning models for prediction and backtesting
- database: Database models and operations
- utils: Utility functions, formatters, and validators

Usage:
    from stock_agent import StockAgent

    agent = StockAgent()
    agent.start()
"""

__version__ = "1.0.0"
__author__ = "Stock Agent Team"
__description__ = "Automated Stock Trading System with ML Capabilities"

from .agent import DecisionEngine, StockAgent, StrategyManager
from .analysis import FundamentalAnalysis, TechnicalAnalysis
from .data import DataFetcher
from .database import DatabaseManager
from .models import BacktestingEngine, PredictionEngine
from .trading import PortfolioManager, RiskManager
from .utils import DataFormatter, ReportGenerator

__all__ = [
    "StockAgent",
    "DecisionEngine",
    "StrategyManager",
    "DataFetcher",
    "TechnicalAnalysis",
    "FundamentalAnalysis",
    "PortfolioManager",
    "RiskManager",
    "PredictionEngine",
    "BacktestingEngine",
    "DatabaseManager",
    "DataFormatter",
    "ReportGenerator",
]
