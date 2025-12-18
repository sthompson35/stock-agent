@echo off
REM Daily Strategy Runner - Schedule this to run every weekday at 9:30 AM
REM Usage: Run this batch file or schedule it with Windows Task Scheduler

echo ========================================
echo Daily Profit Strategy Runner
echo %DATE% %TIME%
echo ========================================

cd /d E:\stock-agent

REM Activate virtual environment if it exists
if exist .venv\Scripts\activate.bat (
    call .venv\Scripts\activate.bat
)

REM Run the strategy
python daily_strategy_runner.py

REM Log completion
echo Strategy completed at %TIME% >> daily_strategy_log.txt

echo ========================================
echo Strategy execution completed
echo ========================================

REM Keep window open for 10 seconds so user can see results
timeout /t 10
