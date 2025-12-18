# Create Excel Dashboard with VBA Macro - Live Copy Generator
# This script creates a ready-to-use Excel dashboard file with embedded VBA macros

param(
    [string]$OutputPath = "$PSScriptRoot\trading_dashboard.xlsm"
)

Write-Host "🚀 Creating Live Excel Trading Dashboard..." -ForegroundColor Cyan
Write-Host "Output: $OutputPath" -ForegroundColor Gray
Write-Host ""

# Check if Excel is available
try {
    $excel = New-Object -ComObject Excel.Application
    $excel.Visible = $false
    $excel.DisplayAlerts = $false
} catch {
    Write-Host "❌ Excel is not available on this system." -ForegroundColor Red
    Write-Host "Please install Microsoft Excel to create the dashboard." -ForegroundColor Yellow
    exit
}

# Main processing block
try {
    # Create new workbook
    $workbook = $excel.Workbooks.Add()

    # Add VBA module with the enhanced macro
    $vbProject = $workbook.VBProject
    $vbComponent = $vbProject.VBComponents.Add(1) # vbext_ct_StdModule
    $vbComponent.Name = "TradingDashboardMacros"

    # Read the VBA macro content
    $vbaPath = Join-Path $PSScriptRoot "enhanced_excel_dashboard_macro.bas"
    if (Test-Path $vbaPath) {
        $vbaCode = Get-Content $vbaPath -Raw
        $vbComponent.CodeModule.AddFromString($vbaCode)
        Write-Host "✅ VBA macro added successfully" -ForegroundColor Green
    } else {
        Write-Host "⚠️  VBA macro file not found. Using basic import functionality." -ForegroundColor Yellow

        # Add basic VBA code if enhanced version not found
        $basicVBA = @'
Sub ImportTradingDashboardData()
    MsgBox "Please copy the VBA code from enhanced_excel_dashboard_macro.bas", vbInformation
End Sub
'@
        $vbComponent.CodeModule.AddFromString($basicVBA)
    }

    # Create Instructions sheet
    $instructionsSheet = $workbook.Sheets.Add()
    $instructionsSheet.Name = "Instructions"

    $instructionsSheet.Range("A1").Value = "TRADING DASHBOARD SETUP INSTRUCTIONS"
    $instructionsSheet.Range("A1").Font.Size = 16
    $instructionsSheet.Range("A1").Font.Bold = $true

    $instructionsSheet.Range("A3").Value = "1. Generate Data:"
    $instructionsSheet.Range("B3").Value = "Run: python master_trading_dashboard_csv.py"

    $instructionsSheet.Range("A4").Value = "2. Import Data:"
    $instructionsSheet.Range("B4").Value = "Click: Alt+F8 → ImportTradingDashboardData → Run"

    $instructionsSheet.Range("A5").Value = "3. Schedule Updates:"
    $instructionsSheet.Range("B5").Value = "Run: .\setup_dashboard_scheduler.ps1"

    $instructionsSheet.Range("A7").Value = "FEATURES:"
    $instructionsSheet.Range("A7").Font.Bold = $true

    $features = @(
        "• Real-time Portfolio Tracking",
        "• Technical Analysis (RSI, MACD, Bollinger)",
        "• P&L Analytics & Risk Metrics",
        "• Market Data & News Sentiment",
        "• Options & Crypto Data",
        "• Automated Updates",
        "• PDF Export Capability"
    )

    for ($i = 0; $i -lt $features.Count; $i++) {
        $row = $i + 8
        $instructionsSheet.Range("A$row").Value = $features[$i]
    }

    # Auto-fit columns
    $instructionsSheet.Columns.AutoFit()

    # Create Dashboard sheet placeholder
    $dashboardSheet = $workbook.Sheets.Add()
    $dashboardSheet.Name = "Dashboard"

    $dashboardSheet.Range("A1").Value = "MASTER TRADING DASHBOARD"
    $dashboardSheet.Range("A1").Font.Size = 18
    $dashboardSheet.Range("A1").Font.Bold = $true

    $dashboardSheet.Range("A3").Value = "Click 'Import Data' macro to load your trading data!"
    $dashboardSheet.Range("A3").Font.Size = 12
    $dashboardSheet.Range("A3").Font.Color = 255 # Red

    # Save as macro-enabled workbook
    $workbook.SaveAs($OutputPath, 52) # xlOpenXMLWorkbookMacroEnabled

    Write-Host "✅ Excel dashboard created successfully!" -ForegroundColor Green
    Write-Host "📁 Location: $OutputPath" -ForegroundColor White
    Write-Host ""

    # Close workbook
    $workbook.Close($false)

} catch {
    Write-Host "❌ Error creating Excel dashboard: $($_.Exception.Message)" -ForegroundColor Red
} finally {
    # Clean up
    $excel.Quit()
    [System.Runtime.Interopservices.Marshal]::ReleaseComObject($excel) | Out-Null
    [System.GC]::Collect()
    [System.GC]::WaitForPendingFinalizers()
}

Write-Host ""
Write-Host "🎯 NEXT STEPS:" -ForegroundColor Cyan
Write-Host "1. Open: $OutputPath" -ForegroundColor White
Write-Host "2. Enable macros when prompted" -ForegroundColor White
Write-Host "3. Generate data: python master_trading_dashboard_csv.py" -ForegroundColor White
Write-Host "4. Import data: Alt+F8 → ImportTradingDashboardData → Run" -ForegroundColor White
Write-Host ""
Write-Host "📊 Your live trading dashboard is ready!" -ForegroundColor Green
