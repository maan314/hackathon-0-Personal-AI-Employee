# Vault Watcher Skill

**Purpose:** Continuously monitor Inbox for new tasks and trigger AI processing

## Usage

Run this skill to start monitoring the Inbox folder for new markdown files.

## How to Use

```bash
python scripts/watch_inbox.py
```

## Parameters

- `--interval` - Check interval in seconds (optional, default: 15)
- `--log-file` - Path to log file (optional, default: Logs/action.log)

## Workflow

1. Monitors AI_Employee_Vault/Inbox/ every 15 seconds
2. Detects new .md files
3. Logs detection to Logs/action.log
4. Triggers AI processing workflow
5. Tracks processed files to avoid duplicates
6. Continues monitoring until stopped (Ctrl+C)

## Output

```
[2026-02-24 10:30:15] Vault Watcher started
[2026-02-24 10:30:30] New file detected: task_123.md
[2026-02-24 10:30:31] Processing task_123.md
[2026-02-24 10:30:35] Completed processing task_123.md
```

## Notes

- Runs continuously in foreground
- Lightweight polling mechanism
- Prevents duplicate processing
- Logs all activity with timestamps
- Graceful shutdown with Ctrl+C
