# Schedule Morning Preparation Script
# Automatically run morning prep before market open

$pythonPath = "E:\stock-agent\.venv\Scripts\python.exe"
$scriptPath = "E:\stock-agent\auto_morning_prep.py"
$workingDir = "E:\stock-agent"

# Task details
$taskName = "StockBot-MorningPrep"
$taskDescription = "Run stock bot morning preparation before market open"

# Schedule: Monday-Friday at 8:30 AM ET (before 9:30 AM market open)
$trigger = New-ScheduledTaskTrigger -Weekly -DaysOfWeek Monday,Tuesday,Wednesday,Thursday,Friday -At 8:30AM

# Action: Run Python script
$action = New-ScheduledTaskAction -Execute $pythonPath -Argument $scriptPath -WorkingDirectory $workingDir

# Settings
$settings = New-ScheduledTaskSettingsSet -AllowStartIfOnBatteries -DontStopIfGoingOnBatteries -StartWhenAvailable

# Register the task
Write-Host "Creating scheduled task: $taskName" -ForegroundColor Cyan
Write-Host "Schedule: Monday-Friday at 8:30 AM ET" -ForegroundColor Cyan
Write-Host "Script: $scriptPath" -ForegroundColor Cyan

try {
    # Remove existing task if it exists
    Unregister-ScheduledTask -TaskName $taskName -Confirm:$false -ErrorAction SilentlyContinue

    # Create new task
    Register-ScheduledTask -TaskName $taskName -Trigger $trigger -Action $action -Settings $settings -Description $taskDescription

    Write-Host "`n✅ Scheduled task created successfully!" -ForegroundColor Green
    Write-Host "`nTask Details:" -ForegroundColor Yellow
    Write-Host "  Name: $taskName"
    Write-Host "  Schedule: Monday-Friday at 8:30 AM"
    Write-Host "  Script: $scriptPath"
    Write-Host "`nThe morning preparation will run automatically before market open." -ForegroundColor Green
    Write-Host "To view task: taskschd.msc" -ForegroundColor Cyan
    Write-Host "To run manually now: Run-ScheduledTask -TaskName '$taskName'" -ForegroundColor Cyan

} catch {
    Write-Host "`n❌ Failed to create scheduled task" -ForegroundColor Red
    Write-Host "Error: $_" -ForegroundColor Red
    Write-Host "`nNote: Run PowerShell as Administrator to create scheduled tasks" -ForegroundColor Yellow
}
