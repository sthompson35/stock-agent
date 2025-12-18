# Automated Trading Dashboard Update Script
# This script generates fresh trading data and opens Excel dashboard

Write-Host "=== MASTER TRADING DASHBOARD UPDATE ===" -ForegroundColor Cyan
Write-Host "Generating fresh trading data..." -ForegroundColor Yellow

# Change to script directory
$scriptDir = Split-Path -Parent $MyInvocation.MyCommand.Path
Set-Location $scriptDir

# Activate virtual environment if it exists
if (Test-Path "venv\Scripts\activate.ps1") {
    Write-Host "Activating virtual environment..." -ForegroundColor Gray
    & "venv\Scripts\activate.ps1"
} elseif (Test-Path ".venv\Scripts\activate.ps1") {
    Write-Host "Activating virtual environment..." -ForegroundColor Gray
    & ".venv\Scripts\activate.ps1"
}

# Generate trading dashboard data
Write-Host "Running dashboard generator..." -ForegroundColor Green
python master_trading_dashboard_csv.py

if ($LASTEXITCODE -eq 0) {
    Write-Host "Dashboard data generated successfully!" -ForegroundColor Green

    # Check if CSV files were created
    $csvFolder = Join-Path $scriptDir "trading_dashboard_csv"
    if (Test-Path $csvFolder) {
        $csvFiles = Get-ChildItem $csvFolder -Filter "*.csv"
        Write-Host "Generated $($csvFiles.Count) data files:" -ForegroundColor Green
        $csvFiles | ForEach-Object { Write-Host "  - $($_.Name)" -ForegroundColor Gray }
    }

    # Open Excel dashboard if it exists
    $excelFile = Join-Path $scriptDir "trading_dashboard.xlsm"
    if (Test-Path $excelFile) {
        Write-Host "Opening Excel dashboard..." -ForegroundColor Green
        Start-Process $excelFile
        Write-Host "Excel dashboard opened. Use the macro to import data." -ForegroundColor Cyan
    } else {
        Write-Host "Excel dashboard file not found. Create it using EXCEL_DASHBOARD_SETUP.md" -ForegroundColor Yellow
    }

} else {
    Write-Host "Error generating dashboard data. Check Python script." -ForegroundColor Red
}

Write-Host "Press any key to continue..." -ForegroundColor Gray
$null = $host.UI.RawUI.ReadKey("NoEcho,IncludeKeyDown")
