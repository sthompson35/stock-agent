# Windows Task Scheduler Setup for Trading Dashboard
# This script creates scheduled tasks to update the trading dashboard multiple times daily

# Check if running as administrator
if (-not ([Security.Principal.WindowsPrincipal][Security.Principal.WindowsIdentity]::GetCurrent()).IsInRole([Security.Principal.WindowsBuiltInRole]::Administrator)) {
    Write-Host "Please run this script as Administrator to create scheduled tasks." -ForegroundColor Red
    Write-Host "Right-click PowerShell and select 'Run as Administrator'" -ForegroundColor Yellow
    exit
}

# Configuration
$scriptPath = "$PSScriptRoot\update_dashboard.ps1"
$taskBaseName = "Trading Dashboard Update"

# Check if PowerShell script exists
if (-not (Test-Path $scriptPath)) {
    Write-Host "Error: PowerShell script not found at $scriptPath" -ForegroundColor Red
    Write-Host "Please ensure update_dashboard.ps1 exists in the same directory." -ForegroundColor Yellow
    exit
}

Write-Host "🚀 Setting up Windows Task Scheduler for Trading Dashboard..." -ForegroundColor Cyan
Write-Host "Script Path: $scriptPath" -ForegroundColor Gray
Write-Host ""

# Function to create a scheduled task
function New-DashboardTask {
    param (
        [string]$taskName,
        [string]$time,
        [string]$description
    )

    try {
        # Remove existing task if it exists
        $existingTask = Get-ScheduledTask -TaskName $taskName -ErrorAction SilentlyContinue
        if ($existingTask) {
            Write-Host "  Removing existing task '$taskName'..." -ForegroundColor Gray
            Unregister-ScheduledTask -TaskName $taskName -Confirm:$false
        }

        # Create new scheduled task
        $action = New-ScheduledTaskAction -Execute "powershell.exe" -Argument "-ExecutionPolicy Bypass -File `"$scriptPath`""
        $trigger = New-ScheduledTaskTrigger -Daily -At $time
        $settings = New-ScheduledTaskSettingsSet -AllowStartIfOnBatteries -DontStopIfGoingOnBatteries -StartWhenAvailable -RunOnlyIfNetworkAvailable
        $principal = New-ScheduledTaskPrincipal -UserId $env:USERNAME -LogonType InteractiveToken

        Register-ScheduledTask -TaskName $taskName -Action $action -Trigger $trigger -Settings $settings -Principal $principal -Description $description

        Write-Host "  ✅ $taskName created ($time)" -ForegroundColor Green
        return $true
    } catch {
        Write-Host "  ❌ Failed to create $taskName : $($_.Exception.Message)" -ForegroundColor Red
        return $false
    }
}

# Create multiple dashboard update tasks
$tasks = @(
    @{
        Name = "$taskBaseName - Early Morning"
        Time = "06:00AM"
        Description = "Early morning dashboard update for pre-market preparation"
    },
    @{
        Name = "$taskBaseName - Pre-Market"
        Time = "08:00AM"
        Description = "Pre-market dashboard update at 8:00 AM"
    },
    @{
        Name = "$taskBaseName - Mid-Morning"
        Time = "10:00AM"
        Description = "Mid-morning dashboard update during market hours"
    },
    @{
        Name = "$taskBaseName - Mid-Day"
        Time = "12:00PM"
        Description = "Mid-day dashboard update at noon"
    },
    @{
        Name = "$taskBaseName - Afternoon"
        Time = "02:00PM"
        Description = "Afternoon dashboard update"
    },
    @{
        Name = "$taskBaseName - After-Hours"
        Time = "04:00PM"
        Description = "After-hours dashboard update at 4:00 PM"
    }
)

$createdCount = 0
$totalTasks = $tasks.Count

Write-Host "Creating $totalTasks scheduled tasks..." -ForegroundColor Cyan
Write-Host ""

foreach ($task in $tasks) {
    if (New-DashboardTask -taskName $task.Name -time $task.Time -description $task.Description) {
        $createdCount++
    }
}

Write-Host ""
if ($createdCount -eq $totalTasks) {
    Write-Host "🎉 ALL TASKS CREATED SUCCESSFULLY!" -ForegroundColor Green
} else {
    Write-Host "⚠️  $createdCount of $totalTasks tasks created successfully." -ForegroundColor Yellow
}

Write-Host ""
Write-Host "📅 Your trading dashboard will update automatically:" -ForegroundColor Cyan
Write-Host "  • 6:00 AM - Early morning (pre-market prep)" -ForegroundColor White
Write-Host "  • 8:00 AM - Pre-market" -ForegroundColor White
Write-Host "  • 10:00 AM - Mid-morning" -ForegroundColor White
Write-Host "  • 12:00 PM - Mid-day" -ForegroundColor White
Write-Host "  • 2:00 PM - Afternoon" -ForegroundColor White
Write-Host "  • 4:00 PM - After-hours" -ForegroundColor White
Write-Host ""
Write-Host "🔧 Management:" -ForegroundColor Yellow
Write-Host "  • Open Task Scheduler: taskschd.msc" -ForegroundColor White
Write-Host "  • Navigate to: Task Scheduler Library" -ForegroundColor White
Write-Host "  • Find tasks starting with '$taskBaseName'" -ForegroundColor White
Write-Host ""
Write-Host "🧪 Testing:" -ForegroundColor Yellow
Write-Host "  • Manual test: .\update_dashboard.ps1" -ForegroundColor White
Write-Host "  • Force run: Right-click task → Run" -ForegroundColor White
Write-Host ""
Write-Host "📊 Your Excel dashboard will stay current with real-time trading data!" -ForegroundColor Green
Write-Host ""
Write-Host "💡 Pro Tips:" -ForegroundColor Cyan
Write-Host "  • Tasks only run if computer is awake" -ForegroundColor White
Write-Host "  • Check logs in Event Viewer if tasks fail" -ForegroundColor White
Write-Host "  • Tasks require network connection for data updates" -ForegroundColor White

# Pause to show results
Read-Host "Press Enter to exit"
