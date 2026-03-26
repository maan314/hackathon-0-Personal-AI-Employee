#!/usr/bin/env python3
"""
LinkedIn Watcher - Silver Tier
Monitors LinkedIn messages for unread conversations and creates tasks
"""

import os
import time
import json
from datetime import datetime
from playwright.sync_api import sync_playwright, TimeoutError as PlaywrightTimeout


# Configuration
NEEDS_ACTION_FOLDER = "AI_Employee_Vault/Needs_Action"
CHECK_INTERVAL = 60  # Check every 60 seconds
PROCESSED_IDS_FILE = "linkedin_processed_ids.json"

# Track processed messages to avoid duplicates
processed_messages = set()


def get_timestamp():
    """Get current timestamp in readable format"""
    return datetime.utcnow().strftime("%Y-%m-%d %H:%M:%S")


def get_iso_timestamp():
    """Get current timestamp in ISO 8601 format"""
    return datetime.utcnow().strftime("%Y-%m-%dT%H:%M:%SZ")


def load_processed_ids():
    """Load processed message IDs from file"""
    global processed_messages
    try:
        if os.path.exists(PROCESSED_IDS_FILE):
            with open(PROCESSED_IDS_FILE, 'r') as f:
                data = json.load(f)
                processed_messages = set(data.get('processed_ids', []))
                print(f"[{get_timestamp()}] Loaded {len(processed_messages)} processed message IDs")
    except Exception as e:
        print(f"[{get_timestamp()}] Error loading processed IDs: {e}")
        processed_messages = set()


def save_processed_ids():
    """Save processed message IDs to file"""
    try:
        with open(PROCESSED_IDS_FILE, 'w') as f:
            json.dump({
                'processed_ids': list(processed_messages),
                'last_updated': get_iso_timestamp()
            }, f, indent=2)
    except Exception as e:
        print(f"[{get_timestamp()}] Error saving processed IDs: {e}")


def create_linkedin_task(sender, profile_url, message_text, timestamp=None):
    """
    Create a task file for a LinkedIn message

    Args:
        sender: Name of the sender
        profile_url: LinkedIn profile URL
        message_text: Message content
        timestamp: Message timestamp (optional)
    """
    try:
        # Create safe filename
        file_timestamp = datetime.utcnow().strftime("%Y%m%d_%H%M%S")
        safe_sender = "".join(c for c in sender if c.isalnum() or c in (' ', '_')).strip()
        safe_sender = safe_sender.replace(' ', '_')
        filename = f"linkedin_{safe_sender}_{file_timestamp}.md"
        filepath = os.path.join(NEEDS_ACTION_FOLDER, filename)

        # Ensure folder exists
        os.makedirs(NEEDS_ACTION_FOLDER, exist_ok=True)

        # Get ISO timestamp
        iso_timestamp = get_iso_timestamp()

        # Create task content
        task_content = f"""---
type: linkedin_message
sender: {sender}
profile_url: {profile_url}
detected_at: {iso_timestamp}
priority: normal
status: pending
source: linkedin
---

# LinkedIn Message: {sender}

## Sender
{sender}

## Profile
{profile_url}

## Message Content

{message_text}

## Action Required
- [ ] Open LinkedIn and read full conversation
- [ ] Respond to sender
- [ ] Take appropriate action
- [ ] Mark as complete

## Notes
This message was detected by the LinkedIn watcher on {iso_timestamp}.
"""

        if timestamp:
            task_content += f"\n**Message Timestamp:** {timestamp}\n"

        # Write task file
        with open(filepath, 'w', encoding='utf-8') as f:
            f.write(task_content)

        print(f"[{get_timestamp()}] Created task: {filename}")
        print(f"  Sender: {sender}")

    except Exception as e:
        print(f"[{get_timestamp()}] Error creating task: {e}")


