#!/usr/bin/env python3
"""
Vault Watcher Script - Production Ready
Monitors Inbox folder and triggers AI processing for new tasks
"""

import os
import sys
import time
import argparse
from datetime import datetime
from pathlib import Path


class VaultWatcher:
    """Monitors Inbox folder for new markdown files"""

    def __init__(self, inbox_path, log_file, check_interval=15):
        self.inbox_path = inbox_path
        self.log_file = log_file
        self.check_interval = check_interval
        self.processed_files = set()

        # Ensure directories exist
        os.makedirs(os.path.dirname(log_file), exist_ok=True)
        os.makedirs(inbox_path, exist_ok=True)

    def log(self, message):
        """Write log message to file and console"""
        timestamp = datetime.utcnow().strftime("%Y-%m-%d %H:%M:%S")
        log_entry = f"[{timestamp}] {message}"

        # Print to console
        print(log_entry)

        # Write to log file
        try:
            with open(self.log_file, 'a') as f:
                f.write(log_entry + '\n')
        except Exception as e:
            print(f"Warning: Failed to write to log file: {e}")

    def get_markdown_files(self):
        """Get all .md and .txt files in Inbox"""
        try:
            files = []
            for item in os.listdir(self.inbox_path):
                if item.endswith('.md') or item.endswith('.txt'):
                    full_path = os.path.join(self.inbox_path, item)
                    if os.path.isfile(full_path):
                        files.append(item)
            return files
        except Exception as e:
            self.log(f"Error scanning inbox: {e}")
            return []

    def process_file(self, filename):
        """
        Process a new file by triggering AI workflow

        Args:
            filename: Name of the file to process

        Returns:
            bool: True if successful
        """
        try:
            self.log(f"Processing {filename}")

            # Read the file content
            file_path = os.path.join(self.inbox_path, filename)
            with open(file_path, 'r', encoding='utf-8') as f:
                content = f.read()

            # Check if it's an Instagram post
            if 'PLATFORM: instagram' in content or 'instagram' in filename.lower():
                self.log(f"Detected Instagram post: {filename}")
                return self.process_instagram_post(file_path, content)

            # Create timestamp
            timestamp = datetime.utcnow().strftime("%Y-%m-%dT%H:%M:%SZ")

            # Create action item in Needs_Action
            action_filename = f"action_{filename}"
            action_path = os.path.join("AI_Employee_Vault", "Needs_Action", action_filename)

            # Ensure Needs_Action folder exists
            os.makedirs(os.path.dirname(action_path), exist_ok=True)

            # Create action content
            action_content = f"""---
type: general_task
status: pending
priority: medium
created_at: {timestamp}
related_files: ["{file_path}"]
source: vault_watcher
---

# Review: {filename}

## Summary
New task detected in Inbox by vault watcher.

**Original File:** {filename}

## Action Required
- [ ] Read and understand the task
- [ ] Create execution plan
- [ ] Execute or escalate as appropriate

## Original Content

{content}
"""

            # Write action file
            with open(action_path, 'w', encoding='utf-8') as f:
                f.write(action_content)

            self.log(f"Completed processing {filename} -> {action_filename}")
            return True

        except Exception as e:
            self.log(f"Error processing {filename}: {e}")
            return False

    def process_instagram_post(self, file_path, content):
        """Process Instagram post"""
        try:
            # Import Instagram executor
            sys.path.insert(0, os.path.abspath('.'))
            from integrations.instagram.instagram_executor import post_to_instagram

            # Extract caption
            caption_lines = []
            in_message = False
            for line in content.split('\n'):
                if '--- CORE MESSAGE ---' in line:
                    in_message = True
                    continue
                if in_message:
                    caption_lines.append(line.rstrip())

            caption = '\n'.join(caption_lines).strip()

            # Find an image to use
            images_dir = 'AI_Employee_Vault/Generated_Images'
            image_path = None

            if os.path.exists(images_dir):
                images = [f for f in os.listdir(images_dir) if f.endswith('.png')]
                if images:
                    image_path = os.path.abspath(os.path.join(images_dir, images[-1]))

            if not image_path:
                self.log("ERROR: No image found for Instagram post")
                return False

            self.log(f"Posting to Instagram with image: {image_path}")
            result = post_to_instagram(caption, image_path)

            if result['success']:
                self.log(f"SUCCESS: Instagram post published")
                return True
            else:
                self.log(f"ERROR: Instagram post failed - {result.get('error', 'Unknown error')}")
                return False

        except Exception as e:
            self.log(f"Error processing Instagram post: {e}")
            return False

    def check_for_new_files(self):
        """Check inbox for new files and process them"""
        current_files = self.get_markdown_files()

        for filename in current_files:
            # Skip if already processed
            if filename in self.processed_files:
                continue

            # New file detected
            self.log(f"New file detected: {filename}")

            # Process the file
            if self.process_file(filename):
                # Mark as processed
                self.processed_files.add(filename)

    def run(self):
        """Main monitoring loop"""
        self.log("Vault Watcher started")
        self.log(f"Monitoring: {self.inbox_path}")
        self.log(f"Check interval: {self.check_interval} seconds")
        self.log("Press Ctrl+C to stop")

        try:
            while True:
                self.check_for_new_files()
                time.sleep(self.check_interval)

        except KeyboardInterrupt:
            self.log("Vault Watcher stopped by user")
        except Exception as e:
            self.log(f"Fatal error: {e}")
            sys.exit(1)


def main():
    parser = argparse.ArgumentParser(description='Monitor Inbox for new tasks')
    parser.add_argument('--interval', type=int, default=15,
                       help='Check interval in seconds (default: 15)')
    parser.add_argument('--log-file', default='Logs/action.log',
                       help='Path to log file (default: Logs/action.log)')

    args = parser.parse_args()

    # Validate interval
    if args.interval < 10 or args.interval > 30:
        print("Warning: Interval should be between 10-30 seconds for optimal performance")

    # Create and run watcher
    inbox_path = os.path.join("AI_Employee_Vault", "Inbox")
    watcher = VaultWatcher(inbox_path, args.log_file, args.interval)
    watcher.run()


if __name__ == '__main__':
    main()
