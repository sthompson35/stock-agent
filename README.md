# Stock Agent

[![Python Version](https://img.shields.io/badge/python-3.8+-blue.svg)](https://www.python.org/downloads/)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](https://opensource.org/licenses/MIT)
[![Code Style: Black](https://img.shields.io/badge/code%20style-black-000000.svg)](https://github.com/psf/black)
[![Type Checking: MyPy](https://img.shields.io/badge/type%20check-mypy-blue.svg)](https://mypy-lang.org/)
[![Testing: pytest](https://img.shields.io/badge/testing-pytest-green.svg)](https://pytest.org/)

An intelligent, automated stock trading agent that combines technical analysis, fundamental analysis, sentiment analysis, and machine learning to make informed trading decisions.

## ✨ Features

- **🤖 5 Production-Ready Trading Bots**: Momentum, Mean Reversion, RSI, MACD, and Multi-Strategy bots
- **📊 Real-time Data Collection**: Fetches market data from multiple sources including Yahoo Finance, Alpha Vantage, and news APIs
- **🔍 Multi-modal Analysis**: Technical indicators, fundamental analysis, and sentiment analysis from news and social media
- **🤖 Machine Learning Models**: Predictive models for price forecasting and risk assessment
- **💰 Automated Trading**: Integration with Alpaca trading API for automated order execution
- **🛡️ Risk Management**: Advanced portfolio and risk management with position sizing and stop-loss mechanisms
- **📈 Backtesting Framework**: Comprehensive backtesting with performance metrics and visualization
- **💾 Database Storage**: Persistent storage of historical data and trading records
- **🌐 REST API**: FastAPI-based REST API for monitoring and control
- **📓 Jupyter Notebooks**: Research and analysis notebooks for strategy development

## 🏗️ Architecture

```
stock-agent/
├── src/stock_agent/          # Main package
│   ├── agent/               # Main agent logic and decision making
│   ├── data/                # Data collection and processing
│   ├── analysis/            # Technical and fundamental analysis
│   ├── trading/             # Broker integration and order management
│   ├── models/              # ML models and backtesting
│   ├── database/            # Data persistence
│   └── utils/               # Helper functions and utilities
├── config/                  # Configuration files
├── tests/                   # Unit and integration tests
├── scripts/                 # Executable scripts
├── notebooks/               # Jupyter notebooks for analysis
├── docs/                    # Documentation
├── pyproject.toml           # Modern Python project configuration
├── requirements.txt         # Legacy dependency specification
├── Makefile                 # Development tasks
└── .pre-commit-config.yaml  # Pre-commit hooks configuration
```

## 🚀 Quick Start

### 🎯 Launch a Trading Bot (Fastest Way)

```bash
# Interactive launcher - select your bot
python scripts/bots/quick_start.py

# Or run a specific bot directly
python scripts/bots/run_multi_strategy_bot.py
```

**See [Trading Bots Documentation](docs/TRADING_BOTS.md) for complete guide.**

### Prerequisites

- Python 3.8 or higher
- pip (Python package installer)
- Git
- Alpaca paper trading account (free)

### Installation

1. **Clone the repository:**
   ```bash
   git clone https://github.com/yourusername/stock-agent.git
   cd stock-agent
   ```

2. **Install with pip (recommended):**
   ```bash
   pip install -e .
   ```

   Or install with development dependencies:
   ```bash
   pip install -e ".[dev,test]"
   ```

3. **Quick API Setup (Interactive):**
   ```bash
   python scripts/setup_api.py
   ```

   Or manually set up environment variables:
   ```bash
   cp .env.example .env
   # Edit .env with your API keys
   ```

4. **Initialize the database:**
   ```bash
   python -c "from stock_agent.database.db_manager import DatabaseManager; db = DatabaseManager(); db.init_db()"
   ```

### Alternative Installation (Legacy)

If you prefer using requirements.txt:
```bash
pip install -r requirements.txt
```

## ⚙️ Configuration

### Quick Setup

Run the interactive setup script:
```bash
python scripts/setup_api.py
```

This will guide you through:
- ✅ Alpaca API key configuration
- ✅ Connection testing
- ✅ Optional API setup (Alpha Vantage, News API)
- ✅ Automatic .env file creation

### Manual Configuration

The application uses environment variables for configuration. Copy `.env.example` to `.env` and fill in your values:

### Required API Keys

**Alpaca Trading API** (Paper Trading - Free):
- Sign up: https://app.alpaca.markets/signup
- Get API keys: https://app.alpaca.markets/paper/dashboard/overview

```bash
# Alpaca Trading API
ALPACA_PAPER_API_KEY=PKxxxxxxxxxxxxxxxxxx
ALPACA_PAPER_API_SECRET=xxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxx
ALPACA_PAPER_BASE_URL=https://paper-api.alpaca.markets
```

**Testing Your Alpaca Connection:**
```bash
curl -v https://paper-api.alpaca.markets/v2/account \
  -H "APCA-API-KEY-ID: YOUR_API_KEY" \
  -H "APCA-API-SECRET-KEY: YOUR_SECRET_KEY"
```

Expected: `200 OK` with account details
If you get `403 Forbidden`: Check your API keys

# Alpha Vantage API (get from https://www.alphavantage.co/)
ALPHA_VANTAGE_API_KEY=your_alpha_vantage_api_key_here

# News API (get from https://newsapi.org/)
NEWS_API_KEY=your_news_api_key_here
```

### Trading Configuration

```bash
# Trading mode: 'live', 'paper', or 'backtest'
AGENT_MODE=paper

# Risk management settings
MAX_POSITION_SIZE_PCT=0.1
MAX_PORTFOLIO_RISK_PCT=0.05
DEFAULT_STOP_LOSS_PCT=0.02
```

## 🎯 Usage

### Command Line Interface

The package provides a command-line interface:

```bash
# Run the trading agent
stock-agent

# Or run directly with Python
python -m stock_agent.agent.stock_agent
```

### Python API

```python
from stock_agent.agent.stock_agent import StockAgent
from stock_agent.config.settings import Settings

# Initialize with settings
settings = Settings()
agent = StockAgent(settings)

# Run the agent
agent.run()
```

### REST API

Start the FastAPI server:

```bash
# Using the CLI
stock-agent --api

# Or directly
uvicorn stock_agent.api:app --reload
```

The API will be available at `http://localhost:8000` with interactive documentation at `http://localhost:8000/docs`.

### Jupyter Notebooks

Explore and analyze data using the provided notebooks:

```bash
jupyter notebook notebooks/
```

## 🧪 Development

### Setting up Development Environment

1. **Install development dependencies:**
   ```bash
   make dev-install
   ```

2. **Install pre-commit hooks:**
   ```bash
   make install-pre-commit
   ```

3. **Run pre-commit on all files:**
   ```bash
   make pre-commit
   ```

### Code Quality Tools

This project uses several tools to maintain code quality:

- **Black**: Code formatting
- **isort**: Import sorting
- **Ruff**: Fast Python linter
- **MyPy**: Static type checking
- **pre-commit**: Git hooks for quality checks

### Running Tests

```bash
# Run all tests
make test

# Run with coverage
make test-cov

# Run unit tests only
make test-unit

# Run integration tests
make test-integration
```

### Code Formatting

```bash
# Format code
make format

# Run linting
make lint

# Type checking
make type-check
```

## 📚 Documentation

- [📖 API Reference](docs/api_reference.md)
- [🏗️ Architecture Guide](docs/architecture.md)
- [👥 User Guide](docs/user_guide.md)
- [🛠️ Development Notes](docs/development.md)
- [🤝 Contributing Guide](CONTRIBUTING.md)

Build documentation locally:

```bash
make docs
make serve-docs  # Serve with auto-reload
```

## 🔧 Core Modules

### 🤖 Agent Module (`src/stock_agent/agent/`)

- `stock_agent.py`: Main agent class with decision-making logic
- `decision_engine.py`: Decision-making algorithms and strategy execution
- `strategy_manager.py`: Strategy selection and management

### 📊 Data Module (`src/stock_agent/data/`)

- `data_fetcher.py`: Unified interface for data collection
- `market_data.py`: Stock price and market data handling
- `news_scraper.py`: News and social media data collection
- `sentiment_analyzer.py`: Natural language processing for sentiment analysis

### 🔍 Analysis Module (`src/stock_agent/analysis/`)

- `technical_analysis.py`: Technical indicators and chart patterns
- `fundamental_analysis.py`: Financial statement analysis and valuation metrics
- `indicators.py`: Custom technical indicators
- `pattern_recognition.py`: Chart pattern recognition

### 💰 Trading Module (`src/stock_agent/trading/`)

- `broker_interface.py`: Alpaca API integration
- `order_manager.py`: Order placement and management
- `portfolio_manager.py`: Portfolio tracking and rebalancing
- `risk_manager.py`: Risk assessment and position sizing

### 🧠 Models Module (`src/stock_agent/models/`)

- `ml_models.py`: Machine learning models for prediction
- `prediction_engine.py`: Prediction pipeline and model serving
- `backtesting.py`: Backtesting framework and performance metrics

### 💾 Database Module (`src/stock_agent/database/`)

- `db_manager.py`: Database connection and query management
- `models.py`: SQLAlchemy models for data persistence

## 🤝 Contributing

We welcome contributions! Please see our [Contributing Guide](CONTRIBUTING.md) for details on:

- Setting up your development environment
- Code style guidelines
- Testing requirements
- Submitting pull requests

## 📄 License

This project is licensed under the MIT License - see the [LICENSE](LICENSE) file for details.

## ⚠️ Disclaimer

**This software is for educational and research purposes only.**

Trading stocks and cryptocurrencies involves significant risk of loss. This software is provided "as is" without warranty of any kind. Past performance does not guarantee future results. Always do your own research and consider consulting with a financial advisor before making investment decisions.

**Use at your own risk.**
