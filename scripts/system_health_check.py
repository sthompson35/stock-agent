"""
System Health Check and Validation Script
Ensures all components are ready for real-time trading
"""

import os
import sys
from datetime import datetime
from pathlib import Path

from colorama import Fore, Style, init

init(autoreset=True)

# Add src and root to path for imports
project_root = Path(__file__).parent.parent
sys.path.insert(0, str(project_root / 'src'))
sys.path.insert(0, str(project_root))


def print_header(text):
    """Print formatted header"""
    print(f"\n{Fore.CYAN}{'='*80}")
    print(f"{Fore.CYAN}{text:^80}")
    print(f"{Fore.CYAN}{'='*80}{Style.RESET_ALL}\n")


def print_check(item, status, details=""):
    """Print check result"""
    if status:
        symbol = f"{Fore.GREEN}✓"
        status_text = "PASS"
    else:
        symbol = f"{Fore.RED}✗"
        status_text = "FAIL"

    print(f"{symbol} {item:.<60} [{status_text}]{Style.RESET_ALL}")
    if details:
        print(f"  {Fore.YELLOW}{details}{Style.RESET_ALL}")


def check_environment():
    """Check environment variables"""
    print_header("ENVIRONMENT CONFIGURATION")

    checks = []

    # Check for .env file
    env_exists = Path('.env').exists()
    print_check(".env file exists", env_exists)
    checks.append(env_exists)

    if not env_exists:
        print(f"  {Fore.YELLOW}Tip: Copy .env.example to .env and configure{Style.RESET_ALL}")
        return all(checks)

    from dotenv import load_dotenv
    load_dotenv()

    # Check critical environment variables
    required_vars = [
        ('ALPACA_PAPER_API_KEY', 'Alpaca Paper Trading API Key'),
        ('ALPACA_PAPER_API_SECRET', 'Alpaca Paper Trading Secret'),
    ]

    for var_name, description in required_vars:
        value = os.getenv(var_name)
        is_set = value and value != f'your_{var_name.lower()}_here' and len(value) > 10
        print_check(description, is_set)
        checks.append(is_set)

        if not is_set:
            print(f"  {Fore.YELLOW}Set {var_name} in .env file{Style.RESET_ALL}")

    return all(checks)


def check_dependencies():
    """Check required Python packages"""
    print_header("PYTHON DEPENDENCIES")

    required_packages = [
        ('pandas', 'Data manipulation'),
        ('numpy', 'Numerical computing'),
        ('yfinance', 'Yahoo Finance data'),
        ('alpaca', 'Alpaca trading API', 'alpaca-py'),
        ('dotenv', 'Environment variables', 'python-dotenv'),
        ('ta', 'Technical analysis'),
        ('sklearn', 'Machine learning', 'scikit-learn'),
        ('requests', 'HTTP requests'),
        ('sqlalchemy', 'Database ORM'),
    ]

    checks = []
    for package_info in required_packages:
        if len(package_info) == 2:
            package, description = package_info
            import_name = package
        else:
            import_name, description, package = package_info

        try:
            __import__(import_name)
            print_check(description, True, f"({package})")
            checks.append(True)
        except ImportError:
            print_check(description, False, f"Install: pip install {package}")
            checks.append(False)

    return all(checks)


def check_directories():
    """Check required directories exist"""
    print_header("DIRECTORY STRUCTURE")

    required_dirs = [
        'logs',
        'data',
        'config',
        'src',
        'src/agent',
        'src/agent/bots',
        'src/data',
        'src/trading',
        'src/models',
    ]

    checks = []
    for dir_path in required_dirs:
        exists = Path(dir_path).exists()
        if not exists:
            # Try to create it
            try:
                Path(dir_path).mkdir(parents=True, exist_ok=True)
                exists = True
                print_check(f"Directory: {dir_path}", exists, "Created")
            except Exception as e:
                print_check(f"Directory: {dir_path}", False, str(e))
        else:
            print_check(f"Directory: {dir_path}", exists)
        checks.append(exists)

    return all(checks)


def check_configuration_files():
    """Check configuration files"""
    print_header("CONFIGURATION FILES")

    config_files = [
        ('config/settings.py', 'Main settings'),
        ('config/logging_config.py', 'Logging configuration'),
        ('config/bot_configs.py', 'Bot configurations'),
        ('config/realtime_config.py', 'Real-time trading settings'),
    ]

    checks = []
    for file_path, description in config_files:
        exists = Path(file_path).exists()
        print_check(description, exists, file_path)
        checks.append(exists)

    return all(checks)