def scan_linkedin_messages(page):
    """
    Scan LinkedIn messaging for unread conversations

    Args:
        page: Playwright page object
    """
    try:
        print(f"[{get_timestamp()}] Scanning for unread messages...")

        # Wait for messaging list to load
        page.wait_for_selector('.msg-conversations-container__conversations-list', timeout=10000)

        # Get all conversation items
        conversations = page.query_selector_all('.msg-conversation-listitem')

        if not conversations:
            print(f"[{get_timestamp()}] No conversations found")
            return

        unread_count = 0

        # Check each conversation
        for conversation in conversations[:10]:  # Limit to first 10
            try:
                # Check if conversation is unread
                unread_indicator = conversation.query_selector('.msg-conversation-card__unread-count')

                if not unread_indicator:
                    continue  # Skip read messages

                unread_count += 1

                # Get sender name
                sender_element = conversation.query_selector('.msg-conversation-listitem__participant-names')
                if not sender_element:
                    continue

                sender = sender_element.inner_text().strip()

                # Get profile URL
                profile_link = conversation.query_selector('a[href*="/in/"]')
                profile_url = profile_link.get_attribute('href') if profile_link else "Unknown"

                # Make profile URL absolute if relative
                if profile_url and profile_url.startswith('/'):
                    profile_url = f"https://www.linkedin.com{profile_url}"

                # Get message preview
                message_element = conversation.query_selector('.msg-conversation-listitem__message-snippet')
                if not message_element:
                    continue

                message_text = message_element.inner_text().strip()

                # Try to get timestamp
                timestamp_element = conversation.query_selector('time')
                timestamp = None
                if timestamp_element:
                    timestamp = timestamp_element.get_attribute('datetime') or timestamp_element.inner_text()

                # Create unique identifier for this message
                message_id = f"{sender}:{profile_url}:{message_text[:50]}"

                # Skip if already processed
                if message_id in processed_messages:
                    continue

                print(f"[{get_timestamp()}] Unread message from {sender}")

                # Create task
                create_linkedin_task(sender, profile_url, message_text, timestamp)

                # Mark as processed
                processed_messages.add(message_id)

                # Save processed IDs
                save_processed_ids()

            except Exception as e:
                print(f"[{get_timestamp()}] Error processing conversation: {e}")
                continue

        if unread_count == 0:
            print(f"[{get_timestamp()}] No unread messages found")
        else:
            print(f"[{get_timestamp()}] Found {unread_count} unread message(s)")

    except PlaywrightTimeout:
        print(f"[{get_timestamp()}] Timeout waiting for LinkedIn messages to load")
    except Exception as e:
        print(f"[{get_timestamp()}] Error scanning messages: {e}")


def main():
    """
    Main function - runs the LinkedIn watcher
    """
    print("=" * 60)
    print("LinkedIn Watcher - Silver Tier")
    print("=" * 60)
    print(f"Creating tasks in: {NEEDS_ACTION_FOLDER}")
    print(f"Check interval: {CHECK_INTERVAL} seconds")
    print("Press Ctrl+C to stop")
    print("=" * 60)
    print()
    print("IMPORTANT: You need to log in to LinkedIn on first run!")
    print("Browser will open - log in with your credentials.")
    print()

    # Load previously processed IDs
    load_processed_ids()

    playwright = None
    context = None

    try:
        # Launch Playwright
        playwright = sync_playwright().start()

        # Launch browser with persistent context (saves login session)
        user_data_dir = "./linkedin_session"
        os.makedirs(user_data_dir, exist_ok=True)

        print(f"[{get_timestamp()}] Launching browser...")

        context = playwright.chromium.launch_persistent_context(
            user_data_dir,
            headless=False,  # Must be False to log in
            args=['--start-maximized']
        )

        # Create new page
        page = context.new_page()

        # Navigate to LinkedIn messaging
        print(f"[{get_timestamp()}] Opening LinkedIn Messaging...")
        page.goto('https://www.linkedin.com/messaging/')

        # Wait for user to log in or for messages to load
        print(f"[{get_timestamp()}] Waiting for LinkedIn to load...")
        print("If you see login page, please log in now.")

        try:
            # Wait for messaging container (means logged in)
            page.wait_for_selector('.msg-conversations-container__conversations-list', timeout=60000)
            print(f"[{get_timestamp()}] LinkedIn loaded successfully!")
        except PlaywrightTimeout:
            print(f"[{get_timestamp()}] Timeout waiting for LinkedIn. Please log in.")
            return

        # Main monitoring loop
        try:
            while True:
                # Scan for messages
                scan_linkedin_messages(page)

                # Wait before next check
                time.sleep(CHECK_INTERVAL)

        except KeyboardInterrupt:
            print(f"\n[{get_timestamp()}] LinkedIn watcher stopped by user")
            print(f"Total messages processed: {len(processed_messages)}")

    except Exception as e:
        print(f"\n[{get_timestamp()}] Fatal error: {e}")

    finally:
        # Save processed IDs before exit
        save_processed_ids()

        # Clean up
        print(f"[{get_timestamp()}] Closing browser...")
        if context:
            context.close()
        if playwright:
            playwright.stop()
        print(f"[{get_timestamp()}] LinkedIn watcher stopped")


if __name__ == "__main__":
    main()
