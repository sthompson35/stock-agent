from datetime import datetime, timedelta
from typing import Any, Dict, List, Optional

import pandas as pd
from sqlalchemy.orm import Session

from config.logging_config import get_logger

from .models import (
    BacktestResult,
    Base,
    FundamentalData,
    MLModel,
    NewsArticle,
    Portfolio,
    Stock,
    StockPrice,
    Trade,
    engine,
)

logger = get_logger(__name__)


class DatabaseManager:
    """Database operations manager"""

    def __init__(self):
        self.engine = engine
        self._create_tables()

    def initialize_database(self) -> None:
        """Initialize database and create tables"""
        self._create_tables()
        logger.info("Database initialized successfully")

    def _create_tables(self):
        """Create all database tables"""
        Base.metadata.create_all(bind=self.engine)

    def get_session(self) -> Session:
        """Get a database session"""
        return Session(self.engine)

    # Stock operations
    def add_stock(
        self,
        symbol: str,
        name: str = None,
        sector: str = None,
        industry: str = None,
        exchange: str = None,
    ) -> Stock:
        """Add a new stock to the database"""
        with self.get_session() as session:
            stock = Stock(
                symbol=symbol.upper(),
                name=name,
                sector=sector,
                industry=industry,
                exchange=exchange,
            )
            session.add(stock)
            session.commit()
            session.refresh(stock)
            logger.info(f"Added stock: {symbol}")
            return stock

    def get_stock(self, symbol: str) -> Optional[Stock]:
        """Get stock by symbol"""
        with self.get_session() as session:
            return session.query(Stock).filter(Stock.symbol == symbol.upper()).first()

    def get_all_stocks(self) -> List[Stock]:
        """Get all stocks"""
        with self.get_session() as session:
            return session.query(Stock).all()

    # Price operations
    def add_stock_prices(self, stock_id: int, prices_df: pd.DataFrame):
        """Add stock prices to database"""
        with self.get_session() as session:
            for _, row in prices_df.iterrows():
                price = StockPrice(
                    stock_id=stock_id,
                    date=(
                        row["date"]
                        if isinstance(row["date"], datetime)
                        else pd.to_datetime(row["date"])
                    ),
                    open_price=row.get("open"),
                    high_price=row.get("high"),
                    low_price=row.get("low"),
                    close_price=row.get("close"),
                    volume=row.get("volume"),
                    adjusted_close=row.get("adj_close"),
                )
                session.add(price)
            session.commit()
            logger.info(
                f"Added {len(prices_df)} price records for stock_id: {stock_id}"
            )

    def get_stock_prices(
        self, stock_id: int, start_date: datetime = None, end_date: datetime = None
    ) -> pd.DataFrame:
        """Get stock prices as DataFrame"""
        with self.get_session() as session:
            query = session.query(StockPrice).filter(StockPrice.stock_id == stock_id)

            if start_date:
                query = query.filter(StockPrice.date >= start_date)
            if end_date:
                query = query.filter(StockPrice.date <= end_date)

            prices = query.order_by(StockPrice.date).all()

            if not prices:
                return pd.DataFrame()

            data = [
                {
                    "date": p.date,
                    "open": p.open_price,
                    "high": p.high_price,
                    "low": p.low_price,
                    "close": p.close_price,
                    "volume": p.volume,
                    "adj_close": p.adjusted_close,
                }
                for p in prices
            ]

            return pd.DataFrame(data)

    # Fundamental data operations
    def add_fundamental_data(self, stock_id: int, fundamentals: Dict[str, Any]):
        """Add fundamental data"""
        with self.get_session() as session:
            fundamental = FundamentalData(
                stock_id=stock_id,
                date=fundamentals.get("date", datetime.utcnow()),
                market_cap=fundamentals.get("market_cap"),
                pe_ratio=fundamentals.get("pe_ratio"),
                pb_ratio=fundamentals.get("pb_ratio"),
                debt_to_equity=fundamentals.get("debt_to_equity"),
                roe=fundamentals.get("roe"),
                roa=fundamentals.get("roa"),
                revenue=fundamentals.get("revenue"),
                net_income=fundamentals.get("net_income"),
                eps=fundamentals.get("eps"),
                dividend_yield=fundamentals.get("dividend_yield"),
                beta=fundamentals.get("beta"),
            )
            session.add(fundamental)
            session.commit()
            logger.info(f"Added fundamental data for stock_id: {stock_id}")

    # News operations
    def add_news_article(
        self,
        stock_id: int = None,
        title: str = None,
        content: str = None,
        url: str = None,
        source: str = None,
        published_at: datetime = None,
        sentiment_score: float = None,
        relevance_score: float = None,
    ):
        """Add news article"""
        with self.get_session() as session:
            article = NewsArticle(
                stock_id=stock_id,
                title=title,
                content=content,
                url=url,
                source=source,
                published_at=published_at,
                sentiment_score=sentiment_score,
                relevance_score=relevance_score,
            )
            session.add(article)
            session.commit()
            logger.info(f"Added news article: {title[:50]}...")

    def get_recent_news(self, stock_id: int, days: int = 7) -> List[NewsArticle]:
        """Get recent news for a stock"""
        with self.get_session() as session:
            cutoff_date = datetime.utcnow() - timedelta(days=days)
            return (
                session.query(NewsArticle)
                .filter(
                    NewsArticle.stock_id == stock_id,
                    NewsArticle.published_at >= cutoff_date,
                )
                .order_by(NewsArticle.published_at.desc())
                .all()
            )

    # Trading operations
    def add_trade(
        self,
        stock_id: int,
        order_type: str,
        quantity: int,
        price: float,
        strategy: str = None,
        confidence_score: float = None,
        commission: float = 0.0,
    ) -> Trade:
        """Add a trade record"""
        with self.get_session() as session:
            trade = Trade(
                stock_id=stock_id,
                order_type=order_type.upper(),
                quantity=quantity,
                price=price,
                total_value=quantity * price,
                commission=commission,
                strategy=strategy,
                confidence_score=confidence_score,
            )
            session.add(trade)
            session.commit()
            session.refresh(trade)
            logger.info(f"Added trade: {order_type} {quantity} shares at ${price}")
            return trade

    def get_trades(
        self,
        stock_id: int = None,
        start_date: datetime = None,
        end_date: datetime = None,
    ) -> List[Trade]:
        """Get trades with optional filtering"""
        with self.get_session() as session:
            query = session.query(Trade)

            if stock_id:
                query = query.filter(Trade.stock_id == stock_id)
            if start_date:
                query = query.filter(Trade.executed_at >= start_date)
            if end_date:
                query = query.filter(Trade.executed_at <= end_date)

            return query.order_by(Trade.executed_at.desc()).all()

    # Portfolio operations
    def update_portfolio(
        self,
        stock_id: int,
        quantity: int,
        average_cost: float,
        current_price: float = None,
    ):
        """Update portfolio holdings"""
        with self.get_session() as session:
            portfolio = (
                session.query(Portfolio).filter(Portfolio.stock_id == stock_id).first()
            )

            if portfolio:
                portfolio.quantity = quantity
                portfolio.average_cost = average_cost
                portfolio.current_price = current_price
                portfolio.market_value = quantity * (current_price or average_cost)
                portfolio.unrealized_pnl = portfolio.market_value - (
                    quantity * average_cost
                )
            else:
                portfolio = Portfolio(
                    stock_id=stock_id,
                    quantity=quantity,
                    average_cost=average_cost,
                    current_price=current_price,
                    market_value=quantity * (current_price or average_cost),
                    unrealized_pnl=0.0,
                )
                session.add(portfolio)

            session.commit()
            logger.info(f"Updated portfolio for stock_id: {stock_id}")

    def get_portfolio(self) -> List[Portfolio]:
        """Get current portfolio"""
        with self.get_session() as session:
            return session.query(Portfolio).all()

    # ML Model operations
    def save_ml_model(
        self,
        name: str,
        model_type: str,
        target_variable: str,
        features: List[str],
        parameters: Dict[str, Any],
        performance_metrics: Dict[str, Any],
        model_path: str,
    ) -> MLModel:
        """Save ML model metadata"""
        with self.get_session() as session:
            model = MLModel(
                name=name,
                model_type=model_type,
                target_variable=target_variable,
                features=features,
                parameters=parameters,
                performance_metrics=performance_metrics,
                model_path=model_path,
            )
            session.add(model)
            session.commit()
            session.refresh(model)
            logger.info(f"Saved ML model: {name}")
            return model

    # Backtest operations
    def save_backtest_result(
        self,
        strategy_name: str,
        start_date: datetime,
        end_date: datetime,
        initial_capital: float,
        final_capital: float,
        total_return: float,
        annualized_return: float,
        max_drawdown: float,
        sharpe_ratio: float,
        win_rate: float,
        total_trades: int,
        parameters: Dict[str, Any],
    ) -> BacktestResult:
        """Save backtest result"""
        with self.get_session() as session:
            result = BacktestResult(
                strategy_name=strategy_name,
                start_date=start_date,
                end_date=end_date,
                initial_capital=initial_capital,
                final_capital=final_capital,
                total_return=total_return,
                annualized_return=annualized_return,
                max_drawdown=max_drawdown,
                sharpe_ratio=sharpe_ratio,
                win_rate=win_rate,
                total_trades=total_trades,
                parameters=parameters,
            )
            session.add(result)
            session.commit()
            session.refresh(result)
            logger.info(f"Saved backtest result for strategy: {strategy_name}")
            return result

    def get_backtest_results(self, strategy_name: str = None) -> List[BacktestResult]:
        """Get backtest results"""
        with self.get_session() as session:
            query = session.query(BacktestResult)
            if strategy_name:
                query = query.filter(BacktestResult.strategy_name == strategy_name)
            return query.order_by(BacktestResult.created_at.desc()).all()

    def get_watchlist(self) -> Optional[List[str]]:
        """Get the current watchlist"""
        try:
            # For now, return None - watchlist management can be implemented later
            return None
        except Exception as e:
            logger.error(f"Error getting watchlist: {str(e)}")
            return None

    def save_watchlist(self, symbols: List[str]) -> None:
        """Save the watchlist"""
        try:
            # For now, just log - watchlist persistence can be implemented later
            logger.info(f"Saving watchlist with {len(symbols)} symbols")
        except Exception as e:
            logger.error(f"Error saving watchlist: {str(e)}")
