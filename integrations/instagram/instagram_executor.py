#!/usr/bin/env python3
"""
Instagram Executor - Gold Tier
Posts content to Instagram automatically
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
BROWSER_DATA_DIR = "./browser_data/instagram"
INSTAGRAM_URL = "https://www.instagram.com/"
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


def save_screenshot(page, name_prefix="instagram"):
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
    """Check if logged into Instagram"""
    try:
        time.sleep(3)

        # Check for login indicators
        login_indicators = [
            'input[name="username"]',
            'input[name="password"]',
            'button[type="submit"]:has-text("Log in")'
        ]

        for selector in login_indicators:
            if page.locator(selector).count() > 0:
                return False

        # Check URL
        if '/accounts/login' in page.url:
            return False

        return True

    except Exception as e:
        log(f"Error checking login: {e}", "ERROR")
        return False


def find_create_button(page):
    """Find the Create/New Post button"""
    try:
        time.sleep(3)

        # Try multiple selectors for Create button
        selectors = [
            'svg[aria-label="New post"]',
            'a[href="#"]:has(svg[aria-label="New post"])',
            'div[role="menuitem"]:has-text("Create")',
            'svg[aria-label="Create"]'
        ]

        for selector in selectors:
            try:
                element = page.locator(selector).first
                if element.is_visible(timeout=5000):
                    log(f"Found create button using: {selector}", "DEBUG")
                    return element
            except:
                continue

        return None

    except Exception as e:
        log(f"Error finding create button: {e}", "ERROR")
        return None


def post_to_instagram(content, image_path=None):
    """
    Post content to Instagram

    Note: Instagram requires images for posts. Text-only posts not supported.
    This is a placeholder for future image posting capability.

    Args:
        content: Caption text
        image_path: Path to image file (required for Instagram)

    Returns:
        dict: Result with success status and message
    """
    result = {
        'success': False,
        'message': '',
        'error': None
    }

    if not image_path:
        result['error'] = 'Image required'
        result['message'] = 'Instagram requires an image for posts. Text-only posts not supported.'
        log(result['message'], "WARNING")
        audit_logger.log_instagram_post(False, content, error=result['error'])
        return result

    try:
        log("Starting Instagram post execution", "INFO")
        os.makedirs(BROWSER_DATA_DIR, exist_ok=True)

        with sync_playwright() as p:
            context = p.chromium.launch_persistent_context(
                user_data_dir=BROWSER_DATA_DIR,
                headless=False,
                args=['--disable-blink-features=AutomationControlled', '--start-maximized'],
                timeout=PAGE_LOAD_TIMEOUT
            )

            page = context.pages[0] if context.pages else context.new_page()

            log(f"Navigating to {INSTAGRAM_URL}", "INFO")
            page.goto(INSTAGRAM_URL, wait_until='domcontentloaded', timeout=PAGE_LOAD_TIMEOUT)
            time.sleep(5)

            save_screenshot(page, "instagram_after_nav")

            if not check_login_status(page):
                result['error'] = 'Not logged in'
                result['message'] = 'Please log in to Instagram manually'
                log(result['message'], "ERROR")
                audit_logger.log_instagram_post(False, content, error=result['error'])
                time.sleep(60)
                context.close()
                return result

            log("Login verified", "INFO")

            # Find Create button
            create_button = find_create_button(page)
            if not create_button:
                result['error'] = 'Create button not found'
                result['message'] = 'Could not find Create/New Post button'
                log(result['message'], "ERROR")
                audit_logger.log_instagram_post(False, content, error=result['error'])
                save_screenshot(page, "instagram_no_create_button")
                context.close()
                return result

            # Click Create button
            create_button.click()
            log("Clicked Create button", "INFO")
            time.sleep(3)

            # Upload image
            try:
                # Look for file input
                file_input = page.locator('input[type="file"]').first
                file_input.set_input_files(image_path)
                log(f"Uploaded image: {image_path}", "INFO")
                time.sleep(5)

                save_screenshot(page, "instagram_after_upload")

                # Click Next - try multiple selectors (first Next button)
                next_clicked = False
                next_selectors = [
                    'button:has-text("Next")',
                    'button >> text="Next"',
                    'div[role="button"]:has-text("Next")',
                    'button[type="button"]:has-text("Next")'
                ]

                for selector in next_selectors:
                    try:
                        next_button = page.locator(selector).first
                        if next_button.is_visible(timeout=5000):
                            next_button.click()
                            log(f"Clicked first Next using: {selector}", "INFO")
                            next_clicked = True
                            time.sleep(3)
                            break
                    except:
                        continue

                if not next_clicked:
                    raise Exception("Could not find first Next button")

                save_screenshot(page, "instagram_after_first_next")

                # Click Next again (filters page) - wait for it to be ready
                next_clicked_2 = False
                for selector in next_selectors:
                    try:
                        next_button_2 = page.locator(selector).first
                        if next_button_2.is_visible(timeout=5000):
                            next_button_2.click()
                            log(f"Clicked second Next using: {selector}", "INFO")
                            next_clicked_2 = True
                            time.sleep(3)
                            break
                    except:
                        continue

                if not next_clicked_2:
                    raise Exception("Could not find second Next button")

                save_screenshot(page, "instagram_after_second_next")

                # Add caption - try multiple selectors
                caption_selectors = [
                    'textarea[aria-label*="caption"]',
                    'textarea[aria-label*="Write a caption"]',
                    'textarea[placeholder*="caption"]',
                    'div[contenteditable="true"][aria-label*="caption"]'
                ]

                caption_area = None
                for selector in caption_selectors:
                    try:
                        element = page.locator(selector).first
                        if element.is_visible(timeout=5000):
                            caption_area = element
                            log(f"Found caption area using: {selector}", "INFO")
                            break
                    except:
                        continue

                if not caption_area:
                    raise Exception("Could not find caption textarea")

                caption_area.click()
                time.sleep(1)

                log("Typing caption with human-like delays...", "INFO")
                for char in content:
                    caption_area.type(char, delay=random.uniform(CHAR_DELAY_MIN, CHAR_DELAY_MAX))
                log("Caption typed successfully", "INFO")
                time.sleep(2)

                save_screenshot(page, "instagram_after_caption")

                # Click Share - try multiple selectors
                share_selectors = [
                    'button:has-text("Share")',
                    'div[role="button"]:has-text("Share")',
                    'button >> text="Share"',
                    'button:text("Share")',
                    'div:text("Share")',
                    '[role="button"]:has-text("Share")'
                ]

                share_clicked = False
                for selector in share_selectors:
                    try:
                        share_button = page.locator(selector).first
                        if share_button.is_visible(timeout=5000):
                            share_button.click()
                            log(f"Clicked Share using: {selector}", "INFO")
                            share_clicked = True
                            break
                    except Exception as e:
                        log(f"Share selector {selector} failed: {e}", "DEBUG")
                        continue

                if not share_clicked:
                    # Try finding any button with "Share" text as last resort
                    try:
                        all_buttons = page.locator('button, div[role="button"]').all()
                        for btn in all_buttons:
                            if btn.is_visible() and 'share' in btn.inner_text().lower():
                                btn.click()
                                log(f"Clicked Share button via text search", "INFO")
                                share_clicked = True
                                break
                    except Exception as e:
                        log(f"Fallback Share search failed: {e}", "DEBUG")

                if not share_clicked:
                    save_screenshot(page, "instagram_no_share_button")
                    raise Exception("Could not find Share button")

                time.sleep(5)
                save_screenshot(page, "instagram_after_share_click")

                # Wait for post to be published - look for success indicators
                log("Waiting for post to be published...", "INFO")
                time.sleep(10)

                # Look for success indicators
                try:
                    # Check for success messages or dialog closure
                    success_found = False

                    # Try to find success notification
                    success_indicators = [
                        'text="Your post has been shared"',
                        'text="Post shared"',
                        'text="Shared"',
                        'svg[aria-label="Animated checkmark"]'
                    ]

                    for indicator in success_indicators:
                        try:
                            if page.locator(indicator).is_visible(timeout=3000):
                                success_found = True
                                log(f"Found success indicator: {indicator}", "INFO")
                                break
                        except:
                            continue

                    if success_found:
                        result['success'] = True
                        result['message'] = 'Post published successfully'
                        log(result['message'], "SUCCESS")
                        audit_logger.log_instagram_post(True, content)
                        time.sleep(3)
                    else:
                        # Wait for dialog to close
                        log("Waiting for upload dialog to close...", "INFO")
                        time.sleep(15)

                        save_screenshot(page, "instagram_final_check")

                        # Check if dialog is gone and we're back at feed
                        current_url = page.url
                        log(f"Current URL: {current_url}", "INFO")

                        create_dialog_gone = page.locator('div[role="dialog"]').count() == 0
                        at_feed = current_url == INSTAGRAM_URL or '/feed' in current_url or current_url.endswith('instagram.com/')

                        if create_dialog_gone and at_feed:
                            result['success'] = True
                            result['message'] = 'Post published successfully'
                            log(result['message'], "SUCCESS")
                            audit_logger.log_instagram_post(True, content)
                        else:
                            # Keep browser open for manual verification
                            log("Post status unclear. Keeping browser open for 30 seconds for manual verification...", "WARNING")
                            save_screenshot(page, "instagram_needs_verification")
                            time.sleep(30)

                            # Final check
                            current_url = page.url
                            create_dialog_gone = page.locator('div[role="dialog"]').count() == 0
                            at_feed = current_url == INSTAGRAM_URL or '/feed' in current_url or current_url.endswith('instagram.com/')

                            if create_dialog_gone and at_feed:
                                result['success'] = True
                                result['message'] = 'Post published successfully (verified after delay)'
                                log(result['message'], "SUCCESS")
                                audit_logger.log_instagram_post(True, content)
                            else:
                                result['success'] = False
                                result['error'] = 'Post verification failed'
                                result['message'] = 'Could not verify post was published. Please check Instagram manually.'
                                log(result['message'], "ERROR")
                                audit_logger.log_instagram_post(False, content, error=result['error'])

                except Exception as e:
                    log(f"Error during post verification: {e}", "ERROR")
                    result['success'] = False
                    result['error'] = f'Verification error: {str(e)}'
                    result['message'] = 'Failed to verify post publication'
                    audit_logger.log_instagram_post(False, content, error=result['error'])

            except Exception as e:
                result['error'] = f'Error during posting: {str(e)}'
                result['message'] = 'Failed to complete post'
                log(result['message'], "ERROR")
                audit_logger.log_instagram_post(False, content, error=result['error'])
                save_screenshot(page, "instagram_posting_error")

            save_screenshot(page, "instagram_after_post")
            context.close()

    except Exception as e:
        result['error'] = str(e)
        result['message'] = f'Error: {str(e)}'
        log(result['message'], "ERROR")
        audit_logger.log_instagram_post(False, content, error=result['error'])

    return result


def generate_instagram_summary():
    """
    Generate summary of Instagram activity

    Returns:
        str: Summary report
    """
    try:
        summary = audit_logger.get_daily_summary()

        if 'instagram' not in summary['by_platform']:
            return "No Instagram activity today."

        stats = summary['by_platform']['instagram']

        report = "=" * 50 + "\n"
        report += "INSTAGRAM ACTIVITY SUMMARY\n"
        report += "=" * 50 + "\n"
        report += f"Total Posts: {stats['total']}\n"
        report += f"Successful: {stats['success']}\n"
        report += f"Failed: {stats['failed']}\n"
        report += f"Success Rate: {(stats['success']/stats['total']*100) if stats['total'] > 0 else 0:.1f}%\n"
        report += "=" * 50 + "\n"

        return report

    except Exception as e:
        return f"Error generating summary: {e}"


if __name__ == '__main__':
    # Test (requires image)
    print("Instagram Executor - Requires image for posting")
    print("Usage: post_to_instagram(caption, image_path)")

    # Generate summary
    print("\n" + generate_instagram_summary())
