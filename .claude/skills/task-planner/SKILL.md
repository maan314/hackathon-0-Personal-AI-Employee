# Task Planner Skill

**Purpose:** Analyze incoming tasks and create structured execution plans

## Usage

Call this skill to read tasks from Inbox, analyze them, and create detailed plans.

## How to Use

```bash
python scripts/task_planner.py
```

## Parameters

- `--once` - Process all pending files once and exit (default: False)
- `--log-file` - Path to log file (optional, default: Logs/action.log)

## Workflow

1. Scans AI_Employee_Vault/Inbox/ for new .md files
2. Reads and analyzes task content
3. Creates detailed Plan_<timestamp>.md in Needs_Action/
4. Moves processed file to Done/ using vault-file-manager
5. Logs all actions to Logs/action.log
6. Tracks processed files to ensure idempotency

## Plan Format

Each plan includes:
- Original Task (full content)
- Objective (clear goal statement)
- Step-by-Step Plan (numbered actionable steps)
- Priority (High/Medium/Low)
- Requires Human Approval? (Yes/No with reasoning)
- Suggested Output (expected deliverable)

## Output

```
[2026-02-24 10:40:15] Task Planner started
[2026-02-24 10:40:16] Found 2 new task(s) in Inbox
[2026-02-24 10:40:17] Processing: client_request.md
[2026-02-24 10:40:18] Created plan: Plan_2026-02-24T10-40-18Z.md
[2026-02-24 10:40:19] Moved client_request.md to Done
[2026-02-24 10:40:20] Completed processing 2 task(s)
```

## Integration

- **Vault Watcher:** Triggered automatically when new files appear
- **Cron Scheduler:** Can run on schedule with --once flag
- **Vault File Manager:** Uses move_task.py for file operations

## Notes

- Idempotent: Same file never processed twice
- Tracks processed files in memory during runtime
- Skips non-markdown files
- Creates all required directories automatically
- Graceful error handling with detailed logging
