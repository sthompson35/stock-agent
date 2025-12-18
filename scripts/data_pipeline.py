#!/usr/bin/env python3
"""
Data Pipeline Script for Stock Agent

This script manages data collection, processing, and storage operations.
"""

import argparse
import sys
import time
from datetime import datetime, timedelta
from pathlib import Path

import schedule

# Add src to path
sys.path.insert(0, str(Path(__file__).parent / 'src'))

from database import DatabaseManager
from utils import DataQualityChecker, DataValidator

from config.logging_config import get_logger, setup_logging
from data import DataFetcher

logger = get_logger(__name__)

class DataPipeline:
    """Data pipeline for stock agent"""

    def __init__(self):
        self.data_fetcher = DataFetcher()
        self.db_manager = DatabaseManager()
        self.validator = DataValidator()
        self.quality_checker = DataQualityChecker()

    def run_full_update(self, symbols=None):
        """Run full data update pipeline"""
        logger.info("Starting full data update pipeline")

        try:
            # Get symbols to update
            if symbols is None:
                symbols = self._get_watchlist_symbols()

            logger.info(f"Updating data for {len(symbols)} symbols")

            # Update market data
            self._update_market_data(symbols)

            # Update fundamental data
            self._update_fundamental_data(symbols)

            # Update news and sentiment
            self._update_news_sentiment(symbols)

            # Validate data quality
            self._validate_data_quality(symbols)

            # Clean up old data
            self._cleanup_old_data()

            logger.info("Full data update pipeline completed")

        except Exception as e:
            logger.error(f"Error in full data update: {str(e)}")
            raise

    def _get_watchlist_symbols(self):
        """Get symbols from watchlist"""
        try:
            symbols = self.db_manager.get_watchlist()
            if not symbols:
                # Default symbols
                symbols = ['AAPL', 'MSFT', 'GOOGL', 'AMZN', 'TSLA', 'NVDA']
            return symbols
        except Exception as e:
            logger.error(f"Error getting watchlist: {str(e)}")
            return ['AAPL', 'MSFT', 'GOOGL']  # Fallback

    def _update_market_data(self, symbols):
        """Update market data for symbols"""
        logger.info("Updating market data")

        for symbol in symbols:
            try:
                # Get recent data (last 30 days)
                end_date = datetime.now()
                start_date = end_date - timedelta(days=30)

                success = self.data_fetcher.update_market_data(symbol, start_date, end_date)
                if success:
                    logger.debug(f"Updated market data for {symbol}")
                else:
                    logger.warning(f"Failed to update market data for {symbol}")

            except Exception as e:
                logger.error(f"Error updating market data for {symbol}: {str(e)}")

    def _update_fundamental_data(self, symbols):
        """Update fundamental data for symbols"""
        logger.info("Updating fundamental data")

        for symbol in symbols:
            try:
                success = self.data_fetcher.update_fundamental_data(symbol)
                if success:
                    logger.debug(f"Updated fundamental data for {symbol}")
                else:
                    logger.warning(f"Failed to update fundamental data for {symbol}")

            except Exception as e:
                logger.error(f"Error updating fundamental data for {symbol}: {str(e)}")

    def _update_news_sentiment(self, symbols):
        """Update news and sentiment data"""
        logger.info("Updating news and sentiment data")

        for symbol in symbols:
            try:
                # Update news
                news_success = self.data_fetcher.update_news_data(symbol)

                # Update sentiment
                sentiment_success = self.data_fetcher.update_sentiment_data(symbol)

                if news_success and sentiment_success:
                    logger.debug(f"Updated news and sentiment for {symbol}")
                else:
                    logger.warning(f"Partial update for news/sentiment data for {symbol}")

            except Exception as e:
                logger.error(f"Error updating news/sentiment for {symbol}: {str(e)}")

    def _validate_data_quality(self, symbols):
        """Validate data quality for symbols"""
        logger.info("Validating data quality")

        for symbol in symbols:
            try:
                # Get recent data
                data = self.data_fetcher.get_historical_data(symbol)
                if data.empty:
                    continue

                # Validate market data
                is_valid, errors = self.validator.validate_market_data(data)
                if not is_valid:
                    logger.warning(f"Data quality issues for {symbol}: {errors}")

                # Check completeness
                is_complete, completeness = self.quality_checker.check_data_completeness(data)
                if not is_complete:
                    logger.warning(f"Data completeness issues for {symbol}: {completeness}")

                # Check consistency
                is_consistent, issues = self.quality_checker.check_data_consistency(data)
                if not is_consistent:
                    logger.warning(f"Data consistency issues for {symbol}: {issues}")

            except Exception as e:
                logger.error(f"Error validating data for {symbol}: {str(e)}")

    def _cleanup_old_data(self, days_to_keep=365):
        """Clean up old data"""
        logger.info(f"Cleaning up data older than {days_to_keep} days")

        try:
            cutoff_date = datetime.now() - timedelta(days=days_to_keep)
            deleted_count = self.db_manager.cleanup_old_data(cutoff_date)
            logger.info(f"Cleaned up {deleted_count} old records")

        except Exception as e:
            logger.error(f"Error cleaning up old data: {str(e)}")

    def run_incremental_update(self):
        """Run incremental data update (lighter version)"""
        logger.info("Starting incremental data update")

        try:
            symbols = self._get_watchlist_symbols()

            # Update only recent market data (last 7 days)
            end_date = datetime.now()
            start_date = end_date - timedelta(days=7)

            for symbol in symbols:
                try:
                    self.data_fetcher.update_market_data(symbol, start_date, end_date)
                    logger.debug(f"Incremental update for {symbol}")
                except Exception as e:
                    logger.error(f"Error in incremental update for {symbol}: {str(e)}")

            logger.info("Incremental data update completed")

        except Exception as e:
            logger.error(f"Error in incremental update: {str(e)}")

    def backfill_historical_data(self, symbols, years=5):
        """Backfill historical data for symbols"""
        logger.info(f"Starting historical data backfill for {years} years")

        try:
            end_date = datetime.now()
            start_date = end_date - timedelta(days=365 * years)

            for symbol in symbols:
                try:
                    logger.info(f"Backfilling data for {symbol}")
                    success = self.data_fetcher.update_market_data(symbol, start_date, end_date)
                    if success:
                        logger.info(f"Successfully backfilled {symbol}")
                    else:
                        logger.warning(f"Failed to backfill {symbol}")

                    # Small delay to avoid rate limits
                    time.sleep(1)

                except Exception as e:
                    logger.error(f"Error backfilling {symbol}: {str(e)}")

            logger.info("Historical data backfill completed")

        except Exception as e:
            logger.error(f"Error in historical backfill: {str(e)}")

    def export_data(self, symbols, output_dir, formats=['csv']):
        """Export data for analysis"""
        logger.info(f"Exporting data for {len(symbols)} symbols")

        try:
            from utils import ExportFormatter
            Path(output_dir).mkdir(exist_ok=True)

            for symbol in symbols:
                try:
                    # Get all data for symbol
                    market_data = self.data_fetcher.get_historical_data(symbol)
                    fundamental_data = self.data_fetcher.get_fundamental_data(symbol)
                    sentiment_data = self.data_fetcher.get_sentiment_data(symbol)

                    data_to_export = {
                        'market_data': market_data,
                        'fundamental_data': fundamental_data,
                        'sentiment_data': sentiment_data
                    }

                    # Export in requested formats
                    for fmt in formats:
                        if fmt == 'csv':
                            for data_name, data in data_to_export.items():
                                if not data.empty if hasattr(data, 'empty') else data:
                                    filename = f"{output_dir}/{symbol}_{data_name}.csv"
                                    ExportFormatter.to_csv(data, filename)

                        elif fmt == 'json':
                            filename = f"{output_dir}/{symbol}_data.json"
                            ExportFormatter.to_json(data_to_export, filename)

                        elif fmt == 'excel':
                            filename = f"{output_dir}/{symbol}_data.xlsx"
                            ExportFormatter.to_excel(data_to_export, filename)

                    logger.info(f"Exported data for {symbol}")

                except Exception as e:
                    logger.error(f"Error exporting data for {symbol}: {str(e)}")

        except Exception as e:
            logger.error(f"Error in data export: {str(e)}")

