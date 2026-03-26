#!/usr/bin/env python3
"""
Task Planner Script - Production Ready
Analyzes tasks from Inbox and creates execution plans
"""

import os
import sys
import subprocess
import argparse
from datetime import datetime
from pathlib import Path


class TaskPlanner:
    """Analyzes tasks and creates structured execution plans"""

    def __init__(self, log_file="Logs/action.log"):
        self.inbox_path = os.path.join("AI_Employee_Vault", "Inbox")
        self.needs_action_path = os.path.join("AI_Employee_Vault", "Needs_Action")
        self.done_path = os.path.join("AI_Employee_Vault", "Done")
        self.log_file = log_file
        self.processed_files = set()

        # Ensure directories exist
        os.makedirs(self.inbox_path, exist_ok=True)
        os.makedirs(self.needs_action_path, exist_ok=True)
        os.makedirs(self.done_path, exist_ok=True)
        os.makedirs(os.path.dirname(log_file), exist_ok=True)

    def log(self, message):
        """Write log message to file and console"""
        timestamp = datetime.utcnow().strftime("%Y-%m-%d %H:%M:%S")
        log_entry = f"[{timestamp}] {message}"

        print(log_entry)

        try:
            with open(self.log_file, 'a') as f:
                f.write(log_entry + '\n')
        except Exception as e:
            print(f"Warning: Failed to write log: {e}")

    def get_inbox_files(self):
        """Get all .md files from Inbox"""
        try:
            files = []
            for item in os.listdir(self.inbox_path):
                if item.endswith('.md'):
                    full_path = os.path.join(self.inbox_path, item)
                    if os.path.isfile(full_path):
                        files.append(item)
            return files
        except Exception as e:
            self.log(f"Error scanning Inbox: {e}")
            return []

    def analyze_task(self, content, filename):
        """
        Analyze task content and determine plan details

        Args:
            content: Task file content
            filename: Original filename

        Returns:
            dict: Plan details
        """
        # Extract key information
        lines = content.strip().split('\n')
        first_line = lines[0] if lines else ""

        # Determine priority based on keywords
        priority = "Medium"
        content_lower = content.lower()
        if any(word in content_lower for word in ['urgent', 'asap', 'critical', 'emergency']):
            priority = "High"
        elif any(word in content_lower for word in ['low priority', 'when possible', 'eventually']):
            priority = "Low"

        # Determine if approval needed
        needs_approval = "No"
        approval_reason = ""

        if any(word in content_lower for word in ['payment', 'purchase', 'contract', 'legal']):
            needs_approval = "Yes"
            approval_reason = "Involves financial or legal matters"
        elif any(word in content_lower for word in ['email', 'send', 'contact', 'communicate']):
            needs_approval = "Yes"
            approval_reason = "Involves external communication"
        elif any(word in content_lower for word in ['delete', 'remove', 'cancel']):
            needs_approval = "Yes"
            approval_reason = "Involves potentially destructive action"

        # Create objective
        objective = f"Process and complete the task described in {filename}"

        # Generate steps
        steps = [
            "Review the complete task requirements",
            "Identify all necessary resources and information",
            "Determine the appropriate approach and methodology",
            "Execute the task following best practices",
            "Verify completion and quality of output",
            "Document results and update status"
        ]

        # Suggested output
        suggested_output = "Completed task with documented results and status update"

        return {
            'objective': objective,
            'steps': steps,
            'priority': priority,
            'needs_approval': needs_approval,
            'approval_reason': approval_reason,
            'suggested_output': suggested_output
        }

    def create_plan(self, filename, content):
        """
        Create execution plan for a task

        Args:
            filename: Original task filename
            content: Task content

        Returns:
            str: Path to created plan file, or None if failed
        """
        try:
            # Analyze the task
            analysis = self.analyze_task(content, filename)

            # Create timestamp for plan filename
            timestamp = datetime.utcnow().strftime("%Y-%m-%dT%H-%M-%SZ")
            plan_filename = f"Plan_{timestamp}.md"
            plan_path = os.path.join(self.needs_action_path, plan_filename)

            # Create ISO timestamp for metadata
            iso_timestamp = datetime.utcnow().strftime("%Y-%m-%dT%H:%M:%SZ")

            # Build plan content
            plan_content = f"""---
type: task_plan
status: pending
created_at: {iso_timestamp}
source_task: {filename}
priority: {analysis['priority'].lower()}
---

# Task Plan

## Original Task

**File:** {filename}

```
{content}
```

## Objective

{analysis['objective']}

## Step-by-Step Plan

"""
            # Add numbered steps
            for i, step in enumerate(analysis['steps'], 1):
                plan_content += f"{i}. {step}\n"

            plan_content += f"""
## Priority

{analysis['priority']}

## Requires Human Approval?

{analysis['needs_approval']}
"""

            if analysis['approval_reason']:
                plan_content += f"\n**Reason:** {analysis['approval_reason']}\n"

            plan_content += f"""
## Suggested Output

{analysis['suggested_output']}

## Notes

- Plan created automatically by Task Planner
- Review and adjust steps as needed before execution
- Ensure all prerequisites are met before starting
"""

            # Write plan file
            with open(plan_path, 'w', encoding='utf-8') as f:
                f.write(plan_content)

            self.log(f"Created plan: {plan_filename}")
            return plan_path

        except Exception as e:
            self.log(f"Error creating plan for {filename}: {e}")
            return None

    def move_to_done(self, filename):
        """
        Move processed file to Done folder using vault-file-manager

        Args:
            filename: File to move

        Returns:
            bool: True if successful
        """
        try:
            # Use vault-file-manager script
            script_path = os.path.join(".claude", "skills", "vault-file-manager",
                                      "scripts", "move_task.py")

            if os.path.exists(script_path):
                # Call the vault-file-manager script
                result = subprocess.run(
                    ['python3', script_path, '--file', filename,
                     '--from', 'inbox', '--to', 'done'],
                    capture_output=True,
                    text=True
                )

                if result.returncode == 0:
                    self.log(f"Moved {filename} to Done")
                    return True
                else:
                    self.log(f"Failed to move {filename}: {result.stderr}")
                    return False
            else:
                # Fallback: manual move
                source = os.path.join(self.inbox_path, filename)
                dest = os.path.join(self.done_path, filename)
                os.rename(source, dest)
                self.log(f"Moved {filename} to Done (manual)")
                return True

        except Exception as e:
            self.log(f"Error moving {filename}: {e}")
            return False

    def process_file(self, filename):
        """
        Process a single task file

        Args:
            filename: Task file to process

        Returns:
            bool: True if successful
        """
        try:
            self.log(f"Processing: {filename}")

            # Read task content
            file_path = os.path.join(self.inbox_path, filename)
            with open(file_path, 'r', encoding='utf-8') as f:
                content = f.read()

            # Create plan
            plan_path = self.create_plan(filename, content)
            if not plan_path:
                return False

            # Move original file to Done
            if not self.move_to_done(filename):
                self.log(f"Warning: Plan created but failed to move {filename}")
                return False

            return True

        except Exception as e:
            self.log(f"Error processing {filename}: {e}")
            return False

    def run(self):
        """Process all new tasks in Inbox"""
        self.log("Task Planner started")

        # Get all inbox files
        inbox_files = self.get_inbox_files()

        # Filter out already processed files
        new_files = [f for f in inbox_files if f not in self.processed_files]

        if not new_files:
            self.log("No new tasks found in Inbox")
            return 0

        self.log(f"Found {len(new_files)} new task(s) in Inbox")

        # Process each file
        processed_count = 0
        for filename in new_files:
            if self.process_file(filename):
                self.processed_files.add(filename)
                processed_count += 1

        self.log(f"Completed processing {processed_count}/{len(new_files)} task(s)")
        return processed_count


def main():
    parser = argparse.ArgumentParser(description='Task Planner - Analyze and plan tasks')
    parser.add_argument('--once', action='store_true',
                       help='Process once and exit (default: False)')
    parser.add_argument('--log-file', default='Logs/action.log',
                       help='Path to log file (default: Logs/action.log)')

    args = parser.parse_args()

    # Create planner instance
    planner = TaskPlanner(args.log_file)

    # Run
    processed = planner.run()
    sys.exit(0 if processed >= 0 else 1)


if __name__ == '__main__':
    main()
