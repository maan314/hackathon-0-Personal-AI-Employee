# Scripts Folder

Production-ready scripts for AI Employee automation.

## Scripts

### 1. run_ai_employee.py
Main task processor that handles tasks from Needs_Action folder.

**Usage:**
```bash
# Run once and exit
python scripts/run_ai_employee.py --once

# Run continuously (checks every 60 seconds)
python scripts/run_ai_employee.py

# Custom interval
python scripts/run_ai_employee.py --interval 30
```

**What it does:**
- Scans Needs_Action folder for pending tasks
- Processes each task (marks as completed)
- Moves completed tasks to Done folder
- Logs all activity to Logs/ai_employee.log

### 2. watch_inbox.py
Monitors Inbox folder for new markdown files and creates action items.

**Usage:**
```bash
# Default (15 second interval)
python scripts/watch_inbox.py

# Custom interval
python scripts/watch_inbox.py --interval 20

# Custom log file
python scripts/watch_inbox.py --log-file Logs/custom.log
```

**What it does:**
- Monitors AI_Employee_Vault/Inbox/ for new .md files
- Creates action items in Needs_Action folder
- Prevents duplicate processing
- Logs all activity to Logs/action.log

### 3. setup_cron.sh
Automated setup for cron job scheduling.

**Usage:**
```bash
# Run the setup script
bash scripts/setup_cron.sh
```

**What it does:**
- Configures cron job to run AI Employee every 5 minutes
- Creates automated task processing
- Logs output to Logs/cron.log
- Checks for existing cron jobs before installing

**Cron management:**
```bash
# View current crontab
crontab -l

# Remove crontab
crontab -r

# View cron logs
tail -f Logs/cron.log
```

## Recommended Setup

### Option 1: Automated (Cron)
Best for hands-off operation:
```bash
bash scripts/setup_cron.sh
```

### Option 2: Manual Watcher
Best for development/testing:
```bash
# Terminal 1: Watch for new files
python scripts/watch_inbox.py

# Terminal 2: Process tasks
python scripts/run_ai_employee.py
```

### Option 3: One-time Execution
Best for manual control:
```bash
python scripts/run_ai_employee.py --once
```

## Logs

All scripts write to the Logs/ folder:
- `Logs/ai_employee.log` - Task processing logs
- `Logs/action.log` - Inbox watcher logs
- `Logs/cron.log` - Cron job execution logs

## Requirements

- Python 3.10+
- No external dependencies (pure Python)
- Linux/macOS for cron setup
- WSL supported

## Notes

- All scripts are production-ready with error handling
- Scripts create required directories automatically
- Graceful shutdown with Ctrl+C
- All paths are relative to project root
