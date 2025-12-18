"""
Trading Bot Examples

Quick examples to get started with each bot.
"""

# Example 1: Run Momentum Bot
def example_momentum_bot():
    """
    Momentum bot trades stocks with strong upward price momentum.
    Best for trending markets.
    """
    from src.agent.bots.momentum_bot import MomentumBot

    bot = MomentumBot(
        symbols=["AAPL", "MSFT", "GOOGL", "NVDA", "TSLA"],
        lookback_period=20,      # 20-day momentum
        roc_threshold=2.0,       # 2% minimum rate of change
        ma_period=50,            # 50-day moving average
        max_position_size=1000.0,
        stop_loss_pct=0.03,      # 3% stop loss
        take_profit_pct=0.06,    # 6% take profit
        update_interval=300      # Check every 5 minutes
    )

    print("Starting Momentum Bot...")
    bot.start()


# Example 2: Run Mean Reversion Bot
def example_mean_reversion_bot():
    """
    Mean reversion bot buys oversold stocks and sells overbought.
    Best for range-bound markets and ETFs.
    """
    from src.agent.bots.mean_reversion_bot import MeanReversionBot

    bot = MeanReversionBot(
        symbols=["SPY", "QQQ", "DIA", "IWM"],  # ETFs work great
        bb_period=20,            # 20-day Bollinger Bands
        bb_std=2.0,              # 2 standard deviations
        rsi_oversold=30,         # Buy when RSI < 30
        rsi_overbought=70,       # Sell when RSI > 70
        max_position_size=2000.0,
        stop_loss_pct=0.04,
        take_profit_pct=0.05,
        update_interval=300
    )

    print("Starting Mean Reversion Bot...")
    bot.start()


# Example 3: Run RSI Bot
def example_rsi_bot():
    """
    RSI bot trades based on overbought/oversold conditions.
    Includes bullish divergence detection.
    """
    from src.agent.bots.rsi_bot import RSIBot

    bot = RSIBot(
        symbols=["AAPL", "MSFT", "NVDA", "AMD", "TSLA"],
        rsi_period=14,           # 14-day RSI
        rsi_oversold=30,
        rsi_overbought=70,
        use_divergence=True,     # Detect bullish divergences
        max_position_size=1500.0,
        stop_loss_pct=0.05,
        take_profit_pct=0.08,
        update_interval=300
    )

    print("Starting RSI Bot...")
    bot.start()


# Example 4: Run MACD Bot
def example_macd_bot():
    """
    MACD bot trades on MACD crossovers with histogram confirmation.
    Includes trend filter to avoid counter-trend trades.
    """
    from src.agent.bots.macd_bot import MACDBot

    bot = MACDBot(
        symbols=["AAPL", "MSFT", "GOOGL", "AMZN", "META"],
        fast_period=12,
        slow_period=26,
        signal_period=9,
        use_histogram=True,      # Confirm with histogram
        trend_filter=True,       # Only trade with trend
        max_position_size=2000.0,
        stop_loss_pct=0.04,
        take_profit_pct=0.08,
        update_interval=300
    )

    print("Starting MACD Bot...")
    bot.start()


# Example 5: Run Multi-Strategy Bot (RECOMMENDED)
def example_multi_strategy_bot():
    """
    Multi-strategy bot runs all 4 strategies in parallel.
    Automatically allocates capital based on performance.
    This is the most diversified and recommended approach.
    """
    from src.agent.bots.multi_strategy_bot import MultiStrategyBot

    bot = MultiStrategyBot(
        symbols=[
            # Tech stocks
            "AAPL", "MSFT", "GOOGL", "AMZN", "META",
            # Semiconductors
            "NVDA", "AMD", "INTC",
            # Other
            "TSLA",
            # ETFs
            "SPY", "QQQ", "DIA", "IWM"
        ],
        total_capital=10000.0,       # $10k total capital
        enable_momentum=True,        # Enable momentum strategy
        enable_mean_reversion=True,  # Enable mean reversion
        enable_rsi=True,             # Enable RSI strategy
        enable_macd=True,            # Enable MACD strategy
        rebalance_interval=3600      # Rebalance every hour
    )

    print("Starting Multi-Strategy Bot...")
    bot.start()


