# Stock Agent API Reference

## Overview

The Stock Agent is a comprehensive automated stock trading system built with Python. This document provides detailed API reference for all modules, classes, and functions.

## Table of Contents

1. [Agent Module](#agent-module)
2. [Data Module](#data-module)
3. [Analysis Module](#analysis-module)
4. [Trading Module](#trading-module)
5. [Models Module](#models-module)
6. [Database Module](#database-module)
7. [Utils Module](#utils-module)
8. [Configuration](#configuration)
9. [Scripts](#scripts)

---

## Agent Module

### StockAgent Class

Main orchestrator for the automated stock trading system.

#### Constructor
```python
StockAgent(config_path: str = 'config/settings.py')
```

**Parameters:**
- `config_path` (str): Path to configuration file

#### Methods

##### start()
Starts the trading agent with continuous monitoring and execution.
```python
start() -> None
```

##### stop()
Stops the trading agent gracefully.
```python
stop() -> None
```

##### _perform_trading_cycle()
Executes one complete trading cycle (data fetching, analysis, decision making, order execution).
```python
_perform_trading_cycle() -> Dict[str, Any]
```

**Returns:** Dictionary containing cycle results and metrics

##### get_status()
Returns current agent status and performance metrics.
```python
get_status() -> Dict[str, Any]
```

**Returns:** Status dictionary with agent state, portfolio info, and performance metrics

### DecisionEngine Class

Intelligent decision engine combining multiple analysis methods.

#### Constructor
```python
DecisionEngine(config: Dict[str, Any])
```

#### Methods

##### make_decision(symbol: str, data: pd.DataFrame, context: Dict[str, Any]) -> Dict[str, Any]
Makes trading decisions based on comprehensive analysis.

**Parameters:**
- `symbol` (str): Stock symbol
- `data` (pd.DataFrame): Historical price data
- `context` (Dict[str, Any]): Additional context information

**Returns:** Decision dictionary with action, confidence, and reasoning

##### _analyze_technical_signals(symbol: str, data: pd.DataFrame) -> Dict[str, float]
Analyzes technical indicators and generates signals.

##### _analyze_fundamental_signals(symbol: str, fundamentals: Dict[str, Any]) -> Dict[str, float]
Analyzes fundamental data and generates signals.

##### _analyze_sentiment_signals(symbol: str, sentiment_data: Dict[str, Any]) -> Dict[str, float]
Analyzes sentiment data and generates signals.

##### _combine_signals(signals: Dict[str, Dict[str, float]]) -> Dict[str, float]
Combines multiple signal types into final decision.

### StrategyManager Class

Manages trading strategies and their execution.

#### Constructor
```python
StrategyManager(config: Dict[str, Any])
```

#### Methods

##### execute_strategy(strategy_name: str, symbol: str, data: pd.DataFrame, context: Dict[str, Any]) -> Dict[str, Any]
Executes a specific trading strategy.

##### _momentum_strategy(symbol: str, data: pd.DataFrame, params: Dict[str, Any]) -> Dict[str, Any]
Implements momentum-based trading strategy.

##### _mean_reversion_strategy(symbol: str, data: pd.DataFrame, params: Dict[str, Any]) -> Dict[str, Any]
Implements mean reversion trading strategy.

##### _rsi_divergence_strategy(symbol: str, data: pd.DataFrame, params: Dict[str, Any]) -> Dict[str, Any]
Implements RSI divergence trading strategy.

##### _bollinger_bands_strategy(symbol: str, data: pd.DataFrame, params: Dict[str, Any]) -> Dict[str, Any]
Implements Bollinger Bands trading strategy.

##### _macd_crossover_strategy(symbol: str, data: pd.DataFrame, params: Dict[str, Any]) -> Dict[str, Any]
Implements MACD crossover trading strategy.

##### _ml_enhanced_strategy(symbol: str, data: pd.DataFrame, params: Dict[str, Any]) -> Dict[str, Any]
Implements machine learning enhanced trading strategy.

---

## Data Module

### DataFetcher Class

Unified interface for all data collection operations.

#### Constructor
```python
DataFetcher(config: Dict[str, Any])
```

#### Methods

##### update_all_stocks(symbols: List[str]) -> Dict[str, Any]
Updates data for all specified stocks.

**Parameters:**
- `symbols` (List[str]): List of stock symbols to update

**Returns:** Update results dictionary

##### fetch_stock_data(symbol: str, start_date: str = None, end_date: str = None) -> pd.DataFrame
Fetches comprehensive stock data including prices, fundamentals, and news.

##### get_historical_prices(symbol: str, period: str = '2y') -> pd.DataFrame
Retrieves historical price data.

##### get_fundamentals(symbol: str) -> Dict[str, Any]
Retrieves fundamental financial data.

##### get_news_sentiment(symbol: str, days: int = 7) -> Dict[str, float]
Retrieves and analyzes news sentiment.

### MarketData Class

Market data collection from Yahoo Finance and Alpha Vantage.

#### Methods

##### get_historical_data(symbol: str, start_date: str = None, end_date: str = None) -> pd.DataFrame
Fetches historical price data.

##### get_intraday_data(symbol: str, interval: str = '5m') -> pd.DataFrame
Fetches intraday price data.

##### get_fundamentals_data(symbol: str) -> Dict[str, Any]
Fetches fundamental data.

##### get_options_data(symbol: str) -> pd.DataFrame
Fetches options chain data.

### NewsScraper Class

News article collection and processing.

#### Methods

##### get_news_api_articles(symbol: str, days: int = 7) -> List[Dict[str, Any]]
Fetches news articles from News API.

##### get_rss_feed_articles(feed_url: str) -> List[Dict[str, Any]]
Fetches articles from RSS feeds.

##### search_stock_news(symbol: str, query: str = None) -> List[Dict[str, Any]]
Searches for stock-related news.

### SentimentAnalyzer Class

Natural language processing for sentiment analysis.

#### Methods

##### analyze_text_sentiment(text: str) -> Dict[str, float]
Analyzes sentiment of text using multiple methods.

##### analyze_news_sentiment(articles: List[Dict[str, Any]]) -> Dict[str, float]
Analyzes sentiment of news articles.

##### get_market_sentiment(symbol: str) -> Dict[str, float]
Gets overall market sentiment for a symbol.

---

## Analysis Module

### TechnicalAnalysis Class

Technical analysis indicators and signals.

#### Methods

##### calculate_sma(data: pd.DataFrame, period: int = 20) -> pd.Series
Calculates Simple Moving Average.

##### calculate_rsi(data: pd.DataFrame, period: int = 14) -> pd.Series
Calculates Relative Strength Index.

##### calculate_macd(data: pd.DataFrame, fast: int = 12, slow: int = 26, signal: int = 9) -> pd.DataFrame
Calculates MACD indicator.

##### calculate_bollinger_bands(data: pd.DataFrame, period: int = 20, std: float = 2.0) -> pd.DataFrame
Calculates Bollinger Bands.

##### calculate_stochastic(data: pd.DataFrame, k_period: int = 14, d_period: int = 3) -> pd.DataFrame
Calculates Stochastic Oscillator.

##### calculate_adx(data: pd.DataFrame, period: int = 14) -> pd.Series
Calculates Average Directional Index.

##### generate_signals(data: pd.DataFrame) -> pd.DataFrame
Generates trading signals from technical indicators.

### FundamentalAnalysis Class

Fundamental analysis tools and valuation metrics.

#### Methods

##### calculate_pe_ratio(price: float, eps: float) -> float
Calculates Price-to-Earnings ratio.

##### calculate_pb_ratio(price: float, bvps: float) -> float
Calculates Price-to-Book ratio.

##### calculate_roe(net_income: float, equity: float) -> float
Calculates Return on Equity.

##### calculate_roa(net_income: float, assets: float) -> float
Calculates Return on Assets.

##### calculate_debt_to_equity(total_debt: float, equity: float) -> float
Calculates Debt-to-Equity ratio.

##### calculate_dcf_value(fcf: List[float], wacc: float, growth_rate: float) -> float
Calculates intrinsic value using DCF model.

##### calculate_altman_z_score(working_capital: float, retained_earnings: float, ebit: float, market_cap: float, sales: float, total_assets: float, total_liabilities: float) -> float
Calculates Altman Z-Score for bankruptcy prediction.

##### calculate_piotroski_score(fundamentals: Dict[str, Any]) -> int
Calculates Piotroski F-Score for fundamental quality.

### PatternRecognition Class

Chart pattern recognition and analysis.

#### Methods

##### detect_double_top(data: pd.DataFrame) -> List[Dict[str, Any]]
Detects double top patterns.

##### detect_double_bottom(data: pd.DataFrame) -> List[Dict[str, Any]]
Detects double bottom patterns.

##### detect_head_and_shoulders(data: pd.DataFrame) -> List[Dict[str, Any]]
Detects head and shoulders patterns.

##### detect_triangles(data: pd.DataFrame) -> List[Dict[str, Any]]
Detects triangle patterns.

##### detect_flags(data: pd.DataFrame) -> List[Dict[str, Any]]
Detects flag patterns.

##### detect_candlestick_patterns(data: pd.DataFrame) -> List[Dict[str, Any]]
Detects candlestick patterns.

### TechnicalIndicators Class

Custom technical indicators beyond standard libraries.

#### Methods

##### calculate_ichimoku_cloud(data: pd.DataFrame) -> pd.DataFrame
Calculates Ichimoku Cloud indicator.

##### calculate_keltner_channels(data: pd.DataFrame, period: int = 20, multiplier: float = 2.0) -> pd.DataFrame
Calculates Keltner Channels.

##### calculate_vortex(data: pd.DataFrame, period: int = 14) -> pd.DataFrame
Calculates Vortex Indicator.

##### calculate_chande_momentum_oscillator(data: pd.DataFrame, period: int = 20) -> pd.Series
Calculates Chande Momentum Oscillator.

##### calculate_ultimate_oscillator(data: pd.DataFrame, short_period: int = 7, medium_period: int = 14, long_period: int = 28) -> pd.Series
Calculates Ultimate Oscillator.

##### calculate_composite_indicator(data: pd.DataFrame) -> pd.Series
Calculates composite technical indicator.

---

## Trading Module

### BrokerInterface Class

Alpaca API integration for trading operations.

#### Constructor
```python
BrokerInterface(config: Dict[str, Any])
```

#### Methods

##### get_account_info() -> Dict[str, Any]
Retrieves account information.

##### get_positions() -> List[Dict[str, Any]]
Retrieves current positions.

##### place_market_order(symbol: str, qty: float, side: str) -> Dict[str, Any]
Places market order.

##### place_limit_order(symbol: str, qty: float, side: str, price: float) -> Dict[str, Any]
Places limit order.

##### place_stop_order(symbol: str, qty: float, side: str, stop_price: float) -> Dict[str, Any]
Places stop order.

##### cancel_order(order_id: str) -> bool
Cancels an order.

##### get_order_status(order_id: str) -> Dict[str, Any]
Gets order status.

### OrderManager Class

Order execution and management with risk controls.

#### Constructor
```python
OrderManager(broker: BrokerInterface, risk_manager: RiskManager, config: Dict[str, Any])
```

#### Methods

##### calculate_position_size(symbol: str, price: float, risk_amount: float) -> float
Calculates position size based on risk management.

##### validate_order(symbol: str, qty: float, price: float, order_type: str) -> bool
Validates order parameters.

##### execute_order(symbol: str, qty: float, order_type: str, **kwargs) -> Dict[str, Any]
Executes order with validation and risk checks.

##### monitor_orders() -> List[Dict[str, Any]]
Monitors active orders.

##### cancel_all_orders() -> bool
Cancels all active orders.

### PortfolioManager Class

Portfolio optimization and rebalancing.

#### Constructor
```python
PortfolioManager(broker: BrokerInterface, config: Dict[str, Any])
```

#### Methods

##### get_portfolio_allocation() -> Dict[str, float]
Gets current portfolio allocation.

##### optimize_portfolio(expected_returns: pd.Series, covariance_matrix: pd.DataFrame) -> Dict[str, float]
Optimizes portfolio using Modern Portfolio Theory.

##### rebalance_portfolio(target_allocation: Dict[str, float]) -> Dict[str, Any]
Rebalances portfolio to target allocation.

##### calculate_portfolio_metrics() -> Dict[str, float]
Calculates portfolio performance metrics.

##### get_sector_allocation() -> Dict[str, float]
Gets sector-wise allocation.

### RiskManager Class

Risk assessment and control systems.

#### Constructor
```python
RiskManager(config: Dict[str, Any])
```

#### Methods

##### calculate_var(returns: pd.Series, confidence: float = 0.95) -> float
Calculates Value at Risk.

##### calculate_max_drawdown(returns: pd.Series) -> float
Calculates maximum drawdown.

##### assess_trade_risk(symbol: str, qty: float, price: float) -> Dict[str, float]
Assesses risk of a potential trade.

##### check_portfolio_risk() -> Dict[str, Any]
Checks overall portfolio risk.

##### emergency_stop() -> bool
Executes emergency stop procedure.

##### validate_position_limits(symbol: str, qty: float) -> bool
Validates position size limits.

---

## Models Module

### PricePredictionModel Class

Machine learning model for price prediction.

#### Constructor
```python
PricePredictionModel(config: Dict[str, Any])
```

#### Methods

##### train(X: pd.DataFrame, y: pd.Series) -> None
Trains the price prediction model.

##### predict(X: pd.DataFrame) -> np.ndarray
Makes price predictions.

##### evaluate(X: pd.DataFrame, y: pd.Series) -> Dict[str, float]
Evaluates model performance.

##### save_model(path: str) -> None
Saves trained model.

##### load_model(path: str) -> None
Loads trained model.

### RiskAssessmentModel Class

Machine learning model for risk assessment.

#### Constructor
```python
RiskAssessmentModel(config: Dict[str, Any])
```

#### Methods

##### train(X: pd.DataFrame, y: pd.Series) -> None
Trains the risk assessment model.

##### predict_risk(X: pd.DataFrame) -> np.ndarray
Predicts risk levels.

##### evaluate(X: pd.DataFrame, y: pd.Series) -> Dict[str, float]
Evaluates model performance.

### PredictionEngine Class

ML prediction pipeline and trading signal generation.

#### Constructor
```python
PredictionEngine(price_model: PricePredictionModel, risk_model: RiskAssessmentModel, config: Dict[str, Any])
```

#### Methods

##### predict_price(symbol: str, data: pd.DataFrame) -> Dict[str, Any]
Predicts future price movements.

##### assess_risk(symbol: str, data: pd.DataFrame) -> Dict[str, Any]
Assesses trading risk.

##### generate_trading_signal(symbol: str, data: pd.DataFrame) -> Dict[str, Any]
Generates trading signals using ML models.

##### update_models(symbol: str, new_data: pd.DataFrame) -> None
Updates models with new data.

### BacktestingEngine Class

Comprehensive backtesting engine for strategy evaluation.

#### Constructor
```python
BacktestingEngine(config: Dict[str, Any])
```

#### Methods

##### run_backtest(symbol: str, data: pd.DataFrame, strategy_config: Dict[str, Any]) -> Dict[str, Any]
Runs backtest for a trading strategy.

##### calculate_performance_metrics(returns: pd.Series) -> Dict[str, float]
Calculates comprehensive performance metrics.

##### calculate_risk_metrics(returns: pd.Series) -> Dict[str, float]
Calculates risk-related metrics.

##### generate_report(results: Dict[str, Any]) -> str
Generates detailed backtest report.

---

## Database Module

### DatabaseManager Class

Database operations interface for CRUD operations.

#### Constructor
```python
DatabaseManager(config: Dict[str, Any])
```

#### Methods

##### add_stock(symbol: str, name: str, sector: str) -> bool
Adds stock to database.

##### update_stock_prices(symbol: str, prices: pd.DataFrame) -> bool
Updates stock price data.

##### get_stock_data(symbol: str, start_date: str = None, end_date: str = None) -> pd.DataFrame
Retrieves stock data.

##### add_fundamentals(symbol: str, fundamentals: Dict[str, Any]) -> bool
Adds fundamental data.

##### add_news_article(article: Dict[str, Any]) -> bool
Adds news article.

##### add_trade(trade: Dict[str, Any]) -> bool
Records trade execution.

##### update_portfolio(portfolio: Dict[str, Any]) -> bool
Updates portfolio information.

##### get_portfolio_history() -> pd.DataFrame
Retrieves portfolio history.

---

## Utils Module

### Helpers Module

Utility functions for data processing and calculations.

#### Functions

##### safe_divide(numerator: float, denominator: float, default: float = 0.0) -> float
Safely divides two numbers with default fallback.

##### calculate_moving_average(data: pd.Series, window: int) -> pd.Series
Calculates moving average.

##### calculate_percentage_change(old_value: float, new_value: float) -> float
Calculates percentage change.

##### format_currency(amount: float, currency: str = '$') -> str
Formats amount as currency string.

##### calculate_volatility(returns: pd.Series) -> float
Calculates volatility from returns.

### Formatters Module

Data formatting and report generation utilities.

#### DataFormatter Class

##### format_price_data(data: pd.DataFrame) -> pd.DataFrame
Formats price data for display.

##### format_fundamentals(data: Dict[str, Any]) -> Dict[str, Any]
Formats fundamental data.

##### format_portfolio_data(data: Dict[str, Any]) -> Dict[str, Any]
Formats portfolio data.

#### ReportGenerator Class

##### generate_performance_report(metrics: Dict[str, Any]) -> str
Generates performance report.

##### generate_trade_report(trades: List[Dict[str, Any]]) -> str
Generates trade report.

##### generate_risk_report(risk_metrics: Dict[str, Any]) -> str
Generates risk report.

#### ExportFormatter Class

##### export_to_csv(data: pd.DataFrame, filename: str) -> bool
Exports data to CSV.

##### export_to_excel(data: Dict[str, pd.DataFrame], filename: str) -> bool
Exports data to Excel.

##### export_to_json(data: Dict[str, Any], filename: str) -> bool
Exports data to JSON.

### Validators Module

Data and input validation utilities.

#### DataValidator Class

##### validate_price_data(data: pd.DataFrame) -> bool
Validates price data structure.

##### validate_fundamentals(data: Dict[str, Any]) -> bool
Validates fundamental data.

##### validate_trade_data(data: Dict[str, Any]) -> bool
Validates trade data.

#### InputValidator Class

##### validate_symbol(symbol: str) -> bool
Validates stock symbol format.

##### validate_quantity(quantity: float) -> bool
Validates order quantity.

##### validate_price(price: float) -> bool
Validates price value.

#### BusinessLogicValidator Class

##### validate_portfolio_allocation(allocation: Dict[str, float]) -> bool
Validates portfolio allocation.

##### validate_risk_limits(risk_metrics: Dict[str, float]) -> bool
Validates risk limits.

##### validate_strategy_parameters(params: Dict[str, Any]) -> bool
Validates strategy parameters.

#### DataQualityChecker Class

##### check_data_completeness(data: pd.DataFrame) -> Dict[str, float]
Checks data completeness.

##### check_data_accuracy(data: pd.DataFrame) -> Dict[str, Any]
Checks data accuracy.

##### detect_outliers(data: pd.Series) -> List[int]
Detects outliers in data.

---

## Configuration

### Settings Module

Centralized configuration management.

#### Key Configuration Variables

- `API_KEYS`: Dictionary of API credentials
- `TRADING_CONFIG`: Trading parameters and limits
- `RISK_CONFIG`: Risk management settings
- `DATA_CONFIG`: Data collection settings
- `ML_CONFIG`: Machine learning parameters
- `LOGGING_CONFIG`: Logging configuration

### API Keys Template

Template file for API credentials storage.

#### Required Keys

- `ALPACA_API_KEY`: Alpaca trading API key
- `ALPACA_SECRET_KEY`: Alpaca trading secret key
- `ALPHA_VANTAGE_API_KEY`: Alpha Vantage API key
- `NEWS_API_KEY`: News API key

### Logging Configuration

Logging system configuration and utilities.

#### Functions

##### setup_logging() -> None
Sets up logging configuration.

##### get_logger(name: str) -> logging.Logger
Gets configured logger instance.

---

## Scripts

### run_agent.py

Command-line interface for running the stock agent.

#### Usage
```bash
python scripts/run_agent.py [command] [options]
```

#### Commands

- `start`: Start the trading agent
- `stop`: Stop the trading agent
- `status`: Show agent status
- `backtest`: Run backtesting

### backtest.py

Dedicated backtesting script with comparison and export capabilities.

#### Usage
```bash
python scripts/backtest.py [strategy] [symbol] [options]
```

### data_pipeline.py

Data pipeline script for collection, processing, and storage operations.

#### Usage
```bash
python scripts/data_pipeline.py [command] [options]
```

#### Commands

- `update`: Update all data
- `backfill`: Backfill historical data
- `validate`: Validate data integrity
- `export`: Export data to files

---

## Error Handling

All modules implement comprehensive error handling with appropriate logging. Common exceptions include:

- `APIError`: API communication errors
- `ValidationError`: Data validation failures
- `RiskError`: Risk limit violations
- `DatabaseError`: Database operation failures
- `ConfigurationError`: Configuration issues

## Dependencies

### Core Dependencies
- pandas>=1.3.0
- numpy>=1.21.0
- scikit-learn>=1.0.0
- sqlalchemy>=1.4.0
- alpaca-py>=0.5.0
- yfinance>=0.1.0
- requests>=2.25.0

### ML Dependencies
- transformers>=4.0.0
- torch>=1.9.0
- tensorflow>=2.6.0

### Analysis Dependencies
- ta>=0.10.0
- nltk>=3.6.0
- textblob>=0.17.0

### Utilities
- python-dotenv>=0.19.0
- matplotlib>=3.4.0
- seaborn>=0.11.0
- plotly>=5.0.0

## Performance Considerations

- Database queries are optimized with proper indexing
- ML models use efficient algorithms and feature selection
- Data processing uses vectorized operations where possible
- Memory usage is monitored and managed
- API rate limits are respected with appropriate delays

## Security Notes

- API keys are stored securely using environment variables
- Database connections use parameterized queries
- Input validation prevents injection attacks
- Logging avoids sensitive data exposure
- Risk management prevents catastrophic losses
