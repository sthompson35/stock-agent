from datetime import datetime

from sqlalchemy import (
    JSON,
    Boolean,
    Column,
    DateTime,
    Float,
    ForeignKey,
    Integer,
    String,
    Text,
    create_engine,
)
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import relationship, sessionmaker

from config.settings import DATABASE_URL

Base = declarative_base()


class Stock(Base):
    """Stock information table"""

    __tablename__ = "stocks"

    id = Column(Integer, primary_key=True)
    symbol = Column(String(10), unique=True, nullable=False)
    name = Column(String(100))
    sector = Column(String(50))
    industry = Column(String(100))
    exchange = Column(String(20))
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    # Relationships
    prices = relationship("StockPrice", back_populates="stock")
    fundamentals = relationship("FundamentalData", back_populates="stock")
    news = relationship("NewsArticle", back_populates="stock")
    trades = relationship("Trade", back_populates="stock")


class StockPrice(Base):
    """Historical stock prices"""

    __tablename__ = "stock_prices"

    id = Column(Integer, primary_key=True)
    stock_id = Column(Integer, ForeignKey("stocks.id"), nullable=False)
    date = Column(DateTime, nullable=False)
    open_price = Column(Float)
    high_price = Column(Float)
    low_price = Column(Float)
    close_price = Column(Float)
    volume = Column(Integer)
    adjusted_close = Column(Float)
    created_at = Column(DateTime, default=datetime.utcnow)

    # Relationships
    stock = relationship("Stock", back_populates="prices")


class FundamentalData(Base):
    """Fundamental analysis data"""

    __tablename__ = "fundamental_data"

    id = Column(Integer, primary_key=True)
    stock_id = Column(Integer, ForeignKey("stocks.id"), nullable=False)
    date = Column(DateTime, nullable=False)
    market_cap = Column(Float)
    pe_ratio = Column(Float)
    pb_ratio = Column(Float)
    debt_to_equity = Column(Float)
    roe = Column(Float)
    roa = Column(Float)
    revenue = Column(Float)
    net_income = Column(Float)
    eps = Column(Float)
    dividend_yield = Column(Float)
    beta = Column(Float)
    created_at = Column(DateTime, default=datetime.utcnow)

    # Relationships
    stock = relationship("Stock", back_populates="fundamentals")


class NewsArticle(Base):
    """News articles for sentiment analysis"""

    __tablename__ = "news_articles"

    id = Column(Integer, primary_key=True)
    stock_id = Column(Integer, ForeignKey("stocks.id"))
    title = Column(String(500), nullable=False)
    content = Column(Text)
    url = Column(String(1000))
    source = Column(String(100))
    published_at = Column(DateTime)
    sentiment_score = Column(Float)
    relevance_score = Column(Float)
    created_at = Column(DateTime, default=datetime.utcnow)

    # Relationships
    stock = relationship("Stock", back_populates="news")


class Trade(Base):
    """Trading records"""

    __tablename__ = "trades"

    id = Column(Integer, primary_key=True)
    stock_id = Column(Integer, ForeignKey("stocks.id"), nullable=False)
    order_type = Column(String(10), nullable=False)  # BUY, SELL
    quantity = Column(Integer, nullable=False)
    price = Column(Float, nullable=False)
    total_value = Column(Float, nullable=False)
    commission = Column(Float, default=0.0)
    strategy = Column(String(100))
    confidence_score = Column(Float)
    executed_at = Column(DateTime, default=datetime.utcnow)
    status = Column(String(20), default="EXECUTED")  # EXECUTED, PENDING, CANCELLED

    # Relationships
    stock = relationship("Stock", back_populates="trades")


class Portfolio(Base):
    """Portfolio holdings"""

    __tablename__ = "portfolio"

    id = Column(Integer, primary_key=True)
    stock_id = Column(Integer, ForeignKey("stocks.id"), nullable=False)
    quantity = Column(Integer, nullable=False)
    average_cost = Column(Float, nullable=False)
    current_price = Column(Float)
    market_value = Column(Float)
    unrealized_pnl = Column(Float)
    last_updated = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    # Relationships
    stock = relationship("Stock")


class MLModel(Base):
    """Machine learning model metadata"""

    __tablename__ = "ml_models"

    id = Column(Integer, primary_key=True)
    name = Column(String(100), nullable=False)
    model_type = Column(String(50), nullable=False)  # regression, classification, etc.
    target_variable = Column(String(50))
    features = Column(JSON)  # List of features used
    parameters = Column(JSON)  # Model parameters
    performance_metrics = Column(JSON)  # Accuracy, MSE, etc.
    training_date = Column(DateTime, default=datetime.utcnow)
    is_active = Column(Boolean, default=True)
    model_path = Column(String(500))  # Path to saved model file


class BacktestResult(Base):
    """Backtesting results"""

    __tablename__ = "backtest_results"

    id = Column(Integer, primary_key=True)
    strategy_name = Column(String(100), nullable=False)
    start_date = Column(DateTime, nullable=False)
    end_date = Column(DateTime, nullable=False)
    initial_capital = Column(Float, nullable=False)
    final_capital = Column(Float)
    total_return = Column(Float)
    annualized_return = Column(Float)
    max_drawdown = Column(Float)
    sharpe_ratio = Column(Float)
    win_rate = Column(Float)
    total_trades = Column(Integer)
    parameters = Column(JSON)
    created_at = Column(DateTime, default=datetime.utcnow)


# Create engine and session
engine = create_engine(DATABASE_URL, echo=False)
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)


def get_db():
    """Get database session"""
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()
