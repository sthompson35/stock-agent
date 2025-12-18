# Excel Dashboard Setup Instructions

## Step 1: Create Excel Workbook
1. Open Microsoft Excel
2. Create a new workbook (Ctrl+N)
3. Save as: `trading_dashboard.xlsm` (macro-enabled workbook)
4. Close Excel

## Step 2: Add VBA Macro
1. Open `trading_dashboard.xlsm`
2. Press Alt+F11 to open VBA editor
3. Insert → Module
4. Copy the contents of `excel_dashboard_macro.bas` and paste
5. Save and close VBA editor

## Step 3: Enable Macros
1. If prompted, enable macros when opening the file
2. File → Options → Trust Center → Trust Center Settings → Macro Settings
3. Enable "Enable all macros" and "Trust access to the VBA project object model"

## Step 4: Import Data
1. Click the "Import Data" button in the Quick Access Toolbar (if added)
2. Or run the macro: Alt+F8 → ImportTradingDashboardData → Run
3. The macro will automatically import all CSV files and create the dashboard

## Step 5: Customize Dashboard
- Add charts, pivot tables, and conditional formatting as needed
- Use the "Refresh All Data" macro to update calculations
- Schedule regular updates using the batch file

## Dashboard Features
- **Account Summary**: Portfolio value, buying power, cash
- **Portfolio Analytics**: P&L, win rate, position counts
- **Top Positions**: Largest holdings by market value
- **All Data Sheets**: Raw data for detailed analysis

## Automation
Run `generate_trading_dashboard.bat` daily to update CSV files, then use the Excel macro to refresh the dashboard.

## Troubleshooting
- If CSV folder not found: Run Python dashboard generator first
- If macro errors: Check VBA code and enable macros
- If data not updating: Ensure CSV files are current
