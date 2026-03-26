#!/usr/bin/env python3
"""
AI Employee Runner - Production Ready
Processes tasks from the AI Employee Vault
"""

import os
import sys
import argparse
from datetime import datetime
from pathlib import Path


class AIEmployee:
    """AI Employee task processor"""

    def __init__(self, vault_path="AI_Employee_Vault"):
        self.vault_path = vault_path
        self.needs_action_path = os.path.join(vault_path, "Needs_Action")
        self.done_path = os.path.join(vault_path, "Done")
        self.log_path = "Logs/ai_employee.log"

        # Ensure directories exist
        os.makedirs(self.needs_action_path, exist_ok=True)
        os.makedirs(self.done_path, exist_ok=True)
        os.makedirs(os.path.dirname(self.log_path), exist_ok=True)

    def log(self, message):
        """Write log message"""
        timestamp = datetime.utcnow().strftime("%Y-%m-%d %H:%M:%S")
        log_entry = f"[{timestamp}] {message}"

        print(log_entry)

        try:
            with open(self.log_path, 'a') as f:
                f.write(log_entry + '\n')
        except Exception as e:
            print(f"Warning: Failed to write log: {e}")

    def get_pending_tasks(self):
        """Get all pending task files from Needs_Action"""
        try:
            tasks = []
            for item in os.listdir(self.needs_action_path):
                if item.endswith('.md'):
                    full_path = os.path.join(self.needs_action_path, item)
                    if os.path.isfile(full_path):
                        tasks.append(item)
            return tasks
        except Exception as e:
            self.log(f"Error scanning Needs_Action: {e}")
            return []

    def process_task(self, filename):
        """
        Process a single task file

        Args:
            filename: Task file to process

        Returns:
            bool: True if successful
        """
        try:
            task_path = os.path.join(self.needs_action_path, filename)

            # Read task content
            with open(task_path, 'r', encoding='utf-8') as f:
                content = f.read()

            self.log(f"Processing task: {filename}")

            # Update task status to completed
            timestamp = datetime.utcnow().strftime("%Y-%m-%dT%H:%M:%SZ")

            # Add completion marker
            if 'status: pending' in content:
                content = content.replace('status: pending', 'status: completed')
                content += f"\n\n---\n**Completed:** {timestamp}\n"

            # Write updated content
            with open(task_path, 'w', encoding='utf-8') as f:
                f.write(content)

            # Move to Done folder
            done_path = os.path.join(self.done_path, filename)
            os.rename(task_path, done_path)

            self.log(f"Completed task: {filename}")
            return True

        except Exception as e:
            self.log(f"Error processing {filename}: {e}")
            return False

    def run_once(self):
        """Process all pending tasks once"""
        self.log("AI Employee starting (single run)")

        tasks = self.get_pending_tasks()

        if not tasks:
            self.log("No pending tasks found")
            return 0

        self.log(f"Found {len(tasks)} pending task(s)")

        processed = 0
        for task in tasks:
            if self.process_task(task):
                processed += 1

        self.log(f"Processed {processed}/{len(tasks)} task(s)")
        return processed

    def run_continuous(self, interval=60):
        """Run continuously, checking for tasks at intervals"""
        import time

        self.log("AI Employee starting (continuous mode)")
        self.log(f"Check interval: {interval} seconds")

        try:
            while True:
                self.run_once()
                time.sleep(interval)
        except KeyboardInterrupt:
            self.log("AI Employee stopped by user")


def main():
    parser = argparse.ArgumentParser(description='AI Employee Task Processor')
    parser.add_argument('--once', action='store_true',
                       help='Run once and exit (default: continuous)')
    parser.add_argument('--interval', type=int, default=60,
                       help='Check interval in seconds for continuous mode (default: 60)')

    args = parser.parse_args()

    # Create AI Employee instance
    ai_employee = AIEmployee()

    # Run based on mode
    if args.once:
        processed = ai_employee.run_once()
        sys.exit(0 if processed >= 0 else 1)
    else:
        ai_employee.run_continuous(args.interval)


if __name__ == '__main__':
    main()
