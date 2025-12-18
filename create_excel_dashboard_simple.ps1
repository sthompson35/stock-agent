# Simple Excel Dashboard Creator
# Creates a basic Excel file with VBA macro setup instructions

param(
    [string]$OutputPath = "$PSScriptRoot\trading_dashboard.xlsm"
)

Write-Host "🚀 Creating Excel Trading Dashboard Template..." -ForegroundColor Cyan
Write-Host "Output: $OutputPath" -ForegroundColor Gray
Write-Host ""

# Create a simple batch file to help with Excel creation
$batchContent = @"
@echo off
echo Creating Excel Trading Dashboard...
echo.
echo This will create a new Excel file with VBA macros.
echo Please follow these steps:
echo.
echo 1. Open Microsoft Excel
echo 2. Create a new workbook (Ctrl+N)
echo 3. Press Alt+F11 to open VBA editor
echo 4. Insert → Module
echo 5. Copy the entire contents of enhanced_excel_dashboard_macro.bas
echo 6. Paste into the module
echo 7. Save as: trading_dashboard.xlsm (macro-enabled)
echo.
echo Then run: python master_trading_dashboard_csv.py
echo And use Alt+F8 to import data
echo.
pause
"@

$batchPath = Join-Path $PSScriptRoot "create_excel_dashboard.bat"
$batchContent | Out-File -FilePath $batchPath -Encoding ASCII

Write-Host "✅ Created setup batch file: create_excel_dashboard.bat" -ForegroundColor Green
Write-Host ""

# Try to create Excel file using COM if available
try {
    $excel = New-Object -ComObject Excel.Application -ErrorAction Stop
    $excel.Visible = $false
    $excel.DisplayAlerts = $false

    $workbook = $excel.Workbooks.Add()

    # Create Instructions sheet
    $instructionsSheet = $workbook.Sheets.Item(1)
    $instructionsSheet.Name = "Instructions"

    $instructionsSheet.Range("A1").Value = "TRADING DASHBOARD SETUP INSTRUCTIONS"
    $instructionsSheet.Range("A1").Font.Size = 16
    $instructionsSheet.Range("A1").Font.Bold = $true

    $instructionsSheet.Range("A3").Value = "QUICK START:"
    $instructionsSheet.Range("A3").Font.Bold = $true

    $steps = @(
        "1. Generate Data: python master_trading_dashboard_csv.py",
        "2. Import Data: Alt+F8 → ImportTradingDashboardData → Run",
        "3. Schedule Updates: .\setup_dashboard_scheduler.ps1",
        "",
        "FEATURES:",
        "• Real-time Portfolio Tracking",
        "• Technical Analysis (RSI, MACD, Bollinger)",
        "• P&L Analytics & Risk Metrics",
        "• Market Data & News Sentiment",
        "• Options & Crypto Data",
        "• Automated Updates",
        "• PDF Export Capability"
    )

    for ($i = 0; $i -lt $steps.Count; $i++) {
        $row = $i + 4
        $instructionsSheet.Range("A$row").Value = $steps[$i]
    }

    # Create Dashboard sheet
    $dashboardSheet = $workbook.Sheets.Add()
    $dashboardSheet.Name = "Dashboard"

    $dashboardSheet.Range("A1").Value = "MASTER TRADING DASHBOARD"
    $dashboardSheet.Range("A1").Font.Size = 18
    $dashboardSheet.Range("A1").Font.Bold = $true

    $dashboardSheet.Range("A3").Value = "Click 'Import Data' macro to load your trading data!"
    $dashboardSheet.Range("A3").Font.Size = 12
    $dashboardSheet.Range("A3").Font.Color = 255

    # Save as macro-enabled workbook
    $workbook.SaveAs($OutputPath, 52) # xlOpenXMLWorkbookMacroEnabled
    $workbook.Close($false)
    $excel.Quit()

    Write-Host "✅ Excel dashboard template created successfully!" -ForegroundColor Green
    Write-Host "📁 Location: $OutputPath" -ForegroundColor White

} catch {
    Write-Host "⚠️  Excel COM object not available. Created setup instructions instead." -ForegroundColor Yellow
    Write-Host "📁 Run: create_excel_dashboard.bat for manual setup" -ForegroundColor White
}

Write-Host ""
Write-Host "🎯 NEXT STEPS:" -ForegroundColor Cyan
Write-Host "1. Open the Excel file" -ForegroundColor White
Write-Host "2. Enable macros when prompted" -ForegroundColor White
Write-Host "3. Add VBA code from enhanced_excel_dashboard_macro.bas" -ForegroundColor White
Write-Host "4. Generate data: python master_trading_dashboard_csv.py" -ForegroundColor White
Write-Host "5. Import data: Alt+F8 → ImportTradingDashboardData → Run" -ForegroundColor White
Write-Host ""
Write-Host "📊 Your trading dashboard is ready!" -ForegroundColor Green
