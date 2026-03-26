#!/usr/bin/env python3
"""
STRICT WORKFLOW ORCHESTRATOR
Enforces mandatory pipeline: Inbox → Needs_Approval → Needs_Action → Approved → Done
NO SHORTCUTS. NO DUPLICATE PROCESSING. FULL VERIFICATION.
"""

import os
import sys
import json
import time
import shutil
import hashlib
import re
from datetime import datetime, timezone
from pathlib import Path

# Import workflow modules
sys.path.insert(0, os.path.dirname(__file__))
from workflow_manager import TaskTracker, create_task_log, validate_file_format, move_file_with_state
from platform_verifier import verify_post_by_platform

# Folders
INBOX_FOLDER = "AI_Employee_Vault/Inbox"
NEEDS_APPROVAL_FOLDER = "AI_Employee_Vault/Needs_Approval"
NEEDS_ACTION_FOLDER = "AI_Employee_Vault/Needs_Action"
APPROVED_FOLDER = "AI_Employee_Vault/Approved"
DONE_FOLDER = "AI_Employee_Vault/Done"
ERRORS_FOLDER = "AI_Employee_Vault/Errors"
LOGS_FOLDER = "Logs"

# Initialize tracker
tracker = TaskTracker()


def log_message(message, level="INFO"):
    """Simple logging"""
    timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    print(f"[{timestamp}] [{level}] {message}")


def generate_task_id_from_file(filepath):
    """Generate unique TASK_ID from file content"""
    try:
        with open(filepath, 'r', encoding='utf-8') as f:
            content = f.read()

        # Check if file already has TASK_ID
        task_id_match = re.search(r'TASK_ID:\s*(.+)', content)
        if task_id_match:
            return task_id_match.group(1).strip(), content

        # Generate new TASK_ID
        content_hash = hashlib.md5(content.encode()).hexdigest()[:8]
        timestamp = datetime.now(timezone.utc).strftime("%Y%m%d_%H%M%S")
        task_id = f"TASK_{timestamp}_{content_hash}"

        # Add TASK_ID to file content
        new_content = f"TASK_ID: {task_id}\n{content}"

        with open(filepath, 'w', encoding='utf-8') as f:
            f.write(new_content)

        return task_id, new_content

    except Exception as e:
        log_message(f"Error generating TASK_ID: {e}", "ERROR")
        return None, None


def check_if_already_processed(task_id):
    """Check if TASK_ID already processed"""
    # Check tracker
    if tracker.is_processed(task_id):
        return True

    # Check if log file exists
    log_file = os.path.join(LOGS_FOLDER, f"{task_id}.md")
    if os.path.exists(log_file):
        return True

    return False


def check_file_status(filepath):
    """Check if file has STATUS: COMPLETED"""
    try:
        with open(filepath, 'r', encoding='utf-8') as f:
            content = f.read()

        if "STATUS: COMPLETED" in content:
            return True

        return False
    except:
        return False


def mark_file_completed(filepath):
    """Add STATUS: COMPLETED to file"""
    try:
        with open(filepath, 'r', encoding='utf-8') as f:
            content = f.read()

        if "STATUS: COMPLETED" not in content:
            content = f"STATUS: COMPLETED\n{content}"
            with open(filepath, 'w', encoding='utf-8') as f:
                f.write(content)

        return True
    except Exception as e:
        log_message(f"Error marking file completed: {e}", "ERROR")
        return False


def create_task_log_file(task_id, platform, status, post_url=None, error=None):
    """Create detailed log file in /Logs/{TASK_ID}.md"""
    os.makedirs(LOGS_FOLDER, exist_ok=True)

    log_file = os.path.join(LOGS_FOLDER, f"{task_id}.md")

    log_content = f"""# Task Log: {task_id}

## Task Information
- **Task ID**: {task_id}
- **Platform**: {platform}
- **Status**: {status}
- **Timestamp**: {datetime.now(timezone.utc).isoformat()}

## Result
"""

    if status == "SUCCESS":
        log_content += f"- **Post URL**: {post_url or 'N/A'}\n"
        log_content += f"- **Completed At**: {datetime.now(timezone.utc).isoformat()}\n"
    else:
        log_content += f"- **Error**: {error or 'Unknown error'}\n"
        log_content += f"- **Failed At**: {datetime.now(timezone.utc).isoformat()}\n"

    log_content += f"\n## Workflow\n"
    log_content += f"Inbox → Needs_Approval → Needs_Action → Approved → Done\n"

    with open(log_file, 'w', encoding='utf-8') as f:
        f.write(log_content)

    log_message(f"Created log file: {log_file}", "INFO")
    return log_file


