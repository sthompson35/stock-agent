# Windows Task Scheduler Setup for Daily Profit Strategy
# This script creates a scheduled task to run the strategy every weekday at 9:30 AM ET

$taskName = "Daily Profit Strategy"
$scriptPath = "E:\stock-agent\run_daily_strategy.ps1"
$workingDirectory = "E:\stock-agent"

# Check if task already exists
$existingTask = Get-ScheduledTask -TaskName $taskName -ErrorAction SilentlyContinue
if ($existingTask) {
    Write-Host "Task '$taskName' already exists. Removing it first..." -ForegroundColor Yellow
    Unregister-ScheduledTask -TaskName $taskName -Confirm:$false
}

# Create new scheduled task
$action = New-ScheduledTaskAction -Execute "powershell.exe" -Argument "-ExecutionPolicy Bypass -File `"$scriptPath`"" -WorkingDirectory $workingDirectory

# Set trigger for weekdays at 9:30 AM
$trigger = New-ScheduledTaskTrigger -Weekly -WeeksInterval 1 -DaysOfWeek Monday,Tuesday,Wednesday,Thursday,Friday -At "9:30AM"

# Set task settings
$settings = New-ScheduledTaskSettingsSet -AllowStartIfOnBatteries -DontStopIfGoingOnBatteries -StartWhenAvailable -RunOnlyIfNetworkAvailable -WakeToRun

# Create the task (without specifying principal to use defaults)
Register-ScheduledTask -TaskName $taskName -Action $action -Trigger $trigger -Settings $settings -Description "Runs the Ultimate Profit Strategy every weekday at 9:30 AM ET"

Write-Host "Scheduled task '$taskName' created successfully!" -ForegroundColor Green
Write-Host "Task will run every weekday (Mon-Fri) at 9:30 AM ET" -ForegroundColor Cyan
Write-Host "Script location: $scriptPath" -ForegroundColor White
Write-Host "Working directory: $workingDirectory" -ForegroundColor White
Write-Host "" -ForegroundColor White
Write-Host "To verify the task:" -ForegroundColor Yellow
Write-Host "1. Open Task Scheduler (taskschd.msc)" -ForegroundColor White
Write-Host "2. Look for `"$taskName`" in Task Scheduler Library" -ForegroundColor White
Write-Host "3. Check the task properties and triggers" -ForegroundColor White
Write-Host "" -ForegroundColor White
Write-Host "To test the task manually:" -ForegroundColor Yellow
Write-Host "Right-click the task -> Run" -ForegroundColor White
