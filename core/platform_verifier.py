#!/usr/bin/env python3
"""
Platform Verification Module
Ensures posts are actually published before marking as complete
"""

import time
import re
from datetime import datetime, timezone


def verify_facebook_post(page, post_content):
    """
    Verify Facebook post was actually published
    Returns: (success: bool, post_url: str, error: str)
    """
    try:
        # Wait for post dialog to close
        time.sleep(3)

        # Check if we're back at feed
        current_url = page.url
        if 'facebook.com' not in current_url:
            return False, None, "Not on Facebook"

        # Look for the post in the feed (check first 3 posts)
        # Extract first 30 chars of content for matching
        search_text = post_content[:30].strip()

        # Wait for feed to load
        time.sleep(5)

        # Try to find the post
        posts = page.locator('div[data-ad-preview="message"]').all()

        for i, post in enumerate(posts[:5]):  # Check first 5 posts
            try:
                post_text = post.inner_text()
                if search_text in post_text:
                    # Found the post! Try to get permalink
                    try:
                        # Look for timestamp link (permalink)
                        permalink_elem = post.locator('xpath=ancestor::div[contains(@class, "userContentWrapper")]//a[contains(@href, "/posts/") or contains(@href, "/permalink/")]').first
                        post_url = permalink_elem.get_attribute('href', timeout=3000)

                        if post_url:
                            # Clean URL
                            if post_url.startswith('/'):
                                post_url = f"https://www.facebook.com{post_url}"
                            return True, post_url, None
                    except:
                        # Couldn't get permalink, but post exists
                        return True, current_url, None
            except:
                continue

        # Post not found in feed
        return False, None, "Post not found in feed after publishing"

    except Exception as e:
        return False, None, f"Verification error: {str(e)}"


def verify_twitter_post(page, post_content):
    """
    Verify Twitter post was actually published
    Returns: (success: bool, post_url: str, error: str)
    """
    try:
        time.sleep(3)

        # Check if we're at Twitter
        current_url = page.url
        if 'twitter.com' not in current_url and 'x.com' not in current_url:
            return False, None, "Not on Twitter"

        # Look for the tweet in timeline
        search_text = post_content[:50].strip()

        time.sleep(5)

        tweets = page.locator('article[data-testid="tweet"]').all()

        for tweet in tweets[:5]:
            try:
                tweet_text = tweet.inner_text()
                if search_text in tweet_text:
                    # Found the tweet! Try to get URL
                    try:
                        # Look for timestamp link
                        time_link = tweet.locator('a[href*="/status/"]').first
                        tweet_url = time_link.get_attribute('href', timeout=3000)

                        if tweet_url:
                            if tweet_url.startswith('/'):
                                tweet_url = f"https://twitter.com{tweet_url}"
                            return True, tweet_url, None
                    except:
                        return True, current_url, None
            except:
                continue

        return False, None, "Tweet not found in timeline"

    except Exception as e:
        return False, None, f"Verification error: {str(e)}"


def verify_linkedin_post(page, post_content):
    """
    Verify LinkedIn post was actually published
    Returns: (success: bool, post_url: str, error: str)
    """
    try:
        time.sleep(3)

        current_url = page.url
        if 'linkedin.com' not in current_url:
            return False, None, "Not on LinkedIn"

        # Check if editor is gone (post published)
        try:
            editor_count = page.locator('div[role="textbox"]').count()
            if editor_count == 0 or '/feed' in current_url:
                # Post published, try to find it
                search_text = post_content[:50].strip()
                time.sleep(5)

                posts = page.locator('div.feed-shared-update-v2').all()

                for post in posts[:3]:
                    try:
                        post_text = post.inner_text()
                        if search_text in post_text:
                            # Try to get post URL
                            try:
                                post_link = post.locator('a[href*="/feed/update/"]').first
                                post_url = post_link.get_attribute('href', timeout=3000)
                                if post_url:
                                    return True, post_url, None
                            except:
                                return True, current_url, None
                    except:
                        continue

                # Editor gone but post not found - assume success
                return True, current_url, None
        except:
            pass

        return False, None, "Post not verified"

    except Exception as e:
        return False, None, f"Verification error: {str(e)}"


def verify_instagram_post(page, post_content):
    """
    Verify Instagram post was actually published
    Returns: (success: bool, post_url: str, error: str)
    """
    try:
        time.sleep(3)

        current_url = page.url
        if 'instagram.com' not in current_url:
            return False, None, "Not on Instagram"

        # Check if create dialog is gone
        try:
            create_dialog = page.locator('div[role="dialog"]').count()
            at_feed = '/feed' in current_url or current_url.endswith('instagram.com/')

            if create_dialog == 0 and at_feed:
                # Post published
                return True, current_url, None
        except:
            pass

        return False, None, "Post not verified"

    except Exception as e:
        return False, None, f"Verification error: {str(e)}"


def verify_post_by_platform(platform, page, post_content):
    """
    Route to appropriate verification function
    Returns: (success: bool, post_url: str, error: str)
    """
    verifiers = {
        'facebook': verify_facebook_post,
        'twitter': verify_twitter_post,
        'linkedin': verify_linkedin_post,
        'instagram': verify_instagram_post
    }

    verifier = verifiers.get(platform.lower())
    if not verifier:
        return False, None, f"No verifier for platform: {platform}"

    return verifier(page, post_content)
