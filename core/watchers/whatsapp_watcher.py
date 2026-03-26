#!/usr/bin/env python3
"""
WhatsApp Watcher - Beginner Friendly
Monitors WhatsApp Web for urgent messages and creates tasks
"""

import os
import time
from datetime import datetime
from playwright.sync_api import sync_playwright, TimeoutError as PlaywrightTimeout


# Configuration
NEEDS_ACTION_FOLDER = "AI_Employee_Vault/Needs_Action"
CHECK_INTERVAL = 30  # Check every 30 seconds
KEYWORDS = ['urgent', 'invoice', 'payment']

# Track processed messages to avoid duplicates
processed_messages = set()


def get_timestamp():
    """Get current timestamp in readable format"""
    return datetime.utcnow().strftime("%Y-%m-%d %H:%M:%S")


def get_iso_timestamp():
    """Get current timestamp in ISO 8601 format"""
    return datetime.utcnow().strftime("%Y-%m-%dT%H:%M:%SZ")


def create_whatsapp_task(sender, message_preview, keyword):
    """
    Create a task file for a WhatsApp message

    Args:
        sender: Name of the sender
        message_preview: Preview of the message
        keyword: Detected keyword that triggered the alert
    """
    try:
        # Create safe filename
        timestamp = datetime.utcnow().strftime("%Y%m%d_%H%M%S")
        safe_sender = "".join(c for c in sender if c.isalnum() or c in (' ', '_')).strip()
        safe_sender = safe_sender.replace(' ', '_')
        filename = f"whatsapp_{safe_sender}_{timestamp}.md"
        filepath = os.path.join(NEEDS_ACTION_FOLDER, filename)

        # Ensure folder exists
        os.makedirs(NEEDS_ACTION_FOLDER, exist_ok=True)

        # Get ISO timestamp
        iso_timestamp = get_iso_timestamp()

        # Create task content
        task_content = f"""---
type: whatsapp
sender: {sender}
detected_keyword: {keyword}
status: pending
created_at: {iso_timestamp}
---

# WhatsApp Message: {sender}

## Sender
{sender}

## Detected Keyword
**{keyword.upper()}**

## Message Preview
{message_preview}

## Action Required
- [ ] Open WhatsApp and read full message
- [ ] Respond to sender
- [ ] Take appropriate action based on keyword
- [ ] Mark as complete

## Notes
This message was flagged because it contains the keyword "{keyword}".
Detected at: {iso_timestamp}
"""

        # Write task file
        with open(filepath, 'w', encoding='utf-8') as f:
            f.write(task_content)

        print(f"[{get_timestamp()}] Created task: {filename}")
        print(f"  Sender: {sender}")
        print(f"  Keyword: {keyword}")

    except Exception as e:
        print(f"[{get_timestamp()}] Error creating task: {e}")


def check_for_keywords(message_text):
    """
    Check if message contains any keywords

    Args:
        message_text: Message text to check

    Returns:
        Keyword found or None
    """
    message_lower = message_text.lower()
    for keyword in KEYWORDS:
        if keyword in message_lower:
            return keyword
    return None


def scan_whatsapp_chats(page):
    """
    Scan WhatsApp Web for unread messages with keywords

    Args:
        page: Playwright page object
    """
    try:
        print(f"[{get_timestamp()}] Scanning for unread messages...")

        # Wait for chat list to load
        page.wait_for_selector('[data-testid="chat"]', timeout=5000)

        # Get all unread chats (they have a green badge)
        unread_chats = page.query_selector_all('[data-testid="cell-frame-container"]:has([data-testid="icon-unread-count"])')

        if not unread_chats:
            print(f"[{get_timestamp()}] No unread messages found")
            return

        print(f"[{get_timestamp()}] Found {len(unread_chats)} unread chat(s)")

        # Check each unread chat
        for chat in unread_chats[:5]:  # Limit to first 5 unread chats
            try:
                # Get sender name
                sender_element = chat.query_selector('[data-testid="cell-frame-title"]')
                if not sender_element:
                    continue

                sender = sender_element.inner_text().strip()

                # Get message preview
                message_element = chat.query_selector('[data-testid="last-msg-text"]')
                if not message_element:
                    continue

                message_preview = message_element.inner_text().strip()

                # Create unique identifier for this message
                message_id = f"{sender}:{message_preview[:50]}"

                # Skip if already processed
                if message_id in processed_messages:
                    continue

                # Check for keywords
                keyword = check_for_keywords(message_preview)

                if keyword:
                    print(f"[{get_timestamp()}] Keyword '{keyword}' detected from {sender}")

                    # Create task
                    create_whatsapp_task(sender, message_preview, keyword)

                    # Mark as processed
                    processed_messages.add(message_id)

            except Exception as e:
                print(f"[{get_timestamp()}] Error processing chat: {e}")
                continue

    except PlaywrightTimeout:
        print(f"[{get_timestamp()}] Timeout waiting for WhatsApp to load")
    except Exception as e:
        print(f"[{get_timestamp()}] Error scanning chats: {e}")


def main():
    """
    Main function - runs the WhatsApp watcher
    """
    print("=" * 60)
    print("WhatsApp Watcher")
    print("=" * 60)
    print(f"Creating tasks in: {NEEDS_ACTION_FOLDER}")
    print(f"Check interval: {CHECK_INTERVAL} seconds")
    print(f"Keywords: {', '.join(KEYWORDS)}")
    print("Press Ctrl+C to stop")
    print("=" * 60)
    print()
    print("IMPORTANT: You need to scan QR code on first run!")
    print("Browser will open - scan QR code with your phone.")
    print()

    playwright = None
    browser = None
    context = None

    try:
        # Launch Playwright
        playwright = sync_playwright().start()

        # Launch browser with persistent context (saves login session)
        user_data_dir = "./whatsapp_session"
        os.makedirs(user_data_dir, exist_ok=True)

        print(f"[{get_timestamp()}] Launching browser...")

        context = playwright.chromium.launch_persistent_context(
            user_data_dir,
            headless=False,  # Must be False to scan QR code
            args=['--start-maximized']
        )

        # Create new page
        page = context.new_page()

        # Navigate to WhatsApp Web
        print(f"[{get_timestamp()}] Opening WhatsApp Web...")
        page.goto('https://web.whatsapp.com')

        # Wait for user to scan QR code or for chats to load
        print(f"[{get_timestamp()}] Waiting for WhatsApp to load...")
        print("If you see QR code, scan it with your phone now.")

        try:
            # Wait for chat list (means logged in)
            page.wait_for_selector('[data-testid="chat"]', timeout=60000)
            print(f"[{get_timestamp()}] WhatsApp loaded successfully!")
        except PlaywrightTimeout:
            print(f"[{get_timestamp()}] Timeout waiting for WhatsApp. Please scan QR code.")
            return

        # Main monitoring loop
        try:
            while True:
                # Scan for messages
                scan_whatsapp_chats(page)

                # Wait before next check
                time.sleep(CHECK_INTERVAL)

        except KeyboardInterrupt:
            print(f"\n[{get_timestamp()}] WhatsApp watcher stopped by user")
            print(f"Total messages processed: {len(processed_messages)}")

    except Exception as e:
        print(f"\n[{get_timestamp()}] Fatal error: {e}")

    finally:
        # Clean up
        print(f"[{get_timestamp()}] Closing browser...")
        if context:
            context.close()
        if playwright:
            playwright.stop()
        print(f"[{get_timestamp()}] WhatsApp watcher stopped")


if __name__ == "__main__":
    main()
