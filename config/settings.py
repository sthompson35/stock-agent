import os
from typing import Dict, List, Optional

from dotenv import load_dotenv
from pydantic import Field
from pydantic_settings import BaseSettings

# Load environment variables
load_dotenv()


class TradingSettings(BaseSettings):
    """Trading configuration settings"""

    # API Keys
    alpaca_api_key: Optional[str] = Field(default=None, env="ALPACA_API_KEY")
    alpaca_secret_key: Optional[str] = Field(default=None, env="ALPACA_SECRET_KEY")
    alpaca_base_url: str = Field(default="https://paper-api.alpaca.markets", env="ALPACA_BASE_URL")
    alpaca_paper_api_key: Optional[str] = Field(default=None, env="ALPACA_PAPER_API_KEY")
    alpaca_paper_secret_key: Optional[str] = Field(default=None, env="ALPACA_PAPER_API_SECRET")
    alpaca_paper_base_url: str = Field(default="https://paper-api.alpaca.markets", env="ALPACA_PAPER_BASE_URL")

    alpha_vantage_api_key: Optional[str] = Field(default=None, env="ALPHA_VANTAGE_API_KEY")
    news_api_key: Optional[str] = Field(default=None, env="NEWS_API_KEY")

    # Database
    database_url: str = Field(default="sqlite:///stock_agent.db", env="DATABASE_URL")

    # Trading Parameters
    default_timeframe: str = "1D"
    default_period: str = "2y"
    risk_per_trade: float = 0.02  # 2% risk per trade
    max_position_size: float = 0.1  # 10% max position size
    stop_loss_percentage: float = 0.05  # 5% stop loss
    commission_per_trade: float = 0.001  # 0.1% commission per trade
    slippage: float = 0.0005  # 0.05% slippage

    # Agent Settings
    agent_update_interval: int = 60  # seconds
    max_concurrent_trades: int = 5
    min_confidence_threshold: float = 0.7
    decision_weights: Dict[str, float] = Field(default_factory=lambda: {
        'technical': 0.4,
        'fundamental': 0.3,
        'sentiment': 0.2,
        'ml': 0.1
    })
    max_positions: int = 10
    rebalance_threshold: float = 0.05  # 5% threshold for rebalancing

    # Trading Hours
    default_timezone: str = Field(default="America/New_York", env="DEFAULT_TIMEZONE")
    trading_start_time: str = Field(default="09:30:00", env="TRADING_START_TIME")
    trading_end_time: str = Field(default="16:00:00", env="TRADING_END_TIME")
    pre_market_start: str = '04:00'      # 4:00 AM ET
    after_hours_end: str = '20:00'       # 8:00 PM ET

    # Crypto Trading (24/7/365)
    crypto_trading_enabled: bool = True
    crypto_24_7: bool = True  # Crypto trades every day, all hours

    # Bot Configuration
    symbols: List[str] = Field(default_factory=lambda: ["AAPL", "MSFT", "GOOGL", "NVDA", "TSLA"])
    lookback_period: int = 20
    roc_threshold: float = 2.0
    ma_period: int = 50
    max_position_size_dollars: float = 1000.0
    update_interval: int = 300  # 5 minutes

    # Performance Settings
    cache_ttl: int = 60  # seconds
    max_api_calls_per_minute: int = 200
    enable_caching: bool = True
    cache_ttl_minutes: int = 15

    # Scalability Settings
    max_concurrent_requests: int = 10
    request_timeout: int = 30  # seconds
    retry_attempts: int = 3
    retry_backoff: float = 1.0  # seconds

    # Database Settings
    db_connection_pool_size: int = 5
    db_connection_timeout: int = 30

    # Logging Settings
    log_level: str = Field(default="INFO", env="LOG_LEVEL")
    log_file: str = Field(default="logs/stock_agent.log", env="LOG_FILE")
    log_max_size: int = 10485760  # 10MB
    log_backup_count: int = 5

    class Config:
        env_file = ".env"
        case_sensitive = False
        extra = "ignore"  # Allow extra environment variables


# Create global settings instance
settings = TradingSettings()

# Backward compatibility
ALPACA_API_KEY = settings.alpaca_paper_api_key or settings.alpaca_api_key
ALPACA_SECRET_KEY = settings.alpaca_paper_secret_key or settings.alpaca_secret_key
ALPACA_BASE_URL = settings.alpaca_paper_base_url or settings.alpaca_base_url

ALPHA_VANTAGE_API_KEY = settings.alpha_vantage_api_key
NEWS_API_KEY = settings.news_api_key

DATABASE_URL = settings.database_url

DEFAULT_TIMEFRAME = settings.default_timeframe
DEFAULT_PERIOD = settings.default_period
RISK_PER_TRADE = settings.risk_per_trade
MAX_POSITION_SIZE = settings.max_position_size
STOP_LOSS_PERCENTAGE = settings.stop_loss_percentage
COMMISSION_PER_TRADE = settings.commission_per_trade
SLIPPAGE = settings.slippage

AGENT_UPDATE_INTERVAL = settings.agent_update_interval
UPDATE_INTERVAL = settings.agent_update_interval
MAX_CONCURRENT_TRADES = settings.max_concurrent_trades
MIN_CONFIDENCE_THRESHOLD = settings.min_confidence_threshold
DECISION_WEIGHTS = settings.decision_weights
MAX_POSITIONS = settings.max_positions
REBALANCE_THRESHOLD = settings.rebalance_threshold

TRADING_HOURS_START = settings.trading_start_time
TRADING_HOURS_END = settings.trading_end_time
PRE_MARKET_START = settings.pre_market_start
AFTER_HOURS_END = settings.after_hours_end

CRYPTO_TRADING_ENABLED = settings.crypto_trading_enabled
CRYPTO_24_7 = settings.crypto_24_7

RISK_CHECK_INTERVAL = 300  # 5 minutes

# ML Model Settings
MODEL_UPDATE_FREQUENCY = 'daily'
PREDICTION_HORIZON = 5  # days
TRAINING_WINDOW = 252  # trading days (1 year)

# Logging
LOG_LEVEL = os.getenv('LOG_LEVEL', 'INFO')
LOG_FILE = 'logs/stock_agent.log'

# Data Sources
DATA_SOURCES = {
    'yahoo': True,
    'alpha_vantage': bool(ALPHA_VANTAGE_API_KEY),
    'news_api': bool(NEWS_API_KEY)
}

# Supported Exchanges
SUPPORTED_EXCHANGES = ['NASDAQ', 'NYSE', 'AMEX']

# Watchlist
DEFAULT_WATCHLIST = [
    'AAPL', 'MSFT', 'GOOGL', 'AMZN', 'TSLA',
    'NVDA', 'META', 'NFLX', 'BABA', 'ORCL'
]