def parse_arguments():
    """Parse command line arguments"""
    parser = argparse.ArgumentParser(description='Stock Agent Data Pipeline')

    parser.add_argument('--command', choices=['update', 'incremental', 'backfill', 'export', 'schedule'],
                       default='update', help='Pipeline command (default: update)')

    parser.add_argument('--symbols', nargs='+',
                       help='Symbols to process (default: watchlist)')

    parser.add_argument('--output-dir', type=str, default='data_exports',
                       help='Output directory for exports')

    parser.add_argument('--formats', nargs='+', choices=['csv', 'json', 'excel'],
                       default=['csv'], help='Export formats')

    parser.add_argument('--years', type=int, default=5,
                       help='Years of historical data for backfill')

    parser.add_argument('--schedule-interval', type=int, default=60,
                       help='Schedule interval in minutes for continuous updates')

    return parser.parse_args()

def run_scheduled_pipeline(interval_minutes):
    """Run pipeline on a schedule"""
    logger.info(f"Starting scheduled pipeline (every {interval_minutes} minutes)")

    pipeline = DataPipeline()

    # Schedule incremental updates
    schedule.every(interval_minutes).minutes.do(pipeline.run_incremental_update)

    # Schedule full updates daily
    schedule.every().day.at("09:00").do(pipeline.run_full_update)

    # Schedule cleanup weekly
    schedule.every().week.do(pipeline._cleanup_old_data)

    try:
        while True:
            schedule.run_pending()
            time.sleep(60)  # Check every minute

    except KeyboardInterrupt:
        logger.info("Scheduled pipeline stopped by user")

def main():
    """Main entry point"""
    args = parse_arguments()

    # Setup logging
    setup_logging()

    try:
        pipeline = DataPipeline()

        if args.command == 'update':
            pipeline.run_full_update(args.symbols)

        elif args.command == 'incremental':
            pipeline.run_incremental_update()

        elif args.command == 'backfill':
            symbols = args.symbols if args.symbols else pipeline._get_watchlist_symbols()
            pipeline.backfill_historical_data(symbols, args.years)

        elif args.command == 'export':
            symbols = args.symbols if args.symbols else pipeline._get_watchlist_symbols()
            pipeline.export_data(symbols, args.output_dir, args.formats)

        elif args.command == 'schedule':
            run_scheduled_pipeline(args.schedule_interval)

        else:
            print(f"Unknown command: {args.command}")

    except Exception as e:
        logger.error(f"Pipeline execution failed: {str(e)}")
        sys.exit(1)

if __name__ == '__main__':
    main()
