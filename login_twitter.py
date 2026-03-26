#!/usr/bin/env python3
"""
Twitter Login Helper - Opens browser for manual login
"""

import os
import time
from playwright.sync_api import sync_playwright

BROWSER_DATA_DIR_TWITTER = "./browser_data/twitter"
TWITTER_URL = "https://twitter.com/home"

def login_twitter():
    """Open Twitter browser and wait for manual login"""

    print("=" * 70)
    print("  TWITTER LOGIN HELPER")
    print("=" * 70)
    print()
    print("This will open Twitter in a browser.")
    print("Please log in manually and the session will be saved.")
    print()
    print("Press Ctrl+C when done to close the browser.")
    print("=" * 70)
    print()

    os.makedirs(BROWSER_DATA_DIR_TWITTER, exist_ok=True)

    with sync_playwright() as p:
        context = p.chromium.launch_persistent_context(
            user_data_dir=BROWSER_DATA_DIR_TWITTER,
            headless=False,
            args=['--disable-blink-features=AutomationControlled', '--start-maximized'],
            timeout=60000
        )

        page = context.pages[0] if context.pages else context.new_page()
        page.goto(TWITTER_URL, wait_until='domcontentloaded', timeout=60000)

        print(f"[INFO] Opened Twitter: {TWITTER_URL}")
        print("[INFO] Please log in manually in the browser window...")
        print("[INFO] After logging in, press Ctrl+C here to save and exit.")
        print()

        try:
            # Wait indefinitely until user presses Ctrl+C
            while True:
                time.sleep(1)
        except KeyboardInterrupt:
            print()
            print("[INFO] Closing browser and saving session...")
            context.close()
            print("[SUCCESS] Twitter session saved!")
            print("[INFO] Next time the watcher runs, it will use this session.")
            print()

if __name__ == "__main__":
    login_twitter()
