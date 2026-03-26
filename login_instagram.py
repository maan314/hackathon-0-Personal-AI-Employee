#!/usr/bin/env python3
"""
Instagram Login Helper - Opens browser for manual login
"""

import os
import time
from playwright.sync_api import sync_playwright

BROWSER_DATA_DIR_INSTAGRAM = "./browser_data/instagram"
INSTAGRAM_URL = "https://www.instagram.com/"

def login_instagram():
    """Open Instagram browser and wait for manual login"""

    print("=" * 70)
    print("  INSTAGRAM LOGIN HELPER")
    print("=" * 70)
    print()
    print("This will open Instagram in a browser.")
    print("Please log in manually and the session will be saved.")
    print()
    print("Press Ctrl+C when done to close the browser.")
    print("=" * 70)
    print()

    os.makedirs(BROWSER_DATA_DIR_INSTAGRAM, exist_ok=True)

    with sync_playwright() as p:
        context = p.chromium.launch_persistent_context(
            user_data_dir=BROWSER_DATA_DIR_INSTAGRAM,
            headless=False,
            args=['--disable-blink-features=AutomationControlled', '--start-maximized'],
            timeout=60000
        )

        page = context.pages[0] if context.pages else context.new_page()
        page.goto(INSTAGRAM_URL, wait_until='domcontentloaded', timeout=60000)

        print(f"[INFO] Opened Instagram: {INSTAGRAM_URL}")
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
            print("[SUCCESS] Instagram session saved!")
            print("[INFO] Next time the watcher runs, it will use this session.")
            print()

if __name__ == "__main__":
    login_instagram()
