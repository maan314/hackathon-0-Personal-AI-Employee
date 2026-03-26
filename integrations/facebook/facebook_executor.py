#!/usr/bin/env python3
"""
Facebook Executor - Gold Tier
Posts content to Facebook automatically
"""

import os
import sys
import time
import random
from datetime import datetime, timezone
from playwright.sync_api import sync_playwright, TimeoutError as PlaywrightTimeout

# Add parent directory to path for imports
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from audit.audit_logger import audit_logger


# Configuration
BROWSER_DATA_DIR = "./browser_data/facebook"
FACEBOOK_URL = "https://www.facebook.com/"
DEBUG_SCREENSHOTS_DIR = "debug_screenshots"

# Timing
MIN_DELAY = 3
MAX_DELAY = 10
CHAR_DELAY_MIN = 0.05
CHAR_DELAY_MAX = 0.15
PAGE_LOAD_TIMEOUT = 60000


def get_timestamp():
    """Get current timestamp"""
    return datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M:%S")


def log(message, level="INFO"):
    """Log message"""
    print(f"[{get_timestamp()}] [{level}] {message}")


def save_screenshot(page, name_prefix="facebook"):
    """Save screenshot for debugging"""
    try:
        os.makedirs(DEBUG_SCREENSHOTS_DIR, exist_ok=True)
        timestamp = int(time.time())
        screenshot_path = f"{DEBUG_SCREENSHOTS_DIR}/{name_prefix}_{timestamp}.png"
        page.screenshot(path=screenshot_path, full_page=True)
        log(f"Screenshot saved: {screenshot_path}", "DEBUG")
        return screenshot_path
    except Exception as e:
        log(f"Failed to save screenshot: {e}", "ERROR")
        return None


def check_login_status(page):
    """Check if logged into Facebook"""
    try:
        time.sleep(3)

        # Check for login indicators
        login_indicators = [
            'input[name="email"]',
            'input[name="pass"]',
            'button[name="login"]'
        ]

        for selector in login_indicators:
            if page.locator(selector).count() > 0:
                return False

        # Check for feed indicators
        if '/login' in page.url or '/checkpoint' in page.url:
            return False

        return True

    except Exception as e:
        log(f"Error checking login: {e}", "ERROR")
        return False


def find_post_box(page):
    """Find the post creation box"""
    try:
        time.sleep(3)

        # Try multiple selectors
        selectors = [
            'div[aria-label*="Create a post"]',
            'div[role="button"][aria-label*="What\'s on your mind"]',
            'div[role="button"]:has-text("What\'s on your mind")',
            'span:has-text("What\'s on your mind")'
        ]

        for selector in selectors:
            try:
                element = page.locator(selector).first
                if element.is_visible(timeout=5000):
                    log(f"Found post box using: {selector}", "DEBUG")
                    return element
            except:
                continue

        return None

    except Exception as e:
        log(f"Error finding post box: {e}", "ERROR")
        return None


