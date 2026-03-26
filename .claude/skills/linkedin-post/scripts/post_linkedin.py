#!/usr/bin/env python3
"""
LinkedIn Post Script - Production Ready
Creates real LinkedIn posts using Playwright
"""

import os
import sys
import argparse
from playwright.sync_api import sync_playwright, TimeoutError as PlaywrightTimeout


def post_to_linkedin(post_text, headless=True):
    """
    Create a LinkedIn post using browser automation

    Args:
        post_text: Content to post
        headless: Run browser in headless mode

    Returns:
        bool: True if successful, False otherwise
    """
    # Get credentials from environment
    email = os.getenv('LINKEDIN_EMAIL')
    password = os.getenv('LINKEDIN_PASSWORD')

    if not email or not password:
        print("Error: LINKEDIN_EMAIL and LINKEDIN_PASSWORD environment variables must be set")
        return False

    try:
        with sync_playwright() as p:
            # Launch browser
            browser = p.chromium.launch(headless=headless)
            context = browser.new_context()
            page = context.new_page()

            # Navigate to LinkedIn
            page.goto('https://www.linkedin.com/login')

            # Login
            page.fill('input[name="session_key"]', email)
            page.fill('input[name="session_password"]', password)
            page.click('button[type="submit"]')

            # Wait for navigation
            page.wait_for_load_state('networkidle')

            # Click "Start a post" button
            page.click('button[aria-label*="Start a post"]')

            # Wait for editor to appear
            page.wait_for_selector('.ql-editor', timeout=5000)

            # Type post content
            page.fill('.ql-editor', post_text)

            # Click Post button
            page.click('button[aria-label*="Post"]')

            # Wait a moment for post to complete
            page.wait_for_timeout(2000)

            # Close browser
            browser.close()

            print("LinkedIn post created successfully")
            return True

    except PlaywrightTimeout:
        print("Failed to create post: Timeout waiting for page elements")
        return False
    except Exception as e:
        print(f"Failed to create post: {str(e)}")
        return False


def main():
    parser = argparse.ArgumentParser(description='Create LinkedIn post')
    parser.add_argument('--text', required=True, help='Post content')
    parser.add_argument('--headless', type=bool, default=True, help='Run in headless mode')

    args = parser.parse_args()

    success = post_to_linkedin(args.text, args.headless)
    sys.exit(0 if success else 1)


if __name__ == '__main__':
    main()
