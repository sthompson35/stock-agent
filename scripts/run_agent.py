#!/usr/bin/env python3
"""
Stock Agent Runner Script

This script provides a command-line interface to run the stock trading agent.
"""

import argparse
import signal
import sys
import time
from pathlib import Path

# Add root and src to path
root_path = str(Path(__file__).parent.parent)
src_path = str(Path(__file__).parent.parent / 'src')
sys.path.insert(0, root_path)
sys.path.insert(0, src_path)

from agent import AgentState, StockAgent, TradingMode
from utils import DataFormatter

from config.logging_config import get_logger, setup_logging

logger = get_logger(__name__)

def signal_handler(signum, frame):
    """Handle shutdown signals"""
    logger.info(f"Received signal {signum}, shutting down agent...")
    if 'agent_instance' in globals():
        agent_instance.stop()
    sys.exit(0)

def parse_arguments():
    """Parse command line arguments"""
    parser = argparse.ArgumentParser(description='Stock Agent - Automated Trading System')

    parser.add_argument('--mode', choices=['live', 'paper', 'simulation'],
                       default='paper', help='Trading mode (default: paper)')

    parser.add_argument('--config', type=str,
                       help='Path to configuration file')

    parser.add_argument('--log-level', choices=['DEBUG', 'INFO', 'WARNING', 'ERROR'],
                       default='INFO', help='Logging level (default: INFO)')

    parser.add_argument('--watchlist', nargs='+',
                       help='List of symbols to watch')

    parser.add_argument('--command', choices=['start', 'stop', 'status', 'backtest'],
                       default='start', help='Command to execute (default: start)')

    parser.add_argument('--symbol', type=str,
                       help='Symbol for backtest command')

    parser.add_argument('--start-date', type=str,
                       help='Start date for backtest (YYYY-MM-DD)')

    parser.add_argument('--end-date', type=str,
                       help='End date for backtest (YYYY-MM-DD)')

    parser.add_argument('--strategy', type=str, default='multi_factor',
                       help='Strategy for backtest (default: multi_factor)')

    return parser.parse_args()

def setup_agent(args):
    """Setup and configure the agent"""
    # Setup logging
    setup_logging(level=args.log_level)

    # Determine trading mode
    mode_map = {
        'live': TradingMode.LIVE,
        'paper': TradingMode.PAPER,
        'simulation': TradingMode.SIMULATION
    }
    mode = mode_map[args.mode]

    # Create agent
    agent = StockAgent(mode=mode)

    # Update watchlist if provided
    if args.watchlist:
        for symbol in args.watchlist:
            agent.add_to_watchlist(symbol.upper())

    return agent

def run_agent(agent):
    """Run the agent interactively"""
    global agent_instance
    agent_instance = agent

    # Setup signal handlers
    signal.signal(signal.SIGINT, signal_handler)
    signal.signal(signal.SIGTERM, signal_handler)

    try:
        logger.info("Starting Stock Agent...")
        agent.start()

        # Keep running until interrupted
        while agent.state == AgentState.RUNNING:
            time.sleep(1)

    except KeyboardInterrupt:
        logger.info("Interrupted by user")
    except Exception as e:
        logger.error(f"Error running agent: {str(e)}")
    finally:
        agent.stop()

def show_status(agent):
    """Show agent status"""
    try:
        status = agent.get_status()

        print("\n" + "="*50)
        print("STOCK AGENT STATUS")
        print("="*50)
        print(f"State: {status['state']}")
        print(f"Mode: {status['mode']}")
        print(f"Uptime: {status['uptime']:.1f} seconds")
        print(f"Last Update: {status['last_update'].strftime('%Y-%m-%d %H:%M:%S')}")
        print(f"Active Positions: {status['active_positions']}")
        print(f"Portfolio Value: ${status['portfolio_value']:,.2f}")
        print(f"Daily P&L: ${status['daily_pnl']:,.2f}")
        print(f"Win Rate: {status['win_rate']:.2%}")
        print(f"Total Trades: {status['total_trades']}")
        print("="*50)
    except Exception as e:
        logger.error(f"Error: {str(e)}")
        print(f"Error: {str(e)}")

def run_backtest(agent, args):
    """Run backtest"""
    if not args.symbol:
        print("Error: --symbol is required for backtest")
        return

    if not args.start_date or not args.end_date:
        print("Error: --start-date and --end-date are required for backtest")
        return

    try:
        from datetime import datetime
        start_date = datetime.strptime(args.start_date, '%Y-%m-%d')
        end_date = datetime.strptime(args.end_date, '%Y-%m-%d')

        print(f"Running backtest for {args.symbol} from {args.start_date} to {args.end_date}")
        print(f"Strategy: {args.strategy}")
        print("-" * 50)

        results = agent.run_backtest(args.symbol, start_date, end_date, args.strategy)

        # Format and display results
        formatter = DataFormatter()
        formatted_results = formatter.format_backtest_results(results)

        print("BACKTEST RESULTS:")
        for key, value in formatted_results.items():
            if key != 'trades':  # Skip trades for summary
                print(f"{key.replace('_', ' ').title()}: {value}")

        print(f"\nTotal Trades: {len(results.get('trades', []))}")

        # Show sample trades
        trades = results.get('trades', [])
        if trades:
            print("\nSAMPLE TRADES:")
            for i, trade in enumerate(trades[:5]):  # Show first 5 trades
                print(f"Trade {i+1}: {trade['type']} {trade['shares']} shares @ ${trade['price']:.2f}")

            if len(trades) > 5:
                print(f"... and {len(trades) - 5} more trades")

    except Exception as e:
        print(f"Error running backtest: {str(e)}")

def show_help():
    """Show help information"""
    help_text = """
Stock Agent - Automated Trading System

COMMANDS:
  start     Start the trading agent
  stop      Stop the trading agent
  status    Show agent status
  backtest  Run backtest for a symbol

OPTIONS:
  --mode        Trading mode: live, paper, simulation (default: paper)
  --log-level   Logging level: DEBUG, INFO, WARNING, ERROR (default: INFO)
  --watchlist   List of symbols to watch (space separated)
  --symbol      Symbol for backtest
  --start-date  Start date for backtest (YYYY-MM-DD)
  --end-date    End date for backtest (YYYY-MM-DD)
  --strategy    Strategy for backtest (default: multi_factor)

EXAMPLES:
  python run_agent.py --mode paper --watchlist AAPL MSFT GOOGL
  python run_agent.py --command status
  python run_agent.py --command backtest --symbol AAPL --start-date 2023-01-01 --end-date 2023-12-31

For more information, see README.md
"""
    print(help_text)

def main():
    """Main entry point"""
    args = parse_arguments()

    if args.command == 'help':
        show_help()
        return

    try:
        agent = setup_agent(args)

        if args.command == 'start':
            run_agent(agent)
        elif args.command == 'status':
            show_status(agent)
        elif args.command == 'backtest':
            run_backtest(agent, args)
        else:
            print(f"Unknown command: {args.command}")
            show_help()

    except Exception as e:
        logger.error(f"Error: {str(e)}")
        print(f"Error: {str(e)}")
        sys.exit(1)

if __name__ == '__main__':
    main()