def post_to_facebook(content):
    """
    Post content to Facebook

    Args:
        content: Text content to post

    Returns:
        dict: Result with success status and message
    """
    result = {
        'success': False,
        'message': '',
        'error': None
    }

    try:
        log("Starting Facebook post execution", "INFO")
        os.makedirs(BROWSER_DATA_DIR, exist_ok=True)

        with sync_playwright() as p:
            context = p.chromium.launch_persistent_context(
                user_data_dir=BROWSER_DATA_DIR,
                headless=False,
                args=['--disable-blink-features=AutomationControlled', '--start-maximized'],
                timeout=PAGE_LOAD_TIMEOUT
            )

            page = context.pages[0] if context.pages else context.new_page()

            log(f"Navigating to {FACEBOOK_URL}", "INFO")
            page.goto(FACEBOOK_URL, wait_until='domcontentloaded', timeout=PAGE_LOAD_TIMEOUT)
            time.sleep(5)

            save_screenshot(page, "facebook_after_nav")

            if not check_login_status(page):
                result['error'] = 'Not logged in'
                result['message'] = 'Please log in to Facebook manually'
                log(result['message'], "ERROR")
                audit_logger.log_facebook_post(False, content, error=result['error'])
                time.sleep(60)
                context.close()
                return result

            log("Login verified", "INFO")

            # Find post box
            post_box = find_post_box(page)
            if not post_box:
                result['error'] = 'Post box not found'
                result['message'] = 'Could not find post creation box'
                log(result['message'], "ERROR")
                audit_logger.log_facebook_post(False, content, error=result['error'])
                save_screenshot(page, "facebook_no_post_box")
                context.close()
                return result

            # Click post box
            post_box.click()
            log("Clicked post box", "INFO")
            time.sleep(3)

            # Find text area - try multiple selectors
            try:
                text_area_selectors = [
                    'div[role="textbox"][contenteditable="true"]',
                    'div[contenteditable="true"][aria-label*="What\'s on your mind"]',
                    'div[contenteditable="true"]'
                ]

                text_area = None
                for selector in text_area_selectors:
                    try:
                        element = page.locator(selector).first
                        if element.is_visible(timeout=5000):
                            text_area = element
                            log(f"Found text area using: {selector}", "INFO")
                            break
                    except:
                        continue

                if not text_area:
                    raise Exception("Could not find text area")

                text_area.click()
                time.sleep(1)

                # Type content with human-like delays
                log("Typing content with human-like delays...", "INFO")
                for char in content:
                    text_area.type(char, delay=random.uniform(CHAR_DELAY_MIN, CHAR_DELAY_MAX))
                log("Content typed successfully", "INFO")
                time.sleep(2)

                save_screenshot(page, "facebook_after_content")

            except Exception as e:
                result['error'] = f'Error typing content: {str(e)}'
                result['message'] = 'Failed to type content'
                log(result['message'], "ERROR")
                audit_logger.log_facebook_post(False, content, error=result['error'])
                save_screenshot(page, "facebook_typing_error")
                context.close()
                return result

            # Find and click Post button - try multiple selectors
            try:
                # Wait a moment for any animations to complete
                time.sleep(2)

                post_button_selectors = [
                    'div[aria-label="Post"]',
                    'div[role="button"]:has-text("Post")',
                    'div:text("Post")',
                    '[role="button"]:has-text("Post")'
                ]

                post_clicked = False
                post_button = None

                for selector in post_button_selectors:
                    try:
                        btn = page.locator(selector).first
                        if btn.is_visible(timeout=5000):
                            post_button = btn
                            log(f"Found Post button using: {selector}", "INFO")
                            break
                    except Exception as e:
                        log(f"Post selector {selector} failed: {e}", "DEBUG")
                        continue

                if not post_button:
                    # Try finding button by aria-label directly
                    try:
                        post_button = page.get_by_role("button", name="Post")
                        if post_button.is_visible(timeout=5000):
                            log(f"Found Post button via get_by_role", "INFO")
                    except Exception as e:
                        log(f"get_by_role Post search failed: {e}", "DEBUG")

                if post_button:
                    # Try multiple click methods
                    try:
                        # Method 1: JavaScript click
                        page.evaluate("(element) => element.click()", post_button.element_handle())
                        log("Clicked Post using JavaScript", "INFO")
                        post_clicked = True
                    except Exception as e:
                        log(f"JavaScript click failed: {e}", "DEBUG")
                        try:
                            # Method 2: Force click
                            post_button.click(force=True)
                            log("Clicked Post using force click", "INFO")
                            post_clicked = True
                        except Exception as e2:
                            log(f"Force click failed: {e2}", "DEBUG")
                            try:
                                # Method 3: Regular click
                                post_button.click()
                                log("Clicked Post using regular click", "INFO")
                                post_clicked = True
                            except Exception as e3:
                                log(f"Regular click failed: {e3}", "DEBUG")

                if post_clicked:
                    log("Waiting for post to be published...", "INFO")
                    time.sleep(8)
                    save_screenshot(page, "facebook_after_post_click")

                    # Wait for post dialog to close - check if dialog is gone
                    max_wait = 15
                    dialog_closed = False
                    for i in range(max_wait):
                        try:
                            dialog_count = page.locator('div[role="dialog"]').count()
                            if dialog_count == 0:
                                dialog_closed = True
                                log("Post dialog closed - post successful", "INFO")
                                break
                        except:
                            pass
                        time.sleep(1)

                    save_screenshot(page, "facebook_final_check")

                    # Check for success
                    if dialog_closed:
                        result['success'] = True
                        result['message'] = 'Post published successfully'
                        log(result['message'], "SUCCESS")
                        audit_logger.log_facebook_post(True, content)
                    else:
                        # Dialog still open - might not have posted
                        result['success'] = False
                        result['error'] = 'Post dialog did not close'
                        result['message'] = 'Post may not have been published. Please check Facebook manually.'
                        log(result['message'], "WARNING")
                        audit_logger.log_facebook_post(False, content, error=result['error'])
                else:
                    save_screenshot(page, "facebook_no_post_button")
                    result['error'] = 'Post button not found or could not click'
                    result['message'] = 'Could not find or click Post button'
                    log(result['message'], "ERROR")
                    audit_logger.log_facebook_post(False, content, error=result['error'])

            except Exception as e:
                result['error'] = f'Error clicking Post button: {str(e)}'
                result['message'] = 'Failed to click Post button'
                log(result['message'], "ERROR")
                audit_logger.log_facebook_post(False, content, error=result['error'])
                save_screenshot(page, "facebook_post_button_error")

            save_screenshot(page, "facebook_after_post")
            context.close()

    except Exception as e:
        result['error'] = str(e)
        result['message'] = f'Error: {str(e)}'
        log(result['message'], "ERROR")
        audit_logger.log_facebook_post(False, content, error=result['error'])

    return result


if __name__ == '__main__':
    # Test
    test_content = "Test post from AI Employee system! 🤖\n\n#AI #Automation #Testing"
    result = post_to_facebook(test_content)
    print(f"\nResult: {result}")
