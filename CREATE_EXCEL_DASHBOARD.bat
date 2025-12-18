@echo off
echo.
echo ===============================================
echo    EXCEL DASHBOARD CREATION ASSISTANT
echo ===============================================
echo.
echo I'll help you create your Excel trading dashboard!
echo.
echo STEP 1: Create New Excel File
echo -----------------------------
echo 1. Open Microsoft Excel
echo 2. Create a new workbook (Ctrl+N)
echo 3. Save it as: trading_dashboard.xlsm
echo    (Choose "Excel Macro-Enabled Workbook (*.xlsm)")
echo.
echo STEP 2: Add VBA Macros
echo -----------------------
echo 1. Press Alt+F11 to open VBA editor
echo 2. Right-click in the Project Explorer
echo 3. Insert → Module
echo 4. Copy all the code from: enhanced_excel_dashboard_macro.bas
echo 5. Paste it into the new module
echo 6. Close VBA editor (Alt+Q)
echo.
echo STEP 3: Generate Trading Data
echo ------------------------------
echo 1. Return to this folder
echo 2. Run: python master_trading_dashboard_csv.py
echo.
echo STEP 4: Import Data into Excel
echo -------------------------------
echo 1. In Excel, press Alt+F8
echo 2. Select "ImportTradingDashboardData"
echo 3. Click "Run"
echo.
echo ===============================================
echo.
echo Ready to start? Press any key to open Excel...
pause >nul

start excel.exe

echo.
echo Excel opened! Follow the steps above.
echo.
echo When done, your dashboard will have:
echo • Real-time portfolio tracking
echo • Technical analysis charts
echo • P&L analytics
echo • Risk management metrics
echo.
pause
