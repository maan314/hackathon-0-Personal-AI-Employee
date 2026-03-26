#!/usr/bin/env python3
"""
Gmail Watcher - Beginner Friendly
Monitors Gmail for unread important emails and creates tasks
"""

import os
import time
import base64
from datetime import datetime
from google.oauth2.credentials import Credentials
from google_auth_oauthlib.flow import InstalledAppFlow
from google.auth.transport.requests import Request
from googleapiclient.discovery import build
import pickle


# Configuration
NEEDS_ACTION_FOLDER = "AI_Employee_Vault/Needs_Action"
CHECK_INTERVAL = 120  # Check every 2 minutes
SCOPES = ['https://www.googleapis.com/auth/gmail.readonly']

# Track processed emails to avoid duplicates
processed_emails = set()


def get_timestamp():
    """Get current timestamp in readable format"""
    return datetime.utcnow().strftime("%Y-%m-%d %H:%M:%S")


def get_iso_timestamp():
    """Get current timestamp in ISO 8601 format"""
    return datetime.utcnow().strftime("%Y-%m-%dT%H:%M:%SZ")


def authenticate_gmail():
    """
    Authenticate with Gmail API

    Returns:
        Gmail service object or None if authentication fails
    """
    try:
        creds = None

        # Check if we have saved credentials
        if os.path.exists('token.pickle'):
            with open('token.pickle', 'rb') as token:
                creds = pickle.load(token)

        # If no valid credentials, let user log in
        if not creds or not creds.valid:
            if creds and creds.expired and creds.refresh_token:
                # Refresh expired credentials
                creds.refresh(Request())
            else:
                # Need to authenticate from scratch
                if not os.path.exists('credentials.json'):
                    print(f"[{get_timestamp()}] Error: credentials.json not found")
                    print("Please download OAuth credentials from Google Cloud Console")
                    return None

                flow = InstalledAppFlow.from_client_secrets_file(
                    'credentials.json', SCOPES)
                creds = flow.run_local_server(port=0)

            # Save credentials for next time
            with open('token.pickle', 'wb') as token:
                pickle.dump(creds, token)

        # Build Gmail service
        service = build('gmail', 'v1', credentials=creds)
        print(f"[{get_timestamp()}] Gmail authentication successful")
        return service

    except Exception as e:
        print(f"[{get_timestamp()}] Error authenticating Gmail: {e}")
        return None


def get_unread_important_emails(service):
    """
    Get list of unread important emails

    Args:
        service: Gmail service object

    Returns:
        List of email message IDs
    """
    try:
        # Query for unread important emails
        query = "is:unread is:important"

        results = service.users().messages().list(
            userId='me',
            q=query,
            maxResults=10
        ).execute()

        messages = results.get('messages', [])
        return messages

    except Exception as e:
        print(f"[{get_timestamp()}] Error fetching emails: {e}")
        return []


def get_email_details(service, message_id):
    """
    Get detailed information about an email

    Args:
        service: Gmail service object
        message_id: Email message ID

    Returns:
        Dictionary with email details or None
    """
    try:
        # Get full message
        message = service.users().messages().get(
            userId='me',
            id=message_id,
            format='full'
        ).execute()

        # Extract headers
        headers = message['payload']['headers']

        # Get subject, from, and date
        subject = ""
        from_email = ""
        date = ""

        for header in headers:
            if header['name'] == 'Subject':
                subject = header['value']
            elif header['name'] == 'From':
                from_email = header['value']
            elif header['name'] == 'Date':
                date = header['value']

        # Get email body
        body = ""
        if 'parts' in message['payload']:
            # Multi-part message
            for part in message['payload']['parts']:
                if part['mimeType'] == 'text/plain':
                    if 'data' in part['body']:
                        body = base64.urlsafe_b64decode(
                            part['body']['data']
                        ).decode('utf-8')
                        break
        else:
            # Simple message
            if 'data' in message['payload']['body']:
                body = base64.urlsafe_b64decode(
                    message['payload']['body']['data']
                ).decode('utf-8')

        return {
            'id': message_id,
            'subject': subject,
            'from': from_email,
            'date': date,
            'body': body[:500]  # First 500 characters
        }

    except Exception as e:
        print(f"[{get_timestamp()}] Error getting email details: {e}")
        return None


def create_email_task(email_details):
    """
    Create a task file for an email

    Args:
        email_details: Dictionary with email information
    """
    try:
        # Create safe filename
        timestamp = datetime.utcnow().strftime("%Y%m%d_%H%M%S")
        filename = f"email_{timestamp}.md"
        filepath = os.path.join(NEEDS_ACTION_FOLDER, filename)

        # Ensure folder exists
        os.makedirs(NEEDS_ACTION_FOLDER, exist_ok=True)

        # Get ISO timestamp
        iso_timestamp = get_iso_timestamp()

        # Create task content
        task_content = f"""---
type: email
from: {email_details['from']}
subject: {email_details['subject']}
received: {email_details['date']}
priority: high
status: pending
created_at: {iso_timestamp}
email_id: {email_details['id']}
---

# Email Task: {email_details['subject']}

## From
{email_details['from']}

## Received
{email_details['date']}

## Subject
{email_details['subject']}

## Preview
{email_details['body']}

## Action Required
- [ ] Read full email
- [ ] Determine appropriate response
- [ ] Draft reply or take action
- [ ] Mark as complete

## Notes
This email was flagged as important and requires attention.
"""

        # Write task file
        with open(filepath, 'w', encoding='utf-8') as f:
            f.write(task_content)

        print(f"[{get_timestamp()}] Created task: {filename}")
        print(f"  From: {email_details['from']}")
        print(f"  Subject: {email_details['subject']}")

    except Exception as e:
        print(f"[{get_timestamp()}] Error creating task: {e}")


def check_emails(service):
    """
    Check for new unread important emails

    Args:
        service: Gmail service object
    """
    try:
        # Get unread important emails
        messages = get_unread_important_emails(service)

        if not messages:
            print(f"[{get_timestamp()}] No new important emails")
            return

        print(f"[{get_timestamp()}] Found {len(messages)} important email(s)")

        # Process each email
        for message in messages:
            message_id = message['id']

            # Skip if already processed
            if message_id in processed_emails:
                continue

            # Get email details
            email_details = get_email_details(service, message_id)

            if email_details:
                # Create task
                create_email_task(email_details)

                # Mark as processed
                processed_emails.add(message_id)

    except Exception as e:
        print(f"[{get_timestamp()}] Error checking emails: {e}")


def main():
    """
    Main function - runs the Gmail watcher
    """
    print("=" * 60)
    print("Gmail Watcher")
    print("=" * 60)
    print(f"Creating tasks in: {NEEDS_ACTION_FOLDER}")
    print(f"Check interval: {CHECK_INTERVAL} seconds")
    print("Press Ctrl+C to stop")
    print("=" * 60)

    # Authenticate with Gmail
    service = authenticate_gmail()

    if not service:
        print("Failed to authenticate. Exiting.")
        return

    try:
        # Run forever
        while True:
            # Check for new emails
            check_emails(service)

            # Wait before checking again
            time.sleep(CHECK_INTERVAL)

    except KeyboardInterrupt:
        # User pressed Ctrl+C
        print(f"\n[{get_timestamp()}] Gmail watcher stopped by user")
        print(f"Total emails processed: {len(processed_emails)}")

    except Exception as e:
        # Something went wrong
        print(f"\n[{get_timestamp()}] Fatal error: {e}")
        print("Gmail watcher stopped")


if __name__ == "__main__":
    main()
