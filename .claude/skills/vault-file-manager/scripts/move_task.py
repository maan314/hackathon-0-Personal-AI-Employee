#!/usr/bin/env python3
"""
Vault File Manager Script - Production Ready
Manages task workflow by moving files between folders
"""

import os
import sys
import shutil
import argparse


# Folder mapping
FOLDERS = {
    'inbox': 'AI_Employee_Vault/Inbox',
    'needs_action': 'AI_Employee_Vault/Needs_Action',
    'needs_approval': 'AI_Employee_Vault/Needs_Approval',
    'done': 'AI_Employee_Vault/Done'
}


def move_task(filename, from_folder, to_folder):
    """
    Move a task file from one folder to another

    Args:
        filename: Name of file to move
        from_folder: Source folder key
        to_folder: Destination folder key

    Returns:
        bool: True if successful, False otherwise
    """
    # Validate folder names
    if from_folder not in FOLDERS:
        print(f"Error: Invalid source folder '{from_folder}'. Must be one of: {', '.join(FOLDERS.keys())}")
        return False

    if to_folder not in FOLDERS:
        print(f"Error: Invalid destination folder '{to_folder}'. Must be one of: {', '.join(FOLDERS.keys())}")
        return False

    # Get full paths
    source_path = os.path.join(FOLDERS[from_folder], filename)
    dest_path = os.path.join(FOLDERS[to_folder], filename)

    # Check if source file exists
    if not os.path.exists(source_path):
        print(f"Error: File '{filename}' not found in {from_folder}")
        return False

    # Check if destination file already exists
    if os.path.exists(dest_path):
        print(f"Error: File '{filename}' already exists in {to_folder}")
        return False

    try:
        # Create destination folder if it doesn't exist
        os.makedirs(FOLDERS[to_folder], exist_ok=True)

        # Move the file
        shutil.move(source_path, dest_path)

        # Format folder names for display
        from_display = from_folder.replace('_', ' ').title()
        to_display = to_folder.replace('_', ' ').title()

        print(f"Moved {filename} from {from_display} to {to_display}")
        return True

    except Exception as e:
        print(f"Failed to move file: {str(e)}")
        return False


def main():
    parser = argparse.ArgumentParser(description='Move task files between vault folders')
    parser.add_argument('--file', required=True, help='Filename to move')
    parser.add_argument('--from', dest='from_folder', required=True,
                       choices=FOLDERS.keys(), help='Source folder')
    parser.add_argument('--to', dest='to_folder', required=True,
                       choices=FOLDERS.keys(), help='Destination folder')

    args = parser.parse_args()

    success = move_task(args.file, args.from_folder, args.to_folder)
    sys.exit(0 if success else 1)


if __name__ == '__main__':
    main()
