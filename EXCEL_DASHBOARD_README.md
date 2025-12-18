# Master Trading Dashboard - Excel Integration

This system provides comprehensive Excel integration for your trading analytics, giving you access to all trading data, P&L analysis, market data, technical indicators, and portfolio metrics in a professional Excel dashboard.

## 🚀 Quick Start

1. **Generate Data**: Run `python master_trading_dashboard_csv.py`
2. **Automated Update**: Run `.\update_dashboard.ps1` (PowerShell)
3. **Manual Excel Import**: Follow `EXCEL_DASHBOARD_SETUP.md`

## 📊 Data Sources Included

### Core Trading Data
- **Account Summary**: Portfolio value, buying power, cash balances
- **Positions**: Detailed position data with P&L, unrealized gains/losses
- **Orders History**: Complete trading history with fills and timestamps
- **Portfolio Analytics**: Win/loss ratios, Sharpe ratios, risk metrics

### Market Intelligence
- **Market Data**: Real-time prices, volume, market cap for watched stocks
- **Technical Indicators**: RSI, MACD, Bollinger Bands, moving averages
- **News & Sentiment**: Latest market news with sentiment analysis
- **Options Data**: Available options chains and pricing
- **Crypto Data**: Cryptocurrency prices and market data

## 📁 File Structure

```
trading_dashboard_csv/
├── account_summary.csv          # Account balances and metrics
├── positions_detailed.csv       # Position P&L and details
├── orders_history.csv           # Trading history
├── market_data.csv              # Stock market data
├── technical_indicators.csv     # Technical analysis
├── news_sentiment.csv           # News and sentiment
├── options_data.csv              # Options information
├── crypto_data.csv               # Crypto market data
├── portfolio_analytics.csv       # Performance metrics
└── EXCEL_IMPORT_INSTRUCTIONS.txt # Import guide
```

## 🛠️ Automation Scripts

### Windows Batch (generate_trading_dashboard.bat)
- Simple batch file for data generation
- Includes file verification
- Provides Excel import instructions

### PowerShell Script (update_dashboard.ps1)
- Automated data generation and Excel launch
- Virtual environment activation
- Error handling and status reporting

## 📈 Excel Dashboard Features

### Automated VBA Macro
- **One-click data import** from all CSV files
- **Dashboard summary** with key metrics
- **Auto-formatting** and conditional styling
- **Data refresh** capabilities

### Dashboard Components
- **Account Overview**: Portfolio value, buying power, cash
- **Performance Metrics**: Total P&L, win rate, position counts
- **Top Positions**: Largest holdings by market value
- **Raw Data Sheets**: All data available for custom analysis

## 🔧 Setup Instructions

### Prerequisites
- Python 3.12+ with required packages
- Microsoft Excel (any recent version)
- Windows PowerShell (for automation)

### Step-by-Step Setup

1. **Install Dependencies**:
   ```bash
   pip install -r requirements.txt
   ```

2. **Generate Initial Data**:
   ```bash
   python master_trading_dashboard_csv.py
   ```

3. **Create Excel Dashboard**:
   - Follow `EXCEL_DASHBOARD_SETUP.md`
   - Enable macros in Excel
   - Import VBA macro from `excel_dashboard_macro.bas`

4. **Set Up Automation**:
   - Use `update_dashboard.ps1` for daily updates
   - Or schedule `generate_trading_dashboard.bat` via Task Scheduler

## 📊 Excel Usage Guide

### Importing Data
1. Open `trading_dashboard.xlsm`
2. Enable macros if prompted
3. Click "Import Data" button or run macro
4. All sheets will be populated automatically

### Customizing Dashboard
- **Add Charts**: Use Excel's chart tools on data sheets
- **Create Pivot Tables**: Analyze trading patterns
- **Conditional Formatting**: Highlight profitable/losing positions
- **Custom Formulas**: Add Sharpe ratio, max drawdown calculations

### Data Refresh
- Run `.\update_dashboard.ps1` to get fresh data
- Use Excel's "Refresh All Data" macro for calculations
- Schedule automated updates for real-time monitoring

## 🔍 Data Dictionary

### Account Summary
- `portfolio_value`: Total portfolio value
- `buying_power`: Available buying power
- `cash`: Cash balance
- `day_change`: Daily P&L change
- `day_change_percent`: Daily P&L percentage

### Positions Detailed
- `symbol`: Stock symbol
- `qty`: Quantity held
- `avg_entry_price`: Average entry price
- `current_price`: Current market price
- `market_value`: Current market value
- `unrealized_pl`: Unrealized P&L
- `unrealized_plpc`: Unrealized P&L percentage

### Technical Indicators
- `rsi`: Relative Strength Index (14-period)
- `macd`: MACD line
- `macd_signal`: MACD signal line
- `macd_hist`: MACD histogram
- `bb_upper`: Bollinger Band upper
- `bb_middle`: Bollinger Band middle
- `bb_lower`: Bollinger Band lower

## 🚨 Troubleshooting

### Common Issues

**CSV Files Not Found**
- Run `python master_trading_dashboard_csv.py` first
- Check `trading_dashboard_csv/` directory exists

**Excel Macro Errors**
- Enable macros: File → Options → Trust Center
- Check VBA code in `excel_dashboard_macro.bas`

**Data Not Updating**
- Ensure CSV files are current
- Check API keys in `config/api_keys.py`
- Verify internet connection for market data

**Python Errors**
- Activate virtual environment: `venv\Scripts\activate`
- Install dependencies: `pip install -r requirements.txt`
- Check Python version: `python --version`

### Error Logs
- Check `logs/` directory for detailed error messages
- Review console output when running scripts

## 📈 Advanced Features

### Custom Excel Formulas
```excel
' Sharpe Ratio
=AVERAGE(Portfolio_Returns) / STDEV.P(Portfolio_Returns) * SQRT(252)

' Maximum Drawdown
=MIN(CUMULATIVE_RETURNS) - MAX(CUMULATIVE_RETURNS)

' Win Rate
=COUNTIF(PnL_Column, ">0") / COUNT(PnL_Column)
```

### Scheduled Updates
1. Open Task Scheduler
2. Create new task
3. Action: Start a program
4. Program: `powershell.exe`
5. Arguments: `-ExecutionPolicy Bypass -File "E:\stock-agent\update_dashboard.ps1"`

## 📞 Support

For issues with:
- **Data Generation**: Check Python script logs
- **Excel Integration**: Verify macro security settings
- **API Issues**: Validate Alpaca/Yahoo Finance credentials
- **Automation**: Test PowerShell execution policy

## 🔄 Version History

- **v1.0**: Initial CSV export system
- **v1.1**: Excel VBA macro integration
- **v1.2**: PowerShell automation script
- **v1.3**: Comprehensive dashboard with analytics

---

**Ready for advanced trading analysis!** 📊💹
