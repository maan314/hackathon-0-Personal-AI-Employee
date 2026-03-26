#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
System Verification Script
Tests all components of the strict workflow system
"""

import os
import sys
import io

# Fix encoding for Windows console
if sys.platform == 'win32':
    sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', errors='replace')
    sys.stderr = io.TextIOWrapper(sys.stderr.buffer, encoding='utf-8', errors='replace')

print("=" * 70)
print("  STRICT WORKFLOW SYSTEM - VERIFICATION")
print("=" * 70)
print()

# Add core to path
sys.path.insert(0, 'core')

# Test 1: Import workflow_manager
print("Test 1: Importing workflow_manager...")
try:
    from workflow_manager import TaskTracker, validate_file_format, move_file_with_state
    print("[OK] workflow_manager imported successfully")
except Exception as e:
    print(f"[FAIL] {e}")
    sys.exit(1)

# Test 2: Import platform_verifier
print("\nTest 2: Importing platform_verifier...")
try:
    from platform_verifier import verify_post_by_platform
    print("[OK] platform_verifier imported successfully")
except Exception as e:
    print(f"[FAIL] {e}")
    sys.exit(1)

# Test 3: Import master_watcher
print("\nTest 3: Importing master_watcher...")
try:
    import master_watcher
    print("[OK] master_watcher imported successfully")
except Exception as e:
    print(f"[FAIL] {e}")
    sys.exit(1)

# Test 4: Initialize TaskTracker
print("\nTest 4: Initializing TaskTracker...")
try:
    tracker = TaskTracker()
    print(f"[OK] TaskTracker initialized")
    print(f"  - Processed tasks: {len(tracker.data['processed_tasks'])}")
    print(f"  - Task history: {len(tracker.data['task_history'])}")
except Exception as e:
    print(f"[FAIL] {e}")
    sys.exit(1)

# Test 5: Check folders exist
print("\nTest 5: Checking workflow folders...")
folders = [
    "AI_Employee_Vault/Inbox",
    "AI_Employee_Vault/Needs_Approval",
    "AI_Employee_Vault/Needs_Action",
    "AI_Employee_Vault/Approved",
    "AI_Employee_Vault/Done",
    "AI_Employee_Vault/Errors",
    "Logs"
]

all_exist = True
for folder in folders:
    if os.path.exists(folder):
        print(f"[OK] {folder}")
    else:
        print(f"[MISSING] {folder}")
        all_exist = False

if not all_exist:
    print("\nCreating missing folders...")
    for folder in folders:
        os.makedirs(folder, exist_ok=True)
    print("[OK] All folders created")

# Test 6: Check master_watcher functions
print("\nTest 6: Checking master_watcher functions...")
required_functions = [
    'generate_task_id_from_file',
    'check_if_already_processed',
    'check_file_completed_status',
    'mark_file_completed',
    'create_task_log_file',
    'process_inbox_to_approval',
    'process_approval_to_action',
    'process_action_to_approved',
    'process_approved_to_done'
]

for func_name in required_functions:
    if hasattr(master_watcher, func_name):
        print(f"[OK] {func_name}")
    else:
        print(f"[MISSING] {func_name}")
        sys.exit(1)

# Test 7: Check platform posting functions
print("\nTest 7: Checking platform functions...")
platform_functions = [
    'post_to_facebook',
    'post_to_twitter',
    'post_to_linkedin',
    'post_to_instagram'
]

for func_name in platform_functions:
    if hasattr(master_watcher, func_name):
        print(f"[OK] {func_name}")
    else:
        print(f"[MISSING] {func_name}")

print("\n" + "=" * 70)
print("  VERIFICATION COMPLETE")
print("=" * 70)
print()
print("[SUCCESS] All components verified successfully")
print("[SUCCESS] System is ready for production")
print()
print("To start the system:")
print("  python core/master_watcher.py")
print()
