# Stock Agent User Guide

## Overview

The Stock Agent is a comprehensive automated stock trading system that combines technical analysis, fundamental analysis, machine learning, and risk management to make intelligent trading decisions. This guide provides step-by-step instructions for setting up, configuring, and using the system.

## Table of Contents

1. [Quick Start](#quick-start)
2. [Installation](#installation)
3. [Configuration](#configuration)
4. [Running the Agent](#running-the-agent)
5. [Backtesting](#backtesting)
6. [Data Management](#data-management)
7. [Monitoring and Maintenance](#monitoring-and-maintenance)
8. [Troubleshooting](#troubleshooting)
9. [Advanced Usage](#advanced-usage)

---

## Quick Start

### Prerequisites

- Python 3.8 or higher
- Git
- API keys for Alpaca, Alpha Vantage, and News API
- SQLite database (included) or PostgreSQL/MySQL

### Basic Setup

1. **Clone the repository**:
   ```bash
   git clone <repository-url>
   cd stock-agent
   ```

2. **Install dependencies**:
   ```bash
   pip install -r requirements.txt
   ```

3. **Configure API keys**:
   ```bash
   cp config/api_keys.py.example config/api_keys.py
   # Edit config/api_keys.py with your API keys
   ```

4. **Run initial setup**:
   ```bash
   python setup.py develop
   ```

5. **Start the agent**:
   ```bash
   python scripts/run_agent.py start
   ```

---

## Installation

### System Requirements

- **Operating System**: Windows 10+, macOS 10.15+, Ubuntu 18.04+
- **Python**: 3.8 or higher
- **Memory**: Minimum 4GB RAM, recommended 8GB+
- **Storage**: Minimum 10GB free space
- **Network**: Stable internet connection for API access

### Python Environment Setup

1. **Create virtual environment**:
   ```bash
   python -m venv stock_agent_env
   source stock_agent_env/bin/activate  # On Windows: stock_agent_env\Scripts\activate
   ```

2. **Install dependencies**:
   ```bash
   pip install -r requirements.txt
   ```

3. **Verify installation**:
   ```bash
   python -c "import pandas, numpy, sklearn; print('Dependencies installed successfully')"
   ```

### Database Setup

The system uses SQLite by default, which requires no additional setup. For production use:

1. **PostgreSQL setup**:
   ```bash
   # Install PostgreSQL
   # Create database: stock_agent
   # Update config/settings.py with database URL
   ```

2. **Initialize database**:
   ```bash
   python -c "from src.database.db_manager import DatabaseManager; db = DatabaseManager(); db.initialize_database()"
   ```

---

## Configuration

### API Keys Configuration

1. **Obtain API keys**:
   - **Alpaca**: Sign up at alpaca.markets for paper/live trading accounts
   - **Alpha Vantage**: Get free API key at alphavantage.co
   - **News API**: Get API key at newsapi.org

2. **Configure keys**:
   ```python
   # config/api_keys.py
   ALPACA_API_KEY = "your_alpaca_api_key"
   ALPACA_SECRET_KEY = "your_alpaca_secret_key"
   ALPHA_VANTAGE_API_KEY = "your_alpha_vantage_key"
   NEWS_API_KEY = "your_news_api_key"
   ```

### Trading Configuration

```python
# config/settings.py - Key trading parameters
RISK_PER_TRADE = 0.02  # 2% risk per trade
MAX_POSITION_SIZE = 0.1  # Maximum 10% of portfolio per position
MAX_PORTFOLIO_RISK = 0.05  # Maximum 5% portfolio VaR
```

### Risk Management Settings

```python
# Risk limits
MAX_DRAWDOWN = 0.1  # Maximum 10% drawdown before stopping
POSITION_LIMITS = {
    'single_stock': 0.05,  # Max 5% in single stock
    'sector': 0.2  # Max 20% in single sector
}
```

### ML Model Configuration

```python
# ML settings
ML_CONFIG = {
    'price_prediction_model': 'random_forest',
    'risk_model': 'gradient_boosting',
    'prediction_threshold': 0.7,
    'retrain_frequency': 'daily'
}
```

---

## Running the Agent

### Basic Operation

1. **Start the agent**:
   ```bash
   python scripts/run_agent.py start
   ```

2. **Check status**:
   ```bash
   python scripts/run_agent.py status
   ```

3. **Stop the agent**:
   ```bash
   python scripts/run_agent.py stop
   ```

### Command Line Options

```bash
python scripts/run_agent.py [command] [options]

Commands:
  start     Start the trading agent
  stop      Stop the trading agent
  status    Show current status
  backtest  Run backtesting

Options:
  --config FILE    Configuration file path
  --symbols LIST   Comma-separated list of symbols
  --strategy NAME  Trading strategy to use
  --verbose        Enable verbose logging
```

### Running in Background

For production deployment:

```bash
# Using nohup (Linux/Mac)
nohup python scripts/run_agent.py start &

# Using screen
screen -S stock-agent
python scripts/run_agent.py start
# Ctrl+A, D to detach

# Check running processes
ps aux | grep run_agent.py
```

---

## Backtesting

### Running Backtests

1. **Basic backtest**:
   ```bash
   python scripts/backtest.py momentum AAPL
   ```

2. **Multiple symbols**:
   ```bash
   python scripts/backtest.py momentum AAPL,MSFT,GOOGL
   ```

3. **Custom parameters**:
   ```bash
   python scripts/backtest.py momentum AAPL --lookback 30 --threshold 0.03
   ```

### Backtesting Strategies

Available strategies:
- `momentum`: Price momentum-based trading
- `mean_reversion`: Mean reversion strategy
- `rsi_divergence`: RSI divergence signals
- `bollinger_bands`: Bollinger Bands strategy
- `macd_crossover`: MACD crossover strategy
- `ml_enhanced`: Machine learning enhanced

### Backtest Results

Backtest output includes:
- **Total Return**: Overall strategy performance
- **Sharpe Ratio**: Risk-adjusted returns
- **Max Drawdown**: Largest peak-to-trough decline
- **Win Rate**: Percentage of profitable trades
- **Trade Count**: Number of trades executed

### Exporting Results

```bash
# Export to CSV
python scripts/backtest.py momentum AAPL --export results.csv

# Export to Excel
python scripts/backtest.py momentum AAPL --export results.xlsx
```

---

## Data Management

### Data Pipeline Operations

1. **Update all data**:
   ```bash
   python scripts/data_pipeline.py update
   ```

2. **Backfill historical data**:
   ```bash
   python scripts/data_pipeline.py backfill --symbols AAPL,MSFT --years 5
   ```

3. **Validate data integrity**:
   ```bash
   python scripts/data_pipeline.py validate
   ```

4. **Export data**:
   ```bash
   python scripts/data_pipeline.py export --format csv
   ```

### Data Sources

The system collects data from:
- **Yahoo Finance**: Historical prices and fundamentals
- **Alpha Vantage**: Intraday data and additional fundamentals
- **News API**: Financial news and articles
- **RSS Feeds**: Additional news sources

### Data Storage

Data is stored in:
- **SQLite/PostgreSQL**: Structured data (prices, fundamentals, trades)
- **CSV/Parquet**: Bulk data exports
- **Pickle**: ML model artifacts

---

## Monitoring and Maintenance

### System Monitoring

1. **Check system health**:
   ```bash
   python scripts/run_agent.py status
   ```

2. **View logs**:
   ```bash
   tail -f logs/stock_agent.log
   ```

3. **Monitor performance**:
   ```bash
   # Performance metrics are logged automatically
   grep "PERFORMANCE" logs/stock_agent.log
   ```

### Database Maintenance

1. **Backup database**:
   ```bash
   cp data/stock_agent.db data/stock_agent_backup_$(date +%Y%m%d).db
   ```

2. **Optimize database**:
   ```bash
   python -c "from src.database.db_manager import DatabaseManager; db = DatabaseManager(); db.optimize_database()"
   ```

3. **Clean old data**:
   ```bash
   python scripts/data_pipeline.py clean --days 365
   ```

### Model Maintenance

1. **Retrain ML models**:
   ```bash
   python -c "from src.models.prediction_engine import PredictionEngine; pe = PredictionEngine(); pe.retrain_models()"
   ```

2. **Update model parameters**:
   ```bash
   # Edit config/settings.py ML_CONFIG section
   ```

3. **Validate model performance**:
   ```bash
   python scripts/backtest.py ml_enhanced AAPL --validate-models
   ```

---

## Troubleshooting

### Common Issues

#### 1. API Connection Errors

**Symptoms**: "Connection timeout" or "API rate limit exceeded"

**Solutions**:
- Check internet connection
- Verify API keys are correct
- Wait for rate limit reset (usually 1 minute)
- Check API service status

#### 2. Database Errors

**Symptoms**: "Database locked" or "Connection failed"

**Solutions**:
- Ensure database file is not corrupted
- Check file permissions
- Restart the application
- Consider using PostgreSQL for concurrent access

#### 3. Memory Errors

**Symptoms**: "Out of memory" or slow performance

**Solutions**:
- Reduce data batch sizes in configuration
- Implement data chunking for large datasets
- Monitor memory usage with system tools
- Consider upgrading system RAM

#### 4. Trading Errors

**Symptoms**: Orders not executing or rejected

**Solutions**:
- Verify Alpaca account has sufficient funds
- Check position limits and risk settings
- Ensure market is open for trading
- Verify order parameters are valid

### Debug Mode

Enable debug logging for detailed troubleshooting:

```python
# config/settings.py
LOGGING_CONFIG = {
    'level': 'DEBUG',
    'format': '%(asctime)s - %(name)s - %(levelname)s - %(message)s'
}
```

### Log Analysis

```bash
# Search for errors
grep "ERROR" logs/stock_agent.log

# Check recent activity
tail -50 logs/stock_agent.log

# Monitor specific component
grep "DecisionEngine" logs/stock_agent.log
```

### Performance Tuning

1. **Database optimization**:
   ```sql
   -- Create indexes on frequently queried columns
   CREATE INDEX idx_stock_prices_symbol_date ON stock_prices(symbol, date);
   CREATE INDEX idx_trades_symbol_timestamp ON trades(symbol, timestamp);
   ```

2. **Memory optimization**:
   ```python
   # config/settings.py
   DATA_CONFIG = {
       'batch_size': 1000,  # Reduce for memory-constrained systems
       'cache_size': 100    # Limit cached data
   }
   ```

3. **API optimization**:
   ```python
   # Respect rate limits
   API_CONFIG = {
       'requests_per_minute': 50,
       'backoff_factor': 2
   }
   ```

---

## Advanced Usage

### Custom Strategies

1. **Create custom strategy**:
   ```python
   # src/agent/strategy_manager.py
   def custom_strategy(self, symbol, data, params):
       # Implement your strategy logic
       signals = self.technical_analysis.generate_signals(data)
       # Custom logic here
       return signals
   ```

2. **Add to strategy manager**:
   ```python
   self.strategies['custom'] = self.custom_strategy
   ```

### ML Model Customization

1. **Add new ML model**:
   ```python
   # src/models/ml_models.py
   class CustomPriceModel(PricePredictionModel):
       def __init__(self, config):
           super().__init__(config)
           # Custom model initialization
   ```

2. **Integrate with prediction engine**:
   ```python
   # src/models/prediction_engine.py
   def predict_with_custom_model(self, symbol, data):
       model = CustomPriceModel(self.config)
       return model.predict(data)
   ```

### Custom Indicators

1. **Add technical indicator**:
   ```python
   # src/analysis/technical_indicators.py
   def custom_indicator(self, data, period=14):
       # Implement custom indicator logic
       return custom_indicator_values
   ```

2. **Use in analysis**:
   ```python
   custom_signal = self.technical_indicators.custom_indicator(data)
   ```

### API Integration

1. **Add new data source**:
   ```python
   # src/data/market_data.py
   def get_custom_data_source(self, symbol):
       # Implement API integration
       return custom_data
   ```

2. **Integrate with data fetcher**:
   ```python
   # src/data/data_fetcher.py
   def fetch_custom_data(self, symbol):
       return self.market_data.get_custom_data_source(symbol)
   ```

### Portfolio Optimization

1. **Custom optimization**:
   ```python
   # src/trading/portfolio_manager.py
   def custom_optimization(self, returns, covariance):
       # Implement custom portfolio optimization
       return optimal_weights
   ```

### Risk Management

1. **Add custom risk measure**:
   ```python
   # src/trading/risk_manager.py
   def custom_risk_measure(self, portfolio):
       # Implement custom risk calculation
       return risk_value
   ```

### Automated Reporting

1. **Custom reports**:
   ```python
   # src/utils/formatters.py
   def generate_custom_report(self, data):
       # Implement custom report generation
       return formatted_report
   ```

### Real-time Alerts

1. **Setup alerts**:
   ```python
   # Add to agent loop
   if signal.confidence > 0.8:
       self.send_alert(f"High confidence signal for {symbol}")
   ```

---

## Best Practices

### Trading Practices

1. **Start Small**: Begin with paper trading
2. **Risk Management**: Never risk more than 1-2% per trade
3. **Diversification**: Spread risk across multiple assets
4. **Regular Monitoring**: Check system performance daily
5. **Continuous Learning**: Update strategies based on market conditions

### System Maintenance

1. **Regular Backups**: Backup database and configuration weekly
2. **Update Dependencies**: Keep Python packages updated
3. **Monitor Logs**: Review logs for errors and warnings
4. **Performance Tuning**: Optimize based on system metrics
5. **Security Updates**: Apply security patches promptly

### Development Practices

1. **Version Control**: Use Git for all code changes
2. **Testing**: Write tests for new features
3. **Documentation**: Document all customizations
4. **Code Reviews**: Review code changes before deployment
5. **Incremental Changes**: Make small, testable changes

---

## Performance Metrics

### Key Performance Indicators

- **Total Return**: Overall portfolio performance
- **Sharpe Ratio**: Risk-adjusted returns (>1.0 is good)
- **Max Drawdown**: Largest loss from peak (<10% preferred)
- **Win Rate**: Percentage of profitable trades (>50% good)
- **Profit Factor**: Gross profit / Gross loss (>1.5 good)

### Benchmarking

Compare against:
- S&P 500 index
- Buy-and-hold strategy
- Other automated systems
- Manual trading performance

### Risk Metrics

Monitor:
- Value at Risk (VaR)
- Expected Shortfall
- Beta to market
- Correlation with benchmarks
- Stress test results

---

## Regulatory Compliance

### Important Considerations

1. **Paper Trading First**: Always test strategies in paper trading
2. **Risk Disclosure**: Understand that trading involves substantial risk
3. **Tax Implications**: Track trades for tax reporting
4. **Regulatory Requirements**: Comply with local trading regulations
5. **Record Keeping**: Maintain detailed trading records

### Legal Disclaimers

- This system is for educational and research purposes
- Past performance does not guarantee future results
- Trading cryptocurrencies and securities involves risk
- Consult financial advisors before using real money
- The authors are not responsible for financial losses

---

## Support and Resources

### Getting Help

1. **Documentation**: Check this user guide first
2. **Logs**: Review system logs for error details
3. **Community**: Join trading and Python communities
4. **Professional Help**: Consult financial advisors for trading advice

### Additional Resources

- **Alpaca Documentation**: alpaca.markets/docs
- **Pandas Documentation**: pandas.pydata.org
- **Scikit-learn Documentation**: scikit-learn.org
- **QuantConnect**: quantconnect.com (alternative platform)

### Contributing

1. **Bug Reports**: Report issues with detailed steps to reproduce
2. **Feature Requests**: Suggest improvements with use cases
3. **Code Contributions**: Follow coding standards and include tests
4. **Documentation**: Help improve documentation and guides

---

Remember: Automated trading can be profitable, but it requires careful testing, monitoring, and risk management. Always start with paper trading and never risk money you cannot afford to lose.