def process_inbox():
    """
    STEP 1: Process files from Inbox
    - Assign TASK_ID
    - Check if already processed
    - Move to Needs_Approval
    """
    log_message("=" * 70, "INFO")
    log_message("STEP 1: Processing Inbox", "INFO")
    log_message("=" * 70, "INFO")

    if not os.path.exists(INBOX_FOLDER):
        log_message("Inbox folder not found", "WARNING")
        return

    files = [f for f in os.listdir(INBOX_FOLDER) if f.endswith('.txt')]

    if not files:
        log_message("No files in Inbox", "INFO")
        return

    for filename in files:
        filepath = os.path.join(INBOX_FOLDER, filename)

        log_message(f"\n📄 Processing: {filename}", "INFO")

        # Generate TASK_ID
        task_id, content = generate_task_id_from_file(filepath)

        if not task_id:
            log_message(f"Failed to generate TASK_ID for {filename}", "ERROR")
            move_file_with_state(filename, INBOX_FOLDER, ERRORS_FOLDER)
            continue

        log_message(f"   TASK_ID: {task_id}", "INFO")

        # Check if already processed
        if check_if_already_processed(task_id):
            log_message(f"   ⚠ TASK_ID already processed - SKIPPING", "WARNING")
            continue

        # Check file status
        if check_file_status(filepath):
            log_message(f"   ⚠ File marked as COMPLETED - SKIPPING", "WARNING")
            continue

        # Register task
        tracker.register_task(task_id, filename, "inbox")

        # Move to Needs_Approval
        try:
            move_file_with_state(filename, INBOX_FOLDER, NEEDS_APPROVAL_FOLDER, task_id)
            tracker.update_state(task_id, "needs_approval")
            log_message(f"   ✓ Moved to Needs_Approval", "SUCCESS")
        except Exception as e:
            log_message(f"   ✗ Failed to move: {e}", "ERROR")


def process_needs_approval():
    """
    STEP 2: Validate files in Needs_Approval
    - Validate format
    - Validate PLATFORM
    - Validate required fields
    - Move to Needs_Action or Errors
    """
    log_message("=" * 70, "INFO")
    log_message("STEP 2: Validating Needs_Approval", "INFO")
    log_message("=" * 70, "INFO")

    if not os.path.exists(NEEDS_APPROVAL_FOLDER):
        log_message("Needs_Approval folder not found", "WARNING")
        return

    files = [f for f in os.listdir(NEEDS_APPROVAL_FOLDER) if f.endswith('.txt')]

    if not files:
        log_message("No files in Needs_Approval", "INFO")
        return

    for filename in files:
        filepath = os.path.join(NEEDS_APPROVAL_FOLDER, filename)

        log_message(f"\n📄 Validating: {filename}", "INFO")

        # Get TASK_ID
        with open(filepath, 'r', encoding='utf-8') as f:
            content = f.read()

        task_id_match = re.search(r'TASK_ID:\s*(.+)', content)
        if not task_id_match:
            log_message(f"   ✗ No TASK_ID found", "ERROR")
            move_file_with_state(filename, NEEDS_APPROVAL_FOLDER, ERRORS_FOLDER)
            continue

        task_id = task_id_match.group(1).strip()
        log_message(f"   TASK_ID: {task_id}", "INFO")

        # Validate format
        is_valid, error_msg = validate_file_format(filepath)

        if not is_valid:
            log_message(f"   ✗ Validation failed: {error_msg}", "ERROR")
            move_file_with_state(filename, NEEDS_APPROVAL_FOLDER, ERRORS_FOLDER, task_id)
            tracker.update_state(task_id, "errors", {"error": error_msg})
            create_task_log_file(task_id, "unknown", "FAILED", error=error_msg)
            continue

        # Move to Needs_Action
        try:
            move_file_with_state(filename, NEEDS_APPROVAL_FOLDER, NEEDS_ACTION_FOLDER, task_id)
            tracker.update_state(task_id, "needs_action")
            log_message(f"   ✓ Validation passed - Moved to Needs_Action", "SUCCESS")
        except Exception as e:
            log_message(f"   ✗ Failed to move: {e}", "ERROR")


