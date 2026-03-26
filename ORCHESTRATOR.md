# Orchestrator - AI Employee Task Coordinator

## Purpose

The orchestrator is the central coordinator that monitors folders and triggers appropriate processing based on task status.

## What It Does

1. **Monitors Needs_Action Folder**
   - Detects new task files
   - Triggers Claude CLI to process them
   - Tracks processed files to avoid duplicates

2. **Monitors Approved Folder**
   - Detects approved tasks
   - Triggers MCP execution based on task type
   - Executes email, WhatsApp, or other actions

3. **Logging**
   - Logs every action to `Logs/orchestrator.log`
   - Timestamps all events
   - Tracks success/failure

## Usage

```bash
cd /mnt/d/Quarter-4/hackathon-0
python orchestrator.py
```

## How It Works

```
┌─────────────────────────────────────────────────┐
│           Orchestrator Main Loop                │
│                                                 │
│  Every 30 seconds:                              │
│  1. Check Needs_Action/ for new files          │
│  2. Trigger Claude CLI processing              │
│  3. Check Approved/ for new files              │
│  4. Trigger MCP execution                      │
│  5. Log all actions                            │
└─────────────────────────────────────────────────┘
```

## Folder Workflow

```
Needs_Action/
    ↓
[Claude CLI Processing]
    ↓
Needs_Approval/ (if approval required)
    ↓
[Human reviews and moves to Approved/]
    ↓
Approved/
    ↓
[MCP Execution]
    ↓
Done/
```

## Configuration

Edit these variables in the script:
- `CHECK_INTERVAL = 30` - How often to check folders (seconds)
- `NEEDS_ACTION_FOLDER` - Path to tasks folder
- `APPROVED_FOLDER` - Path to approved tasks folder
- `LOG_FILE` - Path to log file

## Claude CLI Integration

The orchestrator calls Claude CLI with:
```bash
claude "Process this task file: [path]. Read it, create a plan, and execute if appropriate."
```

Requires Claude CLI installed:
```bash
npm install -g @anthropic/claude-cli
```

## MCP Integration

Detects task type from metadata and triggers appropriate MCP:
- `type: email` → Triggers email-mcp
- `type: whatsapp` → Triggers browser-mcp

## Logging

All actions logged to `Logs/orchestrator.log`:
```
[2026-02-24 11:45:15] AI Employee Orchestrator Started
[2026-02-24 11:45:45] Found 2 new file(s) in Needs_Action
[2026-02-24 11:45:46] Triggering Claude CLI for: task_123.md
[2026-02-24 11:46:12] Claude CLI completed successfully for task_123.md
```

## Error Handling

- Timeouts: 5 minute timeout for Claude CLI calls
- Retries: Failed tasks retry on next cycle
- Graceful shutdown: Ctrl+C stops cleanly
- All errors logged with details

## Running in Background

Use screen or tmux for persistent operation:
```bash
screen -S orchestrator
python orchestrator.py
# Press Ctrl+A then D to detach
```

## Notes

- Runs continuously until stopped
- Prevents duplicate processing
- Modular design for easy extension
- Simple subprocess calls, no complex async
- All actions logged for audit trail
