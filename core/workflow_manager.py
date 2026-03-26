#!/usr/bin/env python3
"""
Strict Workflow State Manager
Enforces mandatory workflow: Inbox → Needs_Approval → Needs_Action → Approved → Done
Prevents duplicate processing and ensures verification
"""

import os
import json
import hashlib
from datetime import datetime, timezone

TASK_TRACKER_FILE = "core/task_tracker.json"
TASK_LOGS_FOLDER = "AI_Employee_Vault/Task_Logs"

# Workflow folders
INBOX_FOLDER = "AI_Employee_Vault/Inbox"
NEEDS_APPROVAL_FOLDER = "AI_Employee_Vault/Needs_Approval"
NEEDS_ACTION_FOLDER = "AI_Employee_Vault/Needs_Action"
APPROVED_FOLDER = "AI_Employee_Vault/Approved"
DONE_FOLDER = "AI_Employee_Vault/Done"
ERRORS_FOLDER = "AI_Employee_Vault/Errors"

# Valid workflow transitions
VALID_TRANSITIONS = {
    "inbox": ["needs_approval", "errors"],
    "needs_approval": ["needs_action", "errors"],
    "needs_action": ["approved", "errors"],
    "approved": ["done"],
    "errors": [],  # Terminal state
    "done": []     # Terminal state
}


class TaskTracker:
    """Tracks task IDs and prevents duplicate processing"""

    def __init__(self):
        self.tracker_file = TASK_TRACKER_FILE
        self.data = self._load()

    def _load(self):
        """Load task tracker from disk"""
        if os.path.exists(self.tracker_file):
            with open(self.tracker_file, 'r') as f:
                return json.load(f)
        return {"processed_tasks": {}, "task_history": []}

    def _save(self):
        """Save task tracker to disk"""
        os.makedirs(os.path.dirname(self.tracker_file), exist_ok=True)
        with open(self.tracker_file, 'w') as f:
            json.dump(self.data, f, indent=2)

    def generate_task_id(self, filename, content):
        """Generate unique task ID from filename and content hash"""
        content_hash = hashlib.md5(content.encode()).hexdigest()[:8]
        timestamp = datetime.now(timezone.utc).strftime("%Y%m%d_%H%M%S")
        return f"TASK_{timestamp}_{content_hash}"

    def is_processed(self, task_id):
        """Check if task ID has been processed"""
        return task_id in self.data["processed_tasks"]

    def register_task(self, task_id, filename, state):
        """Register a new task"""
        if task_id in self.data["processed_tasks"]:
            return False

        self.data["processed_tasks"][task_id] = {
            "filename": filename,
            "state": state,
            "created_at": datetime.now(timezone.utc).isoformat(),
            "updated_at": datetime.now(timezone.utc).isoformat(),
            "transitions": [state]
        }
        self._save()
        return True

    def update_state(self, task_id, new_state, metadata=None):
        """Update task state with validation"""
        if task_id not in self.data["processed_tasks"]:
            raise ValueError(f"Task {task_id} not found")

        task = self.data["processed_tasks"][task_id]
        current_state = task["state"]

        # Validate transition
        if new_state not in VALID_TRANSITIONS.get(current_state, []):
            raise ValueError(f"Invalid transition: {current_state} → {new_state}")

        # Update state
        task["state"] = new_state
        task["updated_at"] = datetime.now(timezone.utc).isoformat()
        task["transitions"].append(new_state)

        if metadata:
            task["metadata"] = metadata

        # Add to history
        self.data["task_history"].append({
            "task_id": task_id,
            "from_state": current_state,
            "to_state": new_state,
            "timestamp": datetime.now(timezone.utc).isoformat(),
            "metadata": metadata
        })

        self._save()
        return True

    def get_task(self, task_id):
        """Get task details"""
        return self.data["processed_tasks"].get(task_id)

    def mark_complete(self, task_id, post_url=None, platform=None):
        """Mark task as complete with verification data"""
        if not post_url:
            raise ValueError("Post URL required for completion")

        metadata = {
            "post_url": post_url,
            "platform": platform,
            "completed_at": datetime.now(timezone.utc).isoformat()
        }

        return self.update_state(task_id, "done", metadata)


def create_task_log(task_id, state, action, result, details=None):
    """Create detailed log file for each task action"""
    os.makedirs(TASK_LOGS_FOLDER, exist_ok=True)

    log_filename = f"{task_id}_{state}_{datetime.now(timezone.utc).strftime('%Y%m%d_%H%M%S')}.json"
    log_path = os.path.join(TASK_LOGS_FOLDER, log_filename)

    log_data = {
        "task_id": task_id,
        "state": state,
        "action": action,
        "result": result,
        "timestamp": datetime.now(timezone.utc).isoformat(),
        "details": details or {}
    }

    with open(log_path, 'w') as f:
        json.dump(log_data, f, indent=2)

    return log_path


def validate_file_format(filepath):
    """Validate file has required fields"""
    import re

    required_fields = ["PLATFORM", "SCHEDULE"]

    try:
        with open(filepath, 'r', encoding='utf-8') as f:
            content = f.read()

        missing_fields = []
        for field in required_fields:
            if f"{field}:" not in content:
                missing_fields.append(field)

        if missing_fields:
            return False, f"Missing required fields: {', '.join(missing_fields)}"

        # Validate platform
        platform_match = re.search(r'PLATFORM:\s*(\w+)', content, re.IGNORECASE)
        if platform_match:
            platform = platform_match.group(1).lower()
            valid_platforms = ['linkedin', 'facebook', 'instagram', 'twitter']
            if platform not in valid_platforms:
                return False, f"Invalid platform: {platform}"

        return True, "Valid"

    except Exception as e:
        return False, f"Error reading file: {str(e)}"


def move_file_with_state(filename, from_folder, to_folder, task_id=None):
    """Move file between workflow folders with state tracking"""
    import shutil

    source_path = os.path.join(from_folder, filename)
    dest_path = os.path.join(to_folder, filename)

    if not os.path.exists(source_path):
        raise FileNotFoundError(f"Source file not found: {source_path}")

    os.makedirs(to_folder, exist_ok=True)
    shutil.move(source_path, dest_path)

    # Log the move
    if task_id:
        state = os.path.basename(to_folder).lower().replace('_', '')
        create_task_log(task_id, state, "file_moved", "success", {
            "from": from_folder,
            "to": to_folder,
            "filename": filename
        })

    return dest_path
