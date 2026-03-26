#!/usr/bin/env python3
"""
Orchestrator - AI Employee Task Coordinator
Monitors folders and triggers appropriate processing
"""

import os
import time
import subprocess
from datetime import datetime
from pathlib import Path


# Configuration
NEEDS_ACTION_FOLDER = "AI_Employee_Vault/Needs_Action"
APPROVED_FOLDER = "AI_Employee_Vault/Approved"
LOG_FILE = "Logs/orchestrator.log"
CHECK_INTERVAL = 10  # Check every 10 seconds
UNIFIED_EXECUTOR = "scripts/unified_linkedin_executor.py"

# Track processed files
processed_files = set()


def get_timestamp():
    """Get current timestamp in readable format"""
    return datetime.utcnow().strftime("%Y-%m-%d %H:%M:%S")


def log(message):
    """
    Write log message to file and console

    Args:
        message: Message to log
    """
    timestamp = get_timestamp()
    log_entry = f"[{timestamp}] {message}"

    # Print to console
    print(log_entry)

    # Write to log file
    try:
        os.makedirs(os.path.dirname(LOG_FILE), exist_ok=True)
        with open(LOG_FILE, 'a', encoding='utf-8') as f:
            f.write(log_entry + '\n')
    except Exception as e:
        print(f"Warning: Failed to write log: {e}")


def get_files_in_folder(folder_path, extensions=['.txt', '.md']):
    """
    Get all files with specified extensions in a folder

    Args:
        folder_path: Path to folder
        extensions: List of file extensions to include

    Returns:
        List of filenames
    """
    try:
        if not os.path.exists(folder_path):
            os.makedirs(folder_path, exist_ok=True)
            return []

        files = []
        for item in os.listdir(folder_path):
            if any(item.endswith(ext) for ext in extensions):
                full_path = os.path.join(folder_path, item)
                if os.path.isfile(full_path):
                    # Skip metadata files
                    if not item.startswith('metadata_'):
                        files.append(item)
        return files

    except Exception as e:
        log(f"Error scanning {folder_path}: {e}")
        return []


def check_for_linkedin_tasks():
    """
    Check if there are LinkedIn tasks to process

    Returns:
        bool: True if LinkedIn tasks found
    """
    try:
        # Check Needs_Action for task files
        needs_action_files = get_files_in_folder(NEEDS_ACTION_FOLDER, ['.txt'])

        # Check Approved for linkedin_content files
        approved_files = get_files_in_folder(APPROVED_FOLDER, ['.txt'])
        linkedin_approved = [f for f in approved_files if f.startswith('linkedin_content_')]

        total_tasks = len(needs_action_files) + len(linkedin_approved)

        if total_tasks > 0:
            log(f"Found {total_tasks} LinkedIn task(s) to process")
            return True

        return False

    except Exception as e:
        log(f"Error checking for LinkedIn tasks: {e}")
        return False


def trigger_unified_executor():
    """
    Trigger the unified LinkedIn executor

    Returns:
        bool: True if successful
    """
    try:
        log("Triggering Unified LinkedIn Executor")

        # Check if executor exists
        if not os.path.exists(UNIFIED_EXECUTOR):
            log(f"Error: Executor not found at {UNIFIED_EXECUTOR}")
            return False

        # Run the executor
        result = subprocess.run(
            ['python', UNIFIED_EXECUTOR],
            capture_output=True,
            text=True,
            timeout=600  # 10 minute timeout
        )

        if result.returncode == 0:
            log("Unified executor completed successfully")
            log(f"Output: {result.stdout}")
            return True
        else:
            log(f"Executor failed with error: {result.stderr}")
            return False

    except subprocess.TimeoutExpired:
        log("Executor timeout (10 minutes)")
        return False
    except Exception as e:
        log(f"Error triggering executor: {e}")
        return False


def process_tasks():
    """
    Main task processing function
    """
    try:
        # Check for LinkedIn tasks
        if check_for_linkedin_tasks():
            # Trigger unified executor
            success = trigger_unified_executor()

            if success:
                log("LinkedIn tasks processed successfully")
            else:
                log("LinkedIn task processing failed")

            # Wait a bit before next check
            time.sleep(30)

    except Exception as e:
        log(f"Error processing tasks: {e}")


def main():
    """
    Main orchestrator loop
    """
    log("=" * 60)
    log("AI Employee Orchestrator Started")
    log("=" * 60)
    log(f"Monitoring: {NEEDS_ACTION_FOLDER}")
    log(f"Monitoring: {APPROVED_FOLDER}")
    log(f"Check interval: {CHECK_INTERVAL} seconds")
    log(f"Executor: {UNIFIED_EXECUTOR}")
    log("Press Ctrl+C to stop")
    log("=" * 60)

    try:
        # Main loop
        while True:
            # Process tasks
            process_tasks()

            # Wait before next check
            time.sleep(CHECK_INTERVAL)

    except KeyboardInterrupt:
        log("")
        log("Orchestrator stopped by user")

    except Exception as e:
        log(f"Fatal error: {e}")
        log("Orchestrator stopped")


if __name__ == "__main__":
    main()
