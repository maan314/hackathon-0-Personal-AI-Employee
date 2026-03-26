#!/usr/bin/env python3
"""
LinkedIn Authentication Setup - Gold Tier
Sets up persistent browser session for LinkedIn automation

This script uses manual login instead of automated credentials for:
1. Security: No credentials stored in code or environment variables
2. 2FA Support: Handles two-factor authentication naturally
3. CAPTCHA Avoidance: Manual login reduces bot detection risk
4. Session Persistence: Browser context saved for future automation
"""

import os
import sys
from pathlib import Path
from playwright.sync_api import sync_playwright, TimeoutError as PlaywrightTimeout


# Configuration
BROWSER_DATA_DIR = "./browser_data/linkedin"
LINKEDIN_LOGIN_URL = "https://www.linkedin.com/login"
SLOW_MO = 100  # Milliseconds delay between actions for natural interaction


def print_header():
    """Print script header"""
    print("=" * 80)
    print("LinkedIn Authentication Setup - Gold Tier")
    print("=" * 80)
    print()


def print_step(step_number, message):
    """Print step message"""
    print(f"[Step {step_number}] {message}")


def setup_linkedin_auth():
    """
    Set up LinkedIn authentication using manual login

    This function:
    1. Creates a persistent browser context (session data saved to disk)
    2. Opens LinkedIn login page in visible browser
    3. Waits for user to manually log in
    4. Verifies successful login
    5. Saves session for future automation

    Why persistent context?
    - Session cookies and storage persist across script runs
    - No need to re-authenticate for each automation task
    - Reduces bot detection by maintaining consistent browser fingerprint

    Why manual login?
    - Safer than storing credentials in code/env files
    - Handles 2FA, CAPTCHA, and security challenges naturally
    - Reduces risk of account restrictions
    - User maintains full control of authentication

    Why headless=False?
    - User needs to see the browser to log in manually
    - Allows handling of any security prompts or verification steps
    - More transparent and debuggable
    """

    print_step(1, "Creating browser data directory")

    # Ensure browser data directory exists
    # This directory will store cookies, local storage, and session data
    os.makedirs(BROWSER_DATA_DIR, exist_ok=True)
    print(f"   Directory: {os.path.abspath(BROWSER_DATA_DIR)}")
    print()

    try:
        print_step(2, "Launching browser with persistent context")
        print("   This may take a few seconds...")
        print()

        with sync_playwright() as p:
            # Launch persistent context (NOT regular browser.launch())
            # Persistent context saves all browser data to disk automatically
            # This includes cookies, localStorage, sessionStorage, etc.
            context = p.chromium.launch_persistent_context(
                user_data_dir=BROWSER_DATA_DIR,
                headless=False,  # Must be visible for manual login
                slow_mo=SLOW_MO,  # Natural interaction speed
                args=[
                    '--disable-blink-features=AutomationControlled',  # Reduce bot detection
                    '--disable-dev-shm-usage',  # Prevent memory issues
                ]
            )

            # Get or create page
            page = context.pages[0] if context.pages else context.new_page()

            print_step(3, "Navigating to LinkedIn login page")
            print(f"   URL: {LINKEDIN_LOGIN_URL}")
            print()

            # Navigate to LinkedIn login
            # Use domcontentloaded for faster load, then wait for login form
            page.goto(LINKEDIN_LOGIN_URL, wait_until='domcontentloaded', timeout=30000)
            # Wait for login form to be visible
            try:
                page.wait_for_selector('input[name="session_key"]', timeout=10000)
            except:
                pass  # Continue anyway

            print_step(4, "Manual login required")
            print()
            print("   " + "=" * 76)
            print("   PLEASE LOG IN TO LINKEDIN IN THE BROWSER WINDOW")
            print("   " + "=" * 76)
            print()
            print("   1. Enter your email and password")
            print("   2. Complete any 2FA or security verification if prompted")
            print("   3. Wait until you see your LinkedIn feed")
            print("   4. The script will auto-detect when you're logged in")
            print()
            print("   Script will poll every 5 seconds. Close browser when done.")
            print("   " + "=" * 76)
            print()

            # Poll for login status
            import time
            max_wait = 120  # 2 minutes max
            poll_interval = 5
            elapsed = 0

            print("   Waiting for login...", end="", flush=True)

            while elapsed < max_wait:
                time.sleep(poll_interval)
                elapsed += poll_interval
                current_url = page.url

                # Check if logged in (URL contains feed, mynetwork, messaging, etc.)
                if "feed" in current_url or "mynetwork" in current_url or "messaging" in current_url:
                    print("\n   Login detected!")
                    break

                # Also check for "Me" icon (profile menu) which indicates login
                try:
                    me_button = page.locator('button[aria-label*="Me"], .global-nav__me').first
                    if me_button.is_visible(timeout=2000):
                        print("\n   Login detected via profile menu!")
                        break
                except:
                    pass

                print(".", end="", flush=True)

            print()
            print(f"   Waited {elapsed} seconds")
            print()

            print_step(5, "Verifying login status")

            # Get current URL to verify login
            current_url = page.url
            print(f"   Current URL: {current_url}")

            # Check if user is on feed (successful login indicator)
            if "feed" in current_url or "mynetwork" in current_url or "messaging" in current_url:
                print("   [OK] Login verified - you are logged into LinkedIn")
                print()

                print_step(6, "Saving session data")
                print("   Closing browser to persist session...")

                # Close context - this saves all session data to disk
                context.close()

                print()
                print("=" * 80)
                print("[OK] LinkedIn session saved successfully")
                print("=" * 80)
                print()
                print(f"Session data stored in: {os.path.abspath(BROWSER_DATA_DIR)}")
                print()
                print("You can now run LinkedIn automation scripts without re-authenticating.")
                print()

                return True

            else:
                print("   [WARNING] Login not verified - you may not be logged in")
                print("   Please ensure you are on the LinkedIn feed before continuing")
                print()

                # Ask if user wants to retry
                retry = input("   Try verification again? (y/n): ").strip().lower()

                if retry == 'y':
                    print()
                    print("   Please navigate to your LinkedIn feed and press ENTER")
                    input("   Press ENTER when ready: ")

                    current_url = page.url
                    if "feed" in current_url or "mynetwork" in current_url:
                        print("   [OK] Login verified")
                        context.close()
                        print()
                        print("[OK] LinkedIn session saved successfully")
                        return True

                context.close()
                print()
                print("[FAILED] Setup incomplete - please run the script again")
                return False

    except PlaywrightTimeout as e:
        print()
        print(f"[ERROR] Timeout - {str(e)}")
        print("   The page took too long to load. Please check your internet connection.")
        return False

    except KeyboardInterrupt:
        print()
        print()
        print("[CANCELLED] Setup cancelled by user")
        return False

    except Exception as e:
        print()
        print(f"[ERROR] Unexpected error: {str(e)}")
        print("   Please try running the script again.")
        return False


def main():
    """Main entry point"""
    print()
    print_header()

    # Check if Playwright is installed
    try:
        from playwright.sync_api import sync_playwright
    except ImportError:
        print("[ERROR] Playwright is not installed")
        print()
        print("Please install Playwright:")
        print("  pip install playwright")
        print("  playwright install chromium")
        print()
        return 1

    # Run setup
    success = setup_linkedin_auth()

    if success:
        return 0
    else:
        return 1


if __name__ == '__main__':
    sys.exit(main())
