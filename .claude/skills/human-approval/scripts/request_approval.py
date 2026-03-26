#!/usr/bin/env python3
"""
Human Approval Script - Production Ready
Creates approval requests and waits for human decision
"""

import os
import sys
import time
import argparse
from datetime import datetime


def request_approval(action, details, timeout=3600):
    """
    Request human approval for an action

    Args:
        action: Brief description of action
        details: Full details of what will be done
        timeout: Max wait time in seconds

    Returns:
        str: 'approved', 'rejected', or 'timeout'
    """
    # Create approval request filename with timestamp
    timestamp = datetime.utcnow().strftime("%Y%m%d_%H%M%S")
    filename = f"approval_request_{timestamp}.md"
    filepath = os.path.join("AI_Employee_Vault", "Needs_Approval", filename)

    # Ensure directory exists
    os.makedirs(os.path.dirname(filepath), exist_ok=True)

    # Create approval request content
    content = f"""---
type: approval_request
status: pending
created_at: {datetime.utcnow().strftime("%Y-%m-%dT%H:%M:%SZ")}
---

# Approval Request

## Action
{action}

## Details
{details}

## Instructions for Human
To approve this action, add the word **APPROVED** to this file.
To reject this action, add the word **REJECTED** to this file.

## Decision
[Add APPROVED or REJECTED here]
"""

    # Write approval request file
    try:
        with open(filepath, 'w') as f:
            f.write(content)
        print(f"Approval request created: {filepath}")
    except Exception as e:
        print(f"Failed to create approval request: {str(e)}")
        return 'error'

    # Wait for approval or rejection
    start_time = time.time()
    check_interval = 5  # Check every 5 seconds

    print(f"Waiting for human decision (timeout: {timeout}s)...")

    while True:
        # Check if timeout reached
        elapsed = time.time() - start_time
        if elapsed > timeout:
            print(f"Approval request timed out after {int(elapsed)} seconds")
            return 'timeout'

        # Read file and check for decision
        try:
            with open(filepath, 'r') as f:
                file_content = f.read().upper()

            if 'APPROVED' in file_content:
                print("Action approved by human")
                return 'approved'

            if 'REJECTED' in file_content:
                print("Action rejected by human")
                return 'rejected'

        except Exception as e:
            print(f"Error reading approval file: {str(e)}")
            return 'error'

        # Wait before checking again
        time.sleep(check_interval)


def main():
    parser = argparse.ArgumentParser(description='Request human approval for action')
    parser.add_argument('--action', required=True, help='Brief description of action')
    parser.add_argument('--details', required=True, help='Full details of action')
    parser.add_argument('--timeout', type=int, default=3600, help='Timeout in seconds')

    args = parser.parse_args()

    result = request_approval(args.action, args.details, args.timeout)

    # Exit codes: 0=approved, 1=rejected, 2=timeout/error
    if result == 'approved':
        sys.exit(0)
    elif result == 'rejected':
        sys.exit(1)
    else:
        sys.exit(2)


if __name__ == '__main__':
    main()
