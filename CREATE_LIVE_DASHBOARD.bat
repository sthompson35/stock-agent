@echo off
echo.
echo ================================================================================
echo              LIVE EXCEL TRADING DASHBOARD CREATOR
echo ================================================================================
echo.
echo This will create your live Excel trading dashboard with VBA macros!
echo.
echo Follow these steps:
echo.
echo STEP 1: Create Excel File
echo -------------------------
echo 1. Open Microsoft Excel
echo 2. Create a new workbook (Ctrl+N)
echo 3. Save it as: trading_dashboard.xlsm (choose "Excel Macro-Enabled Workbook")
echo 4. Close Excel
echo.
echo STEP 2: Add VBA Macros
echo -----------------------
echo 1. Open trading_dashboard.xlsm
echo 2. Press Alt+F11 (opens VBA editor)
echo 3. In VBA editor: Insert → Module
echo 4. Copy ALL the code from: enhanced_excel_dashboard_macro.bas
echo 5. Paste it into the module
echo 6. Save and close VBA editor
echo.
echo STEP 3: Enable Macros
echo ----------------------
echo 1. Re-open trading_dashboard.xlsm
echo 2. If prompted: "Enable Macros" - Click YES
echo 3. File → Options → Trust Center → Trust Center Settings
echo 4. Macro Settings: Enable "Enable all macros"
echo 5. Check "Trust access to the VBA project object model"
echo.
echo STEP 4: Import Your Data
echo -------------------------
echo 1. In Excel: Alt+F8 (opens macro dialog)
echo 2. Select: ImportTradingDashboardData
echo 3. Click: Run
echo.
echo That's it! Your live trading dashboard is ready!
echo.
echo ================================================================================
echo FEATURES INCLUDED:
echo • Real-time portfolio tracking with P&L
echo • Technical analysis (RSI, MACD, Bollinger Bands)
echo • Risk metrics and analytics
echo • Market data and news sentiment
echo • Options and crypto data
echo • Automated updates capability
echo • PDF export functionality
echo ================================================================================
echo.
pause
echo.
echo Opening VBA macro file for easy copying...
notepad enhanced_excel_dashboard_macro.bas
echo.
echo Now follow the steps above to create your dashboard!
echo.
pause
