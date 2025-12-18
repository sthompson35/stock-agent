@echo off
REM Master Trading Dashboard - CSV Export for Excel
REM Generates comprehensive trading data for Excel analysis

echo ========================================
echo Master Trading Dashboard Generator
echo %DATE% %TIME%
echo ========================================

cd /d E:\stock-agent

REM Activate virtual environment if it exists
if exist .venv\Scripts\activate.bat (
    call .venv\Scripts\activate.bat
)

REM Run the dashboard generator
python master_trading_dashboard_csv.py

REM Check if files were created
if exist trading_dashboard_csv\account_summary.csv (
    echo.
    echo ✅ Dashboard files generated successfully!
    echo 📁 Location: E:\stock-agent\trading_dashboard_csv\
    echo.
    echo 📊 Files created:
    dir /b trading_dashboard_csv\*.csv
    echo.
    echo 📋 Next steps:
    echo 1. Open Excel
    echo 2. Go to Data -^> Get Data -^> From File -^> From Text/CSV
    echo 3. Import each CSV file as separate sheets
    echo 4. See EXCEL_IMPORT_INSTRUCTIONS.txt for detailed setup
    echo.
    echo 🔄 To update: Run this batch file again
) else (
    echo.
    echo ❌ Error: Dashboard files not generated
    echo Please check the Python script output above
)

echo.
echo ========================================
echo Press any key to continue...
pause >nul
