#!/usr/bin/env python3
"""
Backtesting Script for Stock Agent

This script provides comprehensive backtesting capabilities for trading strategies.
"""

import argparse
import sys
from datetime import datetime
from pathlib import Path

# Add src to path
sys.path.insert(0, str(Path(__file__).parent / 'src'))

from models import BacktestingEngine
from utils import DataFormatter, ExportFormatter

from config.logging_config import get_logger, setup_logging

logger = get_logger(__name__)

def parse_arguments():
    """Parse command line arguments"""
    parser = argparse.ArgumentParser(description='Stock Agent Backtesting')

    parser.add_argument('symbol', help='Stock symbol to backtest')

    parser.add_argument('--start-date', required=True,
                       help='Start date (YYYY-MM-DD)')

    parser.add_argument('--end-date', required=True,
                       help='End date (YYYY-MM-DD)')

    parser.add_argument('--strategies', nargs='+',
                       default=['multi_factor'],
                       help='Strategies to test (default: multi_factor)')

    parser.add_argument('--initial-capital', type=float, default=10000.0,
                       help='Initial capital (default: 10000)')

    parser.add_argument('--output-dir', type=str, default='backtest_results',
                       help='Output directory for results')

    parser.add_argument('--export-formats', nargs='+',
                       choices=['json', 'csv', 'excel'],
                       default=['json'],
                       help='Export formats (default: json)')

    parser.add_argument('--compare', action='store_true',
                       help='Compare all strategies')

    parser.add_argument('--plot', action='store_true',
                       help='Generate plots (requires matplotlib)')

    return parser.parse_args()

def validate_dates(start_date_str, end_date_str):
    """Validate date inputs"""
    try:
        start_date = datetime.strptime(start_date_str, '%Y-%m-%d')
        end_date = datetime.strptime(end_date_str, '%Y-%m-%d')

        if start_date >= end_date:
            raise ValueError("Start date must be before end date")

        if end_date > datetime.now():
            raise ValueError("End date cannot be in the future")

        return start_date, end_date

    except ValueError as e:
        logger.error(f"Date validation error: {str(e)}")
        sys.exit(1)

def run_single_backtest(symbol, strategy, start_date, end_date, initial_capital):
    """Run backtest for single strategy"""
    logger.info(f"Running backtest for {symbol} with {strategy} strategy")

    backtester = BacktestingEngine()

    try:
        result = backtester.run_backtest(
            symbol=symbol,
            strategy_name=strategy,
            start_date=start_date,
            end_date=end_date,
            initial_capital=initial_capital
        )

        logger.info(f"Backtest completed: {result.total_return:.2%} return")
        return result

    except Exception as e:
        logger.error(f"Error running backtest for {strategy}: {str(e)}")
        return None

def run_strategy_comparison(symbol, strategies, start_date, end_date, initial_capital):
    """Run backtest comparison for multiple strategies"""
    logger.info(f"Comparing {len(strategies)} strategies for {symbol}")

    BacktestingEngine()
    results = {}

    for strategy in strategies:
        result = run_single_backtest(symbol, strategy, start_date, end_date, initial_capital)
        if result:
            results[strategy] = result

    return results

def generate_comparison_report(results):
    """Generate strategy comparison report"""
    if not results:
        return "No results to compare"

    report = []
    report.append("=" * 60)
    report.append("STRATEGY COMPARISON REPORT")
    report.append("=" * 60)

    # Sort by total return
    sorted_results = sorted(results.items(),
                          key=lambda x: x[1].total_return,
                          reverse=True)

    report.append("<30")
    report.append("-" * 60)

    for _strategy, _result in sorted_results:
        report.append("<15"
                      "<10.2%"
                      "<10.2f"
                      "<10.2%"
                      "<10.2f")

    report.append("-" * 60)

    # Best strategy
    best_strategy = sorted_results[0][0]
    best_return = sorted_results[0][1].total_return
    report.append(f"\nBest Strategy: {best_strategy} ({best_return:.2%} return)")

    # Summary statistics
    returns = [r.total_return for r in results.values()]
    avg_return = sum(returns) / len(returns)
    best_return = max(returns)
    worst_return = min(returns)

    report.append(f"Average Return: {avg_return:.2%}")
    report.append(f"Best Return: {best_return:.2%}")
    report.append(f"Worst Return: {worst_return:.2%}")
    report.append(f"Return Spread: {best_return - worst_return:.2%}")

    report.append("=" * 60)

    return "\n".join(report)

