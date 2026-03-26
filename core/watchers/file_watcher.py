#!/usr/bin/env python3
"""
Simple File Watcher - Beginner Friendly
Monitors Inbox folder and processes new files
"""

import os
import time
import shutil
from datetime import datetime


# Configuration
INBOX_FOLDER = "AI_Employee_Vault/Inbox"
NEEDS_ACTION_FOLDER = "AI_Employee_Vault/Needs_Action"
CHECK_INTERVAL = 5  # Check every 5 seconds

# Track files we've already seen
processed_files = set()


def get_timestamp():
    """Get current timestamp in readable format"""
    return datetime.utcnow().strftime("%Y-%m-%d %H:%M:%S")


def get_iso_timestamp():
    """Get current timestamp in ISO 8601 format"""
    return datetime.utcnow().strftime("%Y-%m-%dT%H:%M:%SZ")


def create_metadata_file(filename, original_path):
    """
    Create a metadata markdown file for the processed file

    Args:
        filename: Name of the original file
        original_path: Path where file was found
    """
    try:
        # Create metadata filename
        metadata_filename = f"metadata_{filename}.md"
        metadata_path = os.path.join(NEEDS_ACTION_FOLDER, metadata_filename)

        # Get file info
        file_size = os.path.getsize(original_path)
        timestamp = get_iso_timestamp()

        # Create metadata content
        metadata_content = f"""---
type: file_metadata
status: pending
created_at: {timestamp}
original_file: {filename}
file_size: {file_size} bytes
---

# File Metadata: {filename}

## Details
- **Original Location:** {original_path}
- **Detected At:** {timestamp}
- **File Size:** {file_size} bytes

## Action Required
- [ ] Review the file
- [ ] Determine what needs to be done
- [ ] Process or escalate as needed

## Notes
This file was automatically detected by the file watcher system.
"""

        # Write metadata file
        with open(metadata_path, 'w') as f:
            f.write(metadata_content)

        print(f"[{get_timestamp()}] Created metadata: {metadata_filename}")

    except Exception as e:
        print(f"[{get_timestamp()}] Error creating metadata: {e}")


def move_file_to_needs_action(filename):
    """
    Move a file from Inbox to Needs_Action

    Args:
        filename: Name of file to move
    """
    try:
        # Build full paths
        source_path = os.path.join(INBOX_FOLDER, filename)
        dest_path = os.path.join(NEEDS_ACTION_FOLDER, filename)

        # Check if file still exists (might have been deleted)
        if not os.path.exists(source_path):
            print(f"[{get_timestamp()}] File no longer exists: {filename}")
            return

        # Check if destination already has this file
        if os.path.exists(dest_path):
            print(f"[{get_timestamp()}] File already exists in Needs_Action: {filename}")
            return

        # Create metadata before moving
        create_metadata_file(filename, source_path)

        # Move the file
        shutil.move(source_path, dest_path)

        print(f"[{get_timestamp()}] Moved file: {filename} -> Needs_Action")

    except Exception as e:
        print(f"[{get_timestamp()}] Error moving file {filename}: {e}")


def check_inbox():
    """
    Check Inbox folder for new files
    """
    try:
        # Make sure folders exist
        if not os.path.exists(INBOX_FOLDER):
            os.makedirs(INBOX_FOLDER)
            print(f"[{get_timestamp()}] Created Inbox folder")

        if not os.path.exists(NEEDS_ACTION_FOLDER):
            os.makedirs(NEEDS_ACTION_FOLDER)
            print(f"[{get_timestamp()}] Created Needs_Action folder")

        # Get all files in Inbox
        files = os.listdir(INBOX_FOLDER)

        # Process each file
        for filename in files:
            # Skip hidden files (starting with .)
            if filename.startswith('.'):
                continue

            # Get full path
            full_path = os.path.join(INBOX_FOLDER, filename)

            # Skip directories
            if os.path.isdir(full_path):
                continue

            # Check if we've already processed this file
            if filename in processed_files:
                continue

            # New file found!
            print(f"[{get_timestamp()}] New file detected: {filename}")

            # Process the file
            move_file_to_needs_action(filename)

            # Mark as processed
            processed_files.add(filename)

    except Exception as e:
        print(f"[{get_timestamp()}] Error checking inbox: {e}")


def main():
    """
    Main function - runs the file watcher
    """
    print("=" * 60)
    print("Simple File Watcher")
    print("=" * 60)
    print(f"Monitoring: {INBOX_FOLDER}")
    print(f"Moving files to: {NEEDS_ACTION_FOLDER}")
    print(f"Check interval: {CHECK_INTERVAL} seconds")
    print("Press Ctrl+C to stop")
    print("=" * 60)

    try:
        # Run forever
        while True:
            # Check for new files
            check_inbox()

            # Wait before checking again
            time.sleep(CHECK_INTERVAL)

    except KeyboardInterrupt:
        # User pressed Ctrl+C
        print(f"\n[{get_timestamp()}] File watcher stopped by user")
        print(f"Total files processed: {len(processed_files)}")

    except Exception as e:
        # Something went wrong
        print(f"\n[{get_timestamp()}] Fatal error: {e}")
        print("File watcher stopped")


if __name__ == "__main__":
    main()