# Example 6: Custom Symbol List
def example_custom_symbols():
    """
    Trade specific stocks of your choice.
    """
    from src.agent.bots.momentum_bot import MomentumBot

    # Your custom watchlist
    my_stocks = [
        "ET",     # Energy Transfer
        "XOM",    # Exxon
        "CVX",    # Chevron
        "COP",    # ConocoPhillips
        "SLB"     # Schlumberger
    ]

    bot = MomentumBot(
        symbols=my_stocks,
        max_position_size=500.0,  # Smaller positions
        stop_loss_pct=0.05,
        take_profit_pct=0.10,
        update_interval=300
    )

    bot.start()


# Example 7: Conservative Settings
def example_conservative():
    """
    Conservative trading with tight risk controls.
    """
    from src.agent.bots.multi_strategy_bot import MultiStrategyBot

    bot = MultiStrategyBot(
        symbols=["SPY", "QQQ", "DIA"],  # Only ETFs
        total_capital=5000.0,            # Smaller capital
        enable_momentum=False,           # Disable aggressive strategies
        enable_mean_reversion=True,      # Only mean reversion
        enable_rsi=True,                 # And RSI
        enable_macd=False,
        rebalance_interval=7200          # Rebalance every 2 hours
    )

    bot.start()


# Example 8: Aggressive Settings
def example_aggressive():
    """
    Aggressive trading for higher risk/reward.
    """
    from src.agent.bots.momentum_bot import MomentumBot

    bot = MomentumBot(
        symbols=["TSLA", "NVDA", "AMD", "MSTR", "COIN"],  # Volatile stocks
        lookback_period=10,          # Shorter lookback (more reactive)
        roc_threshold=3.0,           # Higher threshold (stronger signals)
        ma_period=20,                # Shorter MA (more trades)
        max_position_size=2000.0,    # Larger positions
        stop_loss_pct=0.05,          # Wider stop loss
        take_profit_pct=0.12,        # Higher profit target
        update_interval=180          # Check every 3 minutes
    )

    bot.start()


# Example 9: Get Bot Status
def example_monitor_bot():
    """
    Monitor a running bot's performance.
    """
    from src.agent.bots.momentum_bot import MomentumBot

    bot = MomentumBot(
        symbols=["AAPL", "MSFT"],
        max_position_size=1000.0,
        update_interval=60
    )

    # In another thread/process, you can check status
    status = bot.get_status()
    print(f"Bot: {status['name']}")
    print(f"Status: {status['status']}")
    print(f"Total Trades: {status['total_trades']}")
    print(f"Win Rate: {status['winning_trades']}/{status['total_trades']}")
    print(f"Total P&L: ${status['total_pnl']:.2f}")
    print(f"Open Positions: {status['open_positions']}")


if __name__ == "__main__":
    # Choose which example to run

    examples = {
        '1': ('Momentum Bot', example_momentum_bot),
        '2': ('Mean Reversion Bot', example_mean_reversion_bot),
        '3': ('RSI Bot', example_rsi_bot),
        '4': ('MACD Bot', example_macd_bot),
        '5': ('Multi-Strategy Bot', example_multi_strategy_bot),
        '6': ('Custom Symbols', example_custom_symbols),
        '7': ('Conservative', example_conservative),
        '8': ('Aggressive', example_aggressive),
    }

    print("\nTrading Bot Examples")
    print("=" * 50)
    for key, (name, _) in examples.items():
        print(f"{key}. {name}")
    print("=" * 50)

    choice = input("\nSelect example (1-8): ").strip()

    if choice in examples:
        name, func = examples[choice]
        print(f"\nRunning: {name}")
        print("Press Ctrl+C to stop\n")

        try:
            func()
        except KeyboardInterrupt:
            print(f"\n\n{name} stopped by user")
        except Exception as e:
            print(f"\nError: {e}")
            import traceback
            traceback.print_exc()
    else:
        print("Invalid choice")
