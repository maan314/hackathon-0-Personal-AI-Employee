#!/usr/bin/env python3
"""
Twitter/X Executor - Gold Tier
Posts content to Twitter/X automatically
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
BROWSER_DATA_DIR = "./browser_data/twitter"
TWITTER_URL = "https://twitter.com/home"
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


def save_screenshot(page, name_prefix="twitter"):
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
    """Check if logged into Twitter"""
    try:
        time.sleep(3)

        # Check for login indicators
        if '/login' in page.url or '/i/flow/login' in page.url:
            return False

        # Check for tweet box (indicates logged in)
        try:
            tweet_box = page.locator('div[data-testid="tweetTextarea_0"]').first
            if tweet_box.is_visible(timeout=5000):
                return True
        except:
            pass

        return False

    except Exception as e:
        log(f"Error checking login: {e}", "ERROR")
        return False


def find_tweet_box(page):
    """Find the tweet composition box"""
    try:
        time.sleep(3)

        # Try multiple selectors
        selectors = [
            'div[data-testid="tweetTextarea_0"]',
            'div[role="textbox"][aria-label*="Tweet"]',
            'div[role="textbox"][contenteditable="true"]'
        ]

        for selector in selectors:
            try:
                element = page.locator(selector).first
                if element.is_visible(timeout=5000):
                    log(f"Found tweet box using: {selector}", "DEBUG")
                    return element
            except:
                continue

        return None

    except Exception as e:
        log(f"Error finding tweet box: {e}", "ERROR")
        return None


def find_post_button(page):
    """Find the Post/Tweet button"""
    try:
        # Try multiple selectors
        selectors = [
            'button[data-testid="tweetButtonInline"]',
            'button[data-testid="tweetButton"]',
            'div[role="button"]:has-text("Post")',
            'button:has-text("Post")'
        ]

        for selector in selectors:
            try:
                log(f"Trying selector: {selector}", "DEBUG")
                element = page.locator(selector).first
                if element.is_visible(timeout=5000):
                    # Get element details for debugging
                    try:
                        element_html = element.evaluate("el => el.outerHTML")
                        log(f"Found element with {selector}: {element_html[:200]}", "DEBUG")
                    except:
                        pass

                    log(f"Found post button using: {selector}", "DEBUG")
                    return element
            except Exception as e:
                log(f"Selector {selector} failed: {e}", "DEBUG")
                continue

        return None

    except Exception as e:
        log(f"Error finding post button: {e}", "ERROR")
        return None


def post_to_twitter(content):
    """
    Post content to Twitter/X

    Args:
        content: Tweet text (max 280 characters)

    Returns:
        dict: Result with success status and message
    """
    result = {
        'success': False,
        'message': '',
        'error': None
    }

    # Check character limit
    if len(content) > 280:
        result['error'] = 'Content too long'
        result['message'] = f'Tweet exceeds 280 characters ({len(content)} chars)'
        log(result['message'], "WARNING")
        audit_logger.log_twitter_post(False, content, error=result['error'])
        return result

    try:
        log("Starting Twitter post execution", "INFO")
        os.makedirs(BROWSER_DATA_DIR, exist_ok=True)

        with sync_playwright() as p:
            context = p.chromium.launch_persistent_context(
                user_data_dir=BROWSER_DATA_DIR,
                headless=False,
                args=['--disable-blink-features=AutomationControlled', '--start-maximized'],
                timeout=PAGE_LOAD_TIMEOUT
            )

            page = context.pages[0] if context.pages else context.new_page()

            log(f"Navigating to {TWITTER_URL}", "INFO")
            page.goto(TWITTER_URL, wait_until='domcontentloaded', timeout=PAGE_LOAD_TIMEOUT)
            time.sleep(5)

            save_screenshot(page, "twitter_after_nav")

            if not check_login_status(page):
                result['error'] = 'Not logged in'
                result['message'] = 'Please log in to Twitter manually'
                log(result['message'], "ERROR")
                audit_logger.log_twitter_post(False, content, error=result['error'])
                time.sleep(60)
                context.close()
                return result

            log("Login verified", "INFO")

            # Find tweet box
            tweet_box = find_tweet_box(page)
            if not tweet_box:
                result['error'] = 'Tweet box not found'
                result['message'] = 'Could not find tweet composition box'
                log(result['message'], "ERROR")
                audit_logger.log_twitter_post(False, content, error=result['error'])
                save_screenshot(page, "twitter_no_tweet_box")
                context.close()
                return result

            # Click tweet box
            tweet_box.click()
            time.sleep(1)

            # Type content with human-like delays
            try:
                log("Typing tweet with human-like delays...", "INFO")

                # Type character by character with random delays
                for char in content:
                    tweet_box.type(char, delay=random.uniform(CHAR_DELAY_MIN, CHAR_DELAY_MAX))

                log("Tweet typed successfully", "INFO")
                time.sleep(2)

                save_screenshot(page, "twitter_after_content")

            except Exception as e:
                result['error'] = f'Error typing content: {str(e)}'
                result['message'] = 'Failed to type tweet'
                log(result['message'], "ERROR")
                audit_logger.log_twitter_post(False, content, error=result['error'])
                save_screenshot(page, "twitter_typing_error")
                context.close()
                return result

            # Find and click Post button
            post_button = find_post_button(page)
            if not post_button:
                result['error'] = 'Post button not found'
                result['message'] = 'Could not find Post button'
                log(result['message'], "ERROR")
                audit_logger.log_twitter_post(False, content, error=result['error'])
                save_screenshot(page, "twitter_no_post_button")
                context.close()
                return result

            # Check if button is enabled
            try:
                is_disabled = post_button.is_disabled()
                log(f"Post button disabled state: {is_disabled}", "DEBUG")

                if is_disabled:
                    log("Post button is disabled, waiting for it to enable...", "INFO")
                    time.sleep(2)
            except Exception as e:
                log(f"Could not check button state: {e}", "DEBUG")

            # Click Post button with multiple methods
            try:
                post_clicked = False

                # Method 1: Try keyboard shortcut (Ctrl+Enter) - most reliable
                try:
                    log("Attempting keyboard shortcut (Ctrl+Enter)...", "INFO")
                    page.keyboard.press("Control+Enter")
                    time.sleep(3)

                    # Check if compose box started closing - wait longer
                    try:
                        page.locator('div[data-testid="tweetTextarea_0"]').first.wait_for(state='hidden', timeout=10000)
                        log("Keyboard shortcut succeeded - compose box closing", "INFO")
                        post_clicked = True
                    except:
                        log("Keyboard shortcut did not close compose box within 10 seconds", "DEBUG")
                except Exception as e:
                    log(f"Keyboard shortcut failed: {e}", "DEBUG")

                # If keyboard shortcut didn't work, try click methods
                if not post_clicked:
                    click_methods = [
                        ("regular click", lambda: post_button.click()),
                        ("force click", lambda: post_button.click(force=True)),
                        ("JavaScript click", lambda: page.evaluate("(element) => element.click()", post_button.element_handle()))
                    ]

                    for method_name, click_func in click_methods:
                        if post_clicked:
                            break

                        try:
                            log(f"Attempting {method_name}...", "INFO")
                            click_func()
                            time.sleep(2)

                            # Check if compose box started closing
                            try:
                                page.locator('div[data-testid="tweetTextarea_0"]').first.wait_for(state='hidden', timeout=3000)
                                log(f"{method_name} succeeded - compose box closing", "INFO")
                                post_clicked = True
                            except:
                                log(f"{method_name} did not trigger post", "DEBUG")

                        except Exception as e:
                            log(f"{method_name} failed: {e}", "DEBUG")

                if post_clicked:
                    log("Waiting for tweet to be posted...", "INFO")

                    # Wait for the compose box to disappear (indicates tweet was posted)
                    compose_closed = False
                    try:
                        page.locator('div[data-testid="tweetTextarea_0"]').first.wait_for(state='hidden', timeout=20000)
                        log("Tweet compose box closed - tweet posted", "DEBUG")
                        compose_closed = True
                    except:
                        log("Compose box did not close within timeout", "WARNING")

                    if compose_closed:
                        result['success'] = True
                        result['message'] = 'Tweet posted successfully'
                        log(result['message'], "SUCCESS")
                        audit_logger.log_twitter_post(True, content)
                    else:
                        # Compose box still visible - post may have failed
                        result['error'] = 'Tweet post verification failed'
                        result['message'] = 'Compose box did not close after posting'
                        log(result['message'], "ERROR")
                        audit_logger.log_twitter_post(False, content, error=result['error'])
                        save_screenshot(page, "twitter_compose_not_closed")

            except Exception as e:
                result['error'] = f'Error clicking Post button: {str(e)}'
                result['message'] = 'Failed to click Post button'
                log(result['message'], "ERROR")
                audit_logger.log_twitter_post(False, content, error=result['error'])
                save_screenshot(page, "twitter_post_error")

            save_screenshot(page, "twitter_after_post")
            context.close()

    except Exception as e:
        result['error'] = str(e)
        result['message'] = f'Error: {str(e)}'
        log(result['message'], "ERROR")
        audit_logger.log_twitter_post(False, content, error=result['error'])

    return result


def generate_twitter_summary():
    """
    Generate summary of Twitter activity

    Returns:
        str: Summary report
    """
    try:
        summary = audit_logger.get_daily_summary()

        if 'twitter' not in summary['by_platform']:
            return "No Twitter activity today."

        stats = summary['by_platform']['twitter']

        report = "=" * 50 + "\n"
        report += "TWITTER ACTIVITY SUMMARY\n"
        report += "=" * 50 + "\n"
        report += f"Total Tweets: {stats['total']}\n"
        report += f"Successful: {stats['success']}\n"
        report += f"Failed: {stats['failed']}\n"
        report += f"Success Rate: {(stats['success']/stats['total']*100) if stats['total'] > 0 else 0:.1f}%\n"
        report += "=" * 50 + "\n"

        return report

    except Exception as e:
        return f"Error generating summary: {e}"


if __name__ == '__main__':
    # Test
    test_content = "Test tweet from AI Employee system! 🤖\n\n#AI #Automation #Testing"

    if len(test_content) <= 280:
        result = post_to_twitter(test_content)
        print(f"\nResult: {result}")
    else:
        print(f"Test content too long: {len(test_content)} characters")

    # Generate summary
    print("\n" + generate_twitter_summary())