def process_needs_action():
    """
    STEP 3: Execute tasks in Needs_Action
    - Generate image if needed
    - Post to platform
    - VERIFY post success
    - Move to Approved or Errors
    """
    log_message("=" * 70, "INFO")
    log_message("STEP 3: Executing Needs_Action", "INFO")
    log_message("=" * 70, "INFO")

    if not os.path.exists(NEEDS_ACTION_FOLDER):
        log_message("Needs_Action folder not found", "WARNING")
        return

    files = [f for f in os.listdir(NEEDS_ACTION_FOLDER) if f.endswith('.txt')]

    if not files:
        log_message("No files in Needs_Action", "INFO")
        return

    log_message(f"Found {len(files)} files to execute", "INFO")
    log_message("NOTE: Actual execution requires master_watcher.py integration", "WARNING")
    log_message("This orchestrator enforces workflow - execution happens in master_watcher", "INFO")


def process_approved():
    """
    STEP 4: Move approved tasks to Done
    - Mark file as COMPLETED
    - Move to Done
    """
    log_message("=" * 70, "INFO")
    log_message("STEP 4: Finalizing Approved", "INFO")
    log_message("=" * 70, "INFO")

    if not os.path.exists(APPROVED_FOLDER):
        log_message("Approved folder not found", "WARNING")
        return

    files = [f for f in os.listdir(APPROVED_FOLDER) if f.endswith('.txt')]

    if not files:
        log_message("No files in Approved", "INFO")
        return

    for filename in files:
        filepath = os.path.join(APPROVED_FOLDER, filename)

        log_message(f"\n📄 Finalizing: {filename}", "INFO")

        # Get TASK_ID
        with open(filepath, 'r', encoding='utf-8') as f:
            content = f.read()

        task_id_match = re.search(r'TASK_ID:\s*(.+)', content)
        if not task_id_match:
            log_message(f"   ✗ No TASK_ID found", "ERROR")
            continue

        task_id = task_id_match.group(1).strip()

        # Mark as completed
        mark_file_completed(filepath)

        # Move to Done
        try:
            move_file_with_state(filename, APPROVED_FOLDER, DONE_FOLDER, task_id)
            tracker.update_state(task_id, "done")
            log_message(f"   ✓ Moved to Done", "SUCCESS")
        except Exception as e:
            log_message(f"   ✗ Failed to move: {e}", "ERROR")


def run_workflow_cycle():
    """Run one complete workflow cycle"""
    log_message("\n" + "=" * 70, "INFO")
    log_message("🚀 STARTING WORKFLOW CYCLE", "INFO")
    log_message("=" * 70, "INFO")

    # Process each stage in order
    process_inbox()
    time.sleep(2)

    process_needs_approval()
    time.sleep(2)

    process_needs_action()
    time.sleep(2)

    process_approved()

    log_message("\n" + "=" * 70, "INFO")
    log_message("✓ WORKFLOW CYCLE COMPLETE", "INFO")
    log_message("=" * 70, "INFO")


if __name__ == "__main__":
    log_message("STRICT WORKFLOW ORCHESTRATOR STARTED", "INFO")
    log_message("Enforcing: Inbox → Needs_Approval → Needs_Action → Approved → Done", "INFO")

    try:
        while True:
            run_workflow_cycle()
            log_message("\nWaiting 30 seconds before next cycle...", "INFO")
            time.sleep(30)
    except KeyboardInterrupt:
        log_message("\nOrchestrator stopped by user", "INFO")
