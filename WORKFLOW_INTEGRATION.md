# Strict Workflow System - Integration Guide

## Overview
This system enforces a strict workflow pipeline to prevent duplicate processing and ensure verification.

## Workflow Pipeline
```
Inbox → Needs_Approval → Needs_Action → Approved → Done
                ↓
              Errors (if validation/execution fails)
```

## Key Components

### 1. Task Tracker (`task_tracker.json`)
- Tracks all TASK_IDs
- Prevents duplicate processing
- Records state transitions

### 2. Workflow Manager (`workflow_manager.py`)
- TaskTracker class for ID management
- State validation
- File movement with state tracking

### 3. Platform Verifier (`platform_verifier.py`)
- Verifies posts are actually published
- Captures post URLs
- Returns success/failure with error messages

### 4. Strict Orchestrator (`strict_orchestrator.py`)
- Main workflow controller
- Processes each stage in order
- Enforces all rules

## Loop Prevention

### Method 1: TASK_ID Check
- Every file gets unique TASK_ID
- Before processing, check if TASK_ID exists in logs
- If exists → SKIP

### Method 2: File Status Check
- Completed files get `STATUS: COMPLETED` added
- Before processing, check for this marker
- If found → SKIP

### Method 3: Tracker Database
- `task_tracker.json` maintains processed tasks
- Checked before any processing

## Verification Requirements

### Facebook
- After clicking Post, wait for dialog to close
- Search for post in feed (first 5 posts)
- Extract post URL
- If not found → FAILED
- Retry max 2 times

### Twitter
- Check if textarea is empty after posting
- Search for tweet in timeline
- Extract tweet URL
- If not found → FAILED

### LinkedIn
- Check if editor closed
- Search for post in feed
- Extract post URL
- If not found → FAILED

### Instagram
- Check if create dialog closed
- Verify at feed URL
- If not → FAILED

## Log Files

### Task Logs (`/Logs/{TASK_ID}.md`)
```markdown
# Task Log: TASK_20260326_abc123

## Task Information
- Task ID: TASK_20260326_abc123
- Platform: facebook
- Status: SUCCESS
- Timestamp: 2026-03-26T10:40:00Z

## Result
- Post URL: https://facebook.com/posts/123456
- Completed At: 2026-03-26T10:40:00Z

## Workflow
Inbox → Needs_Approval → Needs_Action → Approved → Done
```

## Integration with master_watcher.py

The orchestrator handles workflow stages 1-2 and 4:
1. Inbox → Needs_Approval (assign TASK_ID, check duplicates)
2. Needs_Approval → Needs_Action (validate format)
4. Approved → Done (mark completed)

Stage 3 (Needs_Action execution) uses existing master_watcher.py functions but adds:
- Mandatory verification after posting
- Post URL capture
- Retry logic (max 2 times)
- Move to Errors on failure

## Running the System

### Option 1: Orchestrator Only (Workflow Management)
```bash
python core/strict_orchestrator.py
```
This handles file movement and validation but doesn't execute posts.

### Option 2: Integrated System (Full Automation)
Modify master_watcher.py to:
1. Import workflow_manager and platform_verifier
2. Use TaskTracker for duplicate prevention
3. Use verify_post_by_platform after each post
4. Follow strict folder pipeline

## Error Handling

### Validation Errors
- Missing required fields → /Errors/
- Invalid platform → /Errors/
- Malformed file → /Errors/

### Execution Errors
- Post failed after 2 retries → /Errors/
- Verification failed → /Errors/
- Platform unavailable → /Errors/

## State Transitions

Valid transitions only:
- inbox → needs_approval OR errors
- needs_approval → needs_action OR errors
- needs_action → approved OR errors
- approved → done
- errors → (terminal)
- done → (terminal)

Invalid transitions are rejected by TaskTracker.

## Next Steps

To fully integrate:
1. Modify master_watcher.py to import workflow modules
2. Add TASK_ID generation at file intake
3. Add duplicate check before processing
4. Add verification after each platform post
5. Use move_file_with_state for all file movements
6. Create log files with create_task_log_file
7. Mark files completed with mark_file_completed
