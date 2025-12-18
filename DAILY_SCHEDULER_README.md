# AUTOMATED DAILY STRATEGY SCHEDULER

## How to Schedule the Ultimate Profit Strategy to Run Daily

### Option 1: Windows Task Scheduler (Recommended)

1. **Open Task Scheduler:**
   - Press Win + R, type `taskschd.msc`, press Enter

2. **Create New Task:**
   - Click "Create Task..." in the right panel
   - Name: "Daily Profit Strategy"
   - Check "Run with highest privileges"

3. **Triggers Tab:**
   - Click "New..."
   - Begin the task: "On a schedule"
   - Settings: Weekly
   - Start: Tomorrow at 9:30 AM
   - Recur every: 1 weeks
   - Days: Monday, Tuesday, Wednesday, Thursday, Friday
   - Click OK

4. **Actions Tab:**
   - Click "New..."
   - Action: "Start a program"
   - Program/script: `powershell.exe`
   - Arguments: `-ExecutionPolicy Bypass -File "E:\stock-agent\run_daily_strategy.ps1"`
   - Start in: `E:\stock-agent`
   - Click OK

5. **Conditions Tab:**
   - Uncheck "Start the task only if the computer is on AC power" (if you want it to run on battery)
   - Check "Wake the computer to run this task" (if computer might be asleep)

6. **Settings Tab:**
   - Check "Run task as soon as possible after a scheduled start is missed"
   - Check "If the task fails, restart every: 5 minutes" (up to 3 times)

7. **Finish:**
   - Click OK and enter your password when prompted

### Option 2: Run Manually Tomorrow

Simply run this command tomorrow at 9:30 AM ET:
```bash
python daily_strategy_runner.py
```

Or use the batch file:
```bash
run_daily_strategy.bat
```

### Option 3: Keep Script Running (Advanced)

For continuous monitoring, run:
```bash
python daily_strategy_runner.py --schedule
```

This will run the strategy every weekday at 9:30 AM automatically.

## What Happens Each Day

- **9:30 AM ET**: Strategy scans for opportunities
- **Technical Analysis**: Checks trend, momentum, mean reversion signals
- **Risk Management**: Validates position sizes and portfolio risk
- **Trade Execution**: Places orders for high-confidence opportunities
- **Position Monitoring**: Checks existing positions for profit-taking/stops

## Monitoring

- Check `daily_strategy_log.txt` for execution history
- Run `python check_status.py` anytime for current status
- Run `python live_dashboard.py` for real-time monitoring

## Safety Features

- Only trades during market hours
- Maximum 2% position sizes
- 30% maximum portfolio risk
- Automatic stop losses at 3%
- No trading on weekends/holidays