def export_results(results, output_dir, formats, symbol):
    """Export results to various formats"""
    Path(output_dir).mkdir(exist_ok=True)

    timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
    base_filename = f"{output_dir}/backtest_{symbol}_{timestamp}"

    for fmt in formats:
        try:
            if fmt == 'json':
                filename = f"{base_filename}.json"
                ExportFormatter.to_json(results, filename)

            elif fmt == 'csv':
                # Export each strategy's results
                for strategy_name, result in results.items():
                    filename = f"{base_filename}_{strategy_name}.csv"
                    data = {
                        'trades': result.trades,
                        'portfolio_values': result.portfolio_values,
                        'daily_returns': result.daily_returns
                    }
                    ExportFormatter.to_csv(data, filename)

            elif fmt == 'excel':
                filename = f"{base_filename}.xlsx"
                excel_data = {}

                for strategy_name, result in results.items():
                    excel_data[f"{strategy_name}_trades"] = result.trades
                    excel_data[f"{strategy_name}_portfolio"] = result.portfolio_values
                    excel_data[f"{strategy_name}_returns"] = result.daily_returns

                ExportFormatter.to_excel(excel_data, filename)

            logger.info(f"Exported {fmt} results to {filename}")

        except Exception as e:
            logger.error(f"Error exporting {fmt}: {str(e)}")

def generate_plots(results, output_dir, symbol):
    """Generate performance plots"""
    try:
        import matplotlib.pyplot as plt
        import seaborn as sns

        sns.set_style("whitegrid")
        Path(output_dir).mkdir(exist_ok=True)

        # Portfolio value comparison
        plt.figure(figsize=(12, 8))

        for strategy_name, result in results.items():
            plt.plot(result.portfolio_values, label=strategy_name, linewidth=2)

        plt.title(f'Portfolio Value Comparison - {symbol}')
        plt.xlabel('Trading Days')
        plt.ylabel('Portfolio Value ($)')
        plt.legend()
        plt.grid(True, alpha=0.3)

        plot_file = f"{output_dir}/portfolio_comparison_{symbol}.png"
        plt.savefig(plot_file, dpi=300, bbox_inches='tight')
        plt.close()

        # Returns distribution
        plt.figure(figsize=(12, 6))

        return_data = []
        labels = []

        for strategy_name, result in results.items():
            if result.daily_returns:
                return_data.append(result.daily_returns)
                labels.append(strategy_name)

        if return_data:
            plt.hist(return_data, bins=50, alpha=0.7, label=labels)
            plt.title(f'Returns Distribution - {symbol}')
            plt.xlabel('Daily Return')
            plt.ylabel('Frequency')
            plt.legend()

            plot_file = f"{output_dir}/returns_distribution_{symbol}.png"
            plt.savefig(plot_file, dpi=300, bbox_inches='tight')
            plt.close()

        logger.info(f"Generated plots in {output_dir}")

    except ImportError:
        logger.warning("Matplotlib not available, skipping plot generation")
    except Exception as e:
        logger.error(f"Error generating plots: {str(e)}")

def main():
    """Main entry point"""
    args = parse_arguments()

    # Setup logging
    setup_logging()

    # Validate inputs
    start_date, end_date = validate_dates(args.start_date, args.end_date)

    logger.info(f"Starting backtest for {args.symbol}")
    logger.info(f"Period: {start_date.date()} to {end_date.date()}")
    logger.info(f"Strategies: {', '.join(args.strategies)}")
    logger.info(f"Initial Capital: ${args.initial_capital:,.2f}")

    try:
        if args.compare or len(args.strategies) > 1:
            # Run strategy comparison
            results = run_strategy_comparison(
                args.symbol, args.strategies, start_date, end_date, args.initial_capital
            )

            if results:
                # Generate comparison report
                comparison_report = generate_comparison_report(results)
                print(comparison_report)

                # Export results
                export_results(results, args.output_dir, args.export_formats, args.symbol)

                # Generate plots
                if args.plot:
                    generate_plots(results, args.output_dir, args.symbol)

        else:
            # Run single strategy backtest
            strategy = args.strategies[0]
            result = run_single_backtest(
                args.symbol, strategy, start_date, end_date, args.initial_capital
            )

            if result:
                # Format and display results
                formatter = DataFormatter()
                formatted_result = formatter.format_backtest_results({
                    'symbol': args.symbol,
                    'strategy': strategy,
                    'total_return': result.total_return,
                    'annualized_return': result.annualized_return,
                    'sharpe_ratio': result.sharpe_ratio,
                    'max_drawdown': result.max_drawdown,
                    'win_rate': result.win_rate,
                    'total_trades': result.total_trades,
                    'benchmark_return': result.benchmark_return,
                    'alpha': result.alpha,
                    'beta': result.beta,
                    'trades': result.trades
                })

                print("\nBACKTEST RESULTS:")
                print("=" * 40)
                for key, value in formatted_result.items():
                    if key != 'trades':
                        print(f"{key.replace('_', ' ').title()}: {value}")

                # Export results
                export_results({strategy: result}, args.output_dir, args.export_formats, args.symbol)

                # Generate plots
                if args.plot:
                    generate_plots({strategy: result}, args.output_dir, args.symbol)

    except Exception as e:
        logger.error(f"Backtest failed: {str(e)}")
        sys.exit(1)

if __name__ == '__main__':
    main()
