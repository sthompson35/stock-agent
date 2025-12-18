# Daily Strategy Runner PowerShell Script
# Schedule this to run every weekday at 9:30 AM ET

Write-Host "========================================" -ForegroundColor Green
Write-Host "Daily Profit Strategy Runner" -ForegroundColor Cyan
Write-Host "$(Get-Date)" -ForegroundColor White
Write-Host "========================================" -ForegroundColor Green

# Change to the stock-agent directory
Set-Location "E:\stock-agent"

# Activate virtual environment if it exists
if (Test-Path ".venv\Scripts\Activate.ps1") {
    & ".venv\Scripts\Activate.ps1"
}

# Run the strategy
python daily_strategy_runner.py

# Log completion
"Strategy completed at $(Get-Date)" | Out-File -FilePath "daily_strategy_log.txt" -Append

Write-Host "========================================" -ForegroundColor Green
Write-Host "Strategy execution completed" -ForegroundColor Green
Write-Host "========================================" -ForegroundColor Green

# Keep window open for user to see results
Start-Sleep -Seconds 10