def check_trading_bots():
    """Check trading bot implementations"""
    print_header("TRADING BOTS")

    bot_files = [
        ('src/agent/bots/base_bot.py', 'Base Bot'),
        ('src/agent/bots/momentum_bot.py', 'Momentum Bot'),
        ('src/agent/bots/mean_reversion_bot.py', 'Mean Reversion Bot'),
        ('src/agent/bots/rsi_bot.py', 'RSI Bot'),
        ('src/agent/bots/macd_bot.py', 'MACD Bot'),
        ('src/agent/bots/multi_strategy_bot.py', 'Multi-Strategy Bot'),
    ]

    checks = []
    for file_path, description in bot_files:
        exists = Path(file_path).exists()
        print_check(description, exists, file_path)
        checks.append(exists)

    return all(checks)


def check_alpaca_connection():
    """Check Alpaca API connection"""
    print_header("ALPACA API CONNECTION")

    try:
        from dotenv import load_dotenv
        load_dotenv()

        from alpaca.trading.client import TradingClient

        api_key = os.getenv('ALPACA_PAPER_API_KEY')
        api_secret = os.getenv('ALPACA_PAPER_API_SECRET')

        if not api_key or not api_secret:
            print_check("API credentials", False, "Missing credentials in .env")
            return False

        client = TradingClient(api_key, api_secret, paper=True)
        account = client.get_account()

        print_check("API connection", True)
        print_check("Account status", account.status == 'ACTIVE', f"Status: {account.status}")
        print_check("Trading enabled", account.trading_blocked is False)

        print(f"\n{Fore.GREEN}Account Details:{Style.RESET_ALL}")
        print(f"  Portfolio Value: ${float(account.portfolio_value):,.2f}")
        print(f"  Buying Power: ${float(account.buying_power):,.2f}")
        print(f"  Cash: ${float(account.cash):,.2f}")

        return True

    except Exception as e:
        print_check("API connection", False, str(e))
        return False


def check_market_data():
    """Check market data access"""
    print_header("MARKET DATA ACCESS")

    try:
        import yfinance as yf

        # Test data fetch
        ticker = yf.Ticker('AAPL')
        data = ticker.history(period='5d')

        if len(data) > 0:
            print_check("Yahoo Finance data", True, f"Retrieved {len(data)} days of AAPL data")
            return True
        else:
            print_check("Yahoo Finance data", False, "No data retrieved")
            return False

    except Exception as e:
        print_check("Yahoo Finance data", False, str(e))
        return False


def check_imports():
    """Check critical module imports"""
    print_header("MODULE IMPORTS")

    critical_imports = [
        ('agent.stock_agent', 'Stock Agent'),
        ('agent.bots.momentum_bot', 'Momentum Bot'),
        ('data.data_fetcher', 'Data Fetcher'),
        ('trading.broker_interface', 'Broker Interface'),
        ('config.settings', 'Settings'),
    ]

    checks = []
    for module_path, description in critical_imports:
        try:
            __import__(module_path)
            print_check(description, True, module_path)
            checks.append(True)
        except ImportError as e:
            print_check(description, False, str(e))
            checks.append(False)

    return all(checks)


def print_summary(results):
    """Print final summary"""
    print_header("VALIDATION SUMMARY")

    total = len(results)
    passed = sum(results.values())
    failed = total - passed

    success_rate = (passed / total * 100) if total > 0 else 0

    print(f"Total Checks: {total}")
    print(f"{Fore.GREEN}Passed: {passed}{Style.RESET_ALL}")
    print(f"{Fore.RED}Failed: {failed}{Style.RESET_ALL}")
    print(f"Success Rate: {success_rate:.1f}%")

    if success_rate == 100:
        print(f"\n{Fore.GREEN}✓ System is ready for real-time trading!{Style.RESET_ALL}")
        return True
    elif success_rate >= 80:
        print(f"\n{Fore.YELLOW}⚠ System is mostly ready but has some issues{Style.RESET_ALL}")
        return False
    else:
        print(f"\n{Fore.RED}✗ System has critical issues, please fix before trading{Style.RESET_ALL}")
        return False


def main():
    """Run all health checks"""
    print(f"\n{Fore.CYAN}{'='*80}")
    print(f"{Fore.CYAN}{'STOCK TRADING SYSTEM HEALTH CHECK':^80}")
    print(f"{Fore.CYAN}{datetime.now().strftime('%Y-%m-%d %H:%M:%S'):^80}")
    print(f"{Fore.CYAN}{'='*80}{Style.RESET_ALL}")

    results = {}

    # Run all checks
    results['Environment'] = check_environment()
    results['Dependencies'] = check_dependencies()
    results['Directories'] = check_directories()
    results['Configuration'] = check_configuration_files()
    results['Trading Bots'] = check_trading_bots()
    results['Module Imports'] = check_imports()
    results['Market Data'] = check_market_data()
    results['Alpaca Connection'] = check_alpaca_connection()

    # Print summary
    system_ready = print_summary(results)

    return 0 if system_ready else 1


if __name__ == "__main__":
    exit(main())
