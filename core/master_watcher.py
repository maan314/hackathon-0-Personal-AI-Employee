#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Master Watcher - STRICT WORKFLOW ENFORCED
Mandatory Pipeline: Inbox → Needs_Approval → Needs_Action → Approved → Done
NO DUPLICATE PROCESSING. FULL VERIFICATION. PRODUCTION READY.
"""

import os
import sys
import time
import json
import shutil
import random
import re
import requests
import hashlib
from datetime import datetime, timezone, timedelta
from pathlib import Path
from playwright.sync_api import sync_playwright, TimeoutError as PlaywrightTimeout
from PIL import Image, ImageDraw, ImageFont
from openai import OpenAI
from google.oauth2.credentials import Credentials
from google_auth_oauthlib.flow import InstalledAppFlow
from google.auth.transport.requests import Request
from googleapiclient.discovery import build
import pickle
import base64
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart

# Import strict workflow modules
from workflow_manager import TaskTracker, create_task_log, validate_file_format, move_file_with_state
from platform_verifier import verify_post_by_platform

# Fix encoding for Windows console
if sys.platform == 'win32':
    import io
    sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', errors='replace')
    sys.stderr = io.TextIOWrapper(sys.stderr.buffer, encoding='utf-8', errors='replace')


# ============================================================================
# CONFIGURATION
# ============================================================================

# Folders - STRICT WORKFLOW
INBOX_FOLDER = "AI_Employee_Vault/Inbox"
NEEDS_APPROVAL_FOLDER = "AI_Employee_Vault/Needs_Approval"
NEEDS_ACTION_FOLDER = "AI_Employee_Vault/Needs_Action"
APPROVED_FOLDER = "AI_Employee_Vault/Approved"
DONE_FOLDER = "AI_Employee_Vault/Done"
ERRORS_FOLDER = "AI_Employee_Vault/Errors"
SCHEDULED_FOLDER = "AI_Employee_Vault/Scheduled"
IMAGES_FOLDER = "AI_Employee_Vault/Generated_Images"
LOGS_FOLDER = "Logs"
TASK_LOGS_FOLDER = "AI_Employee_Vault/Task_Logs"
DASHBOARD_FILE = "AI_Employee_Vault/Dashboard.md"

# Initialize Task Tracker
task_tracker = TaskTracker()

# OpenAI Configuration
OPENAI_API_KEY = os.getenv("OPENAI_API_KEY", "")

# Gmail Configuration
GMAIL_SCOPES = ['https://www.googleapis.com/auth/gmail.send']
GMAIL_CREDENTIALS_FILE = 'credentials.json'
GMAIL_TOKEN_FILE = 'gmail_token.pickle'

# Browser - Multi-Platform Support
BROWSER_DATA_DIR_LINKEDIN = "./browser_data/linkedin"
BROWSER_DATA_DIR_FACEBOOK = "./browser_data/facebook"
BROWSER_DATA_DIR_INSTAGRAM = "./browser_data/instagram"
BROWSER_DATA_DIR_TWITTER = "./browser_data/twitter"
LINKEDIN_URL = "https://www.linkedin.com/feed/"
FACEBOOK_URL = "https://www.facebook.com/"
INSTAGRAM_URL = "https://www.instagram.com/"
TWITTER_URL = "https://twitter.com/home"
DEBUG_SCREENSHOTS_DIR = "debug_screenshots"

# Timing
INBOX_CHECK_INTERVAL = 5  # Check inbox every 5 seconds
TASK_CHECK_INTERVAL = 10  # Check for tasks every 10 seconds
MIN_DELAY = 3
MAX_DELAY = 10
CHAR_DELAY_MIN = 0.05
CHAR_DELAY_MAX = 0.15
PAGE_LOAD_TIMEOUT = 60000
ELEMENT_WAIT_TIMEOUT = 15000

# Error Recovery
MAX_RETRIES = 2  # Max 2 retries per task
RETRY_DELAY = 10  # seconds
ERROR_THRESHOLD = 5  # Max consecutive errors before degradation

# Tracking - DEPRECATED (using TaskTracker now)
processed_inbox_files = set()
processed_task_files = set()
consecutive_errors = 0
degraded_mode = False


# ============================================================================
# UTILITY FUNCTIONS
# ============================================================================

def get_timestamp():
    """Get current timestamp in readable format"""
    return datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M:%S")


def get_iso_timestamp():
    """Get current timestamp in ISO 8601 format"""
    return datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


def get_date_string():
    """Get current date string"""
    return datetime.now(timezone.utc).strftime("%Y-%m-%d")


def log(message, level="INFO"):
    """Print and log message"""
    timestamp = get_timestamp()
    log_entry = f"[{timestamp}] [{level}] {message}"
    print(log_entry)

    # Also write to master log
    try:
        os.makedirs(LOGS_FOLDER, exist_ok=True)
        with open(os.path.join(LOGS_FOLDER, "master_watcher.log"), 'a', encoding='utf-8') as f:
            f.write(log_entry + '\n')
    except Exception as e:
        print(f"Warning: Failed to write log: {e}")


def handle_error(error, context=""):
    """
    Handle errors with retry logic and degradation

    Args:
        error: Exception object
        context: Context description
    """
    global consecutive_errors, degraded_mode

    consecutive_errors += 1
    log(f"Error in {context}: {str(error)}", "ERROR")

    if consecutive_errors >= ERROR_THRESHOLD:
        degraded_mode = True
        log(f"Entering degraded mode after {consecutive_errors} consecutive errors", "WARNING")

    return consecutive_errors


def reset_error_count():
    """Reset error counter on successful operation"""
    global consecutive_errors, degraded_mode

    if consecutive_errors > 0:
        log(f"Resetting error count (was {consecutive_errors})", "INFO")
        consecutive_errors = 0

    if degraded_mode:
        degraded_mode = False
        log("Exiting degraded mode - system recovered", "INFO")


# ============================================================================
# STRICT WORKFLOW FUNCTIONS
# ============================================================================

def generate_task_id_from_file(filepath):
    """Generate unique TASK_ID from file content"""
    try:
        with open(filepath, 'r', encoding='utf-8') as f:
            content = f.read()

        # Check if file already has TASK_ID
        task_id_match = re.search(r'TASK_ID:\s*(.+)', content)
        if task_id_match:
            return task_id_match.group(1).strip(), content

        # Generate new TASK_ID
        content_hash = hashlib.md5(content.encode()).hexdigest()[:8]
        timestamp = datetime.now(timezone.utc).strftime("%Y%m%d_%H%M%S")
        task_id = f"TASK_{timestamp}_{content_hash}"

        # Add TASK_ID to file content
        new_content = f"TASK_ID: {task_id}\n{content}"

        with open(filepath, 'w', encoding='utf-8') as f:
            f.write(new_content)

        return task_id, new_content

    except Exception as e:
        log(f"Error generating TASK_ID: {e}", "ERROR")
        return None, None


def check_if_already_processed(task_id):
    """Check if TASK_ID already processed - LOOP PREVENTION"""
    # Check tracker
    if task_tracker.is_processed(task_id):
        return True

    # Check if log file exists
    log_file = os.path.join(LOGS_FOLDER, f"{task_id}.md")
    if os.path.exists(log_file):
        return True

    return False


def check_file_completed_status(filepath):
    """Check if file has STATUS: COMPLETED marker"""
    try:
        with open(filepath, 'r', encoding='utf-8') as f:
            content = f.read()

        if "STATUS: COMPLETED" in content:
            return True

        return False
    except:
        return False


def mark_file_completed(filepath):
    """Add STATUS: COMPLETED to file"""
    try:
        with open(filepath, 'r', encoding='utf-8') as f:
            content = f.read()

        if "STATUS: COMPLETED" not in content:
            content = f"STATUS: COMPLETED\n{content}"
            with open(filepath, 'w', encoding='utf-8') as f:
                f.write(content)

        return True
    except Exception as e:
        log(f"Error marking file completed: {e}", "ERROR")
        return False


def create_task_log_file(task_id, platform, status, post_url=None, error=None):
    """Create detailed log file in /Logs/{TASK_ID}.md"""
    os.makedirs(LOGS_FOLDER, exist_ok=True)

    log_file = os.path.join(LOGS_FOLDER, f"{task_id}.md")

    log_content = f"""# Task Log: {task_id}

## Task Information
- **Task ID**: {task_id}
- **Platform**: {platform}
- **Status**: {status}
- **Timestamp**: {datetime.now(timezone.utc).isoformat()}

## Result
"""

    if status == "SUCCESS":
        log_content += f"- **Post URL**: {post_url or 'N/A'}\n"
        log_content += f"- **Completed At**: {datetime.now(timezone.utc).isoformat()}\n"
    else:
        log_content += f"- **Error**: {error or 'Unknown error'}\n"
        log_content += f"- **Failed At**: {datetime.now(timezone.utc).isoformat()}\n"

    log_content += f"\n## Workflow\n"
    log_content += f"Inbox → Needs_Approval → Needs_Action → Approved → Done\n"

    with open(log_file, 'w', encoding='utf-8') as f:
        f.write(log_content)

    log(f"Created task log: {log_file}", "INFO")
    return log_file


# ============================================================================
# SCHEDULING & AUTO-POST GENERATION
# ============================================================================

def parse_schedule_info(content):
    """
    Parse scheduling information from file content
    Looks for patterns like:
    - SCHEDULE: 2026-03-20 14:30
    - POST_DATE: March 20, 2026
    - POST_TIME: 2:30 PM
    - SCHEDULE_DATE: 2026-03-20
    - SCHEDULE_TIME: 14:30
    """
    schedule_info = {
        'scheduled_time': None,
        'is_immediate': False,
        'is_scheduled': False
    }

    # Check for immediate schedule
    if re.search(r'SCHEDULE:\s*immediate', content, re.IGNORECASE):
        schedule_info['is_immediate'] = True
        schedule_info['scheduled_time'] = datetime.now(timezone.utc)
        return schedule_info

    # Pattern 1: SCHEDULE: 2026-03-20 14:30
    match = re.search(r'SCHEDULE:\s*(\d{4}-\d{2}-\d{2})\s+(\d{1,2}):(\d{2})', content, re.IGNORECASE)
    if match:
        try:
            date_str, hour, minute = match.groups()
            scheduled_time = datetime.strptime(f"{date_str} {hour}:{minute}", "%Y-%m-%d %H:%M")
            scheduled_time = scheduled_time.replace(tzinfo=timezone.utc)
            schedule_info['scheduled_time'] = scheduled_time
            schedule_info['is_scheduled'] = True
            return schedule_info
        except:
            pass

    # Pattern 2: SCHEDULE_DATE and SCHEDULE_TIME
    date_match = re.search(r'SCHEDULE_DATE:\s*(\d{4}-\d{2}-\d{2})', content, re.IGNORECASE)
    time_match = re.search(r'SCHEDULE_TIME:\s*(\d{1,2}):(\d{2})', content, re.IGNORECASE)
    if date_match and time_match:
        try:
            date_str = date_match.group(1)
            hour, minute = time_match.groups()
            scheduled_time = datetime.strptime(f"{date_str} {hour}:{minute}", "%Y-%m-%d %H:%M")
            scheduled_time = scheduled_time.replace(tzinfo=timezone.utc)
            schedule_info['scheduled_time'] = scheduled_time
            schedule_info['is_scheduled'] = True
            return schedule_info
        except:
            pass

    # Pattern 3: POST_DATE with month name
    match = re.search(r'POST_DATE:\s*(\w+)\s+(\d{1,2}),?\s+(\d{4})', content, re.IGNORECASE)
    if match:
        try:
            month_str, day, year = match.groups()
            date_str = f"{day} {month_str} {year}"
            parsed_date = datetime.strptime(date_str, "%d %B %Y")

            # Check for POST_TIME
            time_match = re.search(r'POST_TIME:\s*(\d{1,2}):(\d{2})\s*(AM|PM|am|pm)?', content, re.IGNORECASE)
            if time_match:
                hour, minute, ampm = time_match.groups()
                hour = int(hour)
                minute = int(minute)
                if ampm and ampm.upper() == 'PM' and hour != 12:
                    hour += 12
                elif ampm and ampm.upper() == 'AM' and hour == 12:
                    hour = 0
                parsed_date = parsed_date.replace(hour=hour, minute=minute)

            scheduled_time = parsed_date.replace(tzinfo=timezone.utc)
            schedule_info['scheduled_time'] = scheduled_time
            schedule_info['is_scheduled'] = True
            return schedule_info
        except:
            pass

    return schedule_info


def extract_topic_and_content(content):
    """Extract topic and content from file"""
    topic = ""
    post_content = ""

    # Look for TOPIC field
    topic_match = re.search(r'TOPIC:\s*(.+?)(?:\n|$)', content, re.IGNORECASE)
    if topic_match:
        topic = topic_match.group(1).strip()

    # Look for TITLE field
    if not topic:
        title_match = re.search(r'TITLE:\s*(.+?)(?:\n|$)', content, re.IGNORECASE)
        if title_match:
            topic = title_match.group(1).strip()

    # Extract content sections
    if "--- CORE MESSAGE ---" in content:
        post_content = content.split('--- CORE MESSAGE ---')[1].split('---')[0].strip()
    elif "## Content" in content:
        post_content = content.split('## Content')[1].split('##')[0].strip()
    elif "CONTENT:" in content:
        post_content = content.split('CONTENT:')[1].split('\n\n')[0].strip()

    return topic, post_content


def generate_linkedin_post(topic, content=""):
    """Generate a LinkedIn post from topic"""
    if not topic:
        return None

    # If content exists, use it as base
    if content:
        post_content = content
    else:
        # Generate engaging post from topic
        post_content = f"Exploring: {topic}\n\n"
        post_content += f"Key insights on {topic}:\n"
        post_content += f"• Understanding the fundamentals\n"
        post_content += f"• Real-world applications\n"
        post_content += f"• Future implications\n\n"
        post_content += f"What's your take on {topic}?"

    # Add hashtags
    hashtags = "\n\n#AI #Automation #AIEngineering #DigitalEmployee #MachineLearning #ArtificialIntelligence #TechInnovation #FutureOfWork #AIWorkforce #AutonomousSystems #AIAgent #LLM #ProductivityTools #AITools #TechLeadership #Innovation #SoftwareEngineering #AIResearch #BuildInPublic #TechCommunity"

    return post_content + hashtags


def create_scheduled_post_file(filename, topic, content, scheduled_time, image_path=None):
    """Create a scheduled post file"""
    try:
        os.makedirs(SCHEDULED_FOLDER, exist_ok=True)

        scheduled_filename = f"scheduled_{filename}"
        scheduled_path = os.path.join(SCHEDULED_FOLDER, scheduled_filename)

        timestamp = get_iso_timestamp()
        scheduled_timestamp = scheduled_time.isoformat()

        image_info = f"\nIMAGE_PATH: {image_path}" if image_path else ""

        post_content = f"""TASK_ID: auto_generated_{int(time.time())}
TASK_TYPE: linkedin_post
PLATFORM: linkedin
ACTION: create_optimize_post_execute
EXECUTE: false
PRIORITY: medium
BRAND_MODE: ai_engineer
TONE: professional_insightful
AUTO_OPTIMIZE: true
ADD_HASHTAGS: true
SCHEDULE: {scheduled_timestamp}
CREATED_AT: {timestamp}
ORIGINAL_FILE: {filename}{image_info}

--- TOPIC ---
{topic}

--- CORE MESSAGE ---

{content}
"""

        with open(scheduled_path, 'w', encoding='utf-8') as f:
            f.write(post_content)

        log(f"Created scheduled post: {scheduled_filename} (scheduled for {scheduled_timestamp})", "INFO")
        return scheduled_path

    except Exception as e:
        log(f"Error creating scheduled post: {e}", "ERROR")
        return None


def check_scheduled_posts():
    """Check if any scheduled posts are ready to execute"""
    try:
        if not os.path.exists(SCHEDULED_FOLDER):
            return

        files = [f for f in os.listdir(SCHEDULED_FOLDER)
                if f.endswith('.txt') and f.startswith('scheduled_')]

        current_time = datetime.now(timezone.utc)

        for filename in files:
            filepath = os.path.join(SCHEDULED_FOLDER, filename)

            try:
                with open(filepath, 'r', encoding='utf-8') as f:
                    content = f.read()

                # Extract scheduled time
                schedule_match = re.search(r'SCHEDULE:\s*(\d{4}-\d{2}-\d{2}T\d{2}:\d{2}:\d{2})', content)
                if not schedule_match:
                    continue

                scheduled_time_str = schedule_match.group(1)
                scheduled_time = datetime.fromisoformat(scheduled_time_str.replace('Z', '+00:00'))

                # Check if time has arrived
                if current_time >= scheduled_time:
                    log(f"Scheduled post ready: {filename}", "INFO")

                    # Move to Needs_Action
                    original_filename = re.search(r'ORIGINAL_FILE:\s*(.+?)(?:\n|$)', content)
                    if original_filename:
                        new_filename = original_filename.group(1).strip()
                    else:
                        new_filename = filename.replace('scheduled_', '')

                    dest_path = os.path.join(NEEDS_ACTION_FOLDER, new_filename)
                    os.makedirs(NEEDS_ACTION_FOLDER, exist_ok=True)
                    shutil.move(filepath, dest_path)

                    processed_inbox_files.add(new_filename)
                    log(f"Moved scheduled post to Needs_Action: {new_filename}", "INFO")

            except Exception as e:
                log(f"Error processing scheduled post {filename}: {e}", "ERROR")

    except Exception as e:
        log(f"Error checking scheduled posts: {e}", "ERROR")


# ============================================================================
# IMAGE GENERATION
# ============================================================================

def get_platform_image_specs(platform):
    """Get image specifications for each platform"""
    specs = {
        'linkedin': {
            'size': '1792x1024',  # 16:9 landscape
            'ratio': '16:9',
            'width': 1792,
            'height': 1024,
            'description': 'LinkedIn professional post'
        },
        'instagram': {
            'size': '1024x1024',  # 1:1 square
            'ratio': '1:1',
            'width': 1024,
            'height': 1024,
            'description': 'Instagram square post'
        },
        'facebook': {
            'size': '1024x1024',  # 1:1 square (works best)
            'ratio': '1:1',
            'width': 1024,
            'height': 1024,
            'description': 'Facebook post'
        },
        'twitter': {
            'size': '1024x1024',  # 1:1 square
            'ratio': '1:1',
            'width': 1024,
            'height': 1024,
            'description': 'Twitter/X post'
        }
    }
    return specs.get(platform, specs['linkedin'])  # Default to LinkedIn


def generate_image_with_dalle(prompt, topic, platform='linkedin'):
    """Generate image using OpenAI DALL-E"""
    try:
        if not OPENAI_API_KEY:
            log("OpenAI API key not found. Set OPENAI_API_KEY environment variable.", "WARNING")
            return None

        client = OpenAI(api_key=OPENAI_API_KEY)

        # Get platform-specific specs
        specs = get_platform_image_specs(platform)

        log(f"🎨 Generating {specs['ratio']} image for {platform.upper()}", "INFO")
        log(f"   Size: {specs['size']} ({specs['description']})", "DEBUG")

        # Create a highly detailed professional prompt for DALL-E with 3D style
        if prompt:
            # User provided custom prompt - enhance it with professional keywords
            image_prompt = f"{prompt}. Professional 3D rendered illustration, high quality, modern design, perfect lighting, depth of field, cinematic composition, vibrant yet professional colors, clean and polished, suitable for {specs['description']}, {specs['ratio']} format, no text, no watermarks, photorealistic 3D render."
        else:
            # Generate professional prompt from topic
            image_prompt = f"Professional 3D rendered illustration representing: {topic}. Modern corporate tech style, sleek design, vibrant gradient colors (blue, purple, cyan), depth and shadows for 3D effect, glowing elements, futuristic aesthetic, clean composition, perfect lighting, high quality render, suitable for {specs['description']}, {specs['ratio']} format, no text, no watermarks, business-appropriate."

        log(f"   DALL-E Prompt: {image_prompt[:100]}...", "DEBUG")

        response = client.images.generate(
            model="dall-e-3",
            prompt=image_prompt,
            size=specs['size'],  # Platform-specific size
            quality="hd",
            n=1,
        )

        image_url = response.data[0].url
        log(f"   ✓ {platform.upper()} image generated successfully ({specs['size']})", "SUCCESS")

        return image_url

    except Exception as e:
        log(f"Error generating image with DALL-E: {e}", "ERROR")
        return None


def download_image(image_url, filename):
    """Download image from URL"""
    try:
        os.makedirs(IMAGES_FOLDER, exist_ok=True)

        response = requests.get(image_url, timeout=30)
        response.raise_for_status()

        image_path = os.path.join(IMAGES_FOLDER, filename)

        with open(image_path, 'wb') as f:
            f.write(response.content)

        log(f"Image downloaded: {image_path}", "INFO")
        return image_path

    except Exception as e:
        log(f"Error downloading image: {e}", "ERROR")
        return None


def create_text_overlay_image(topic, filename, platform='linkedin'):
    """Create a professional 3D style image as fallback"""
    try:
        os.makedirs(IMAGES_FOLDER, exist_ok=True)

        # Get platform-specific specs
        specs = get_platform_image_specs(platform)
        width, height = specs['width'], specs['height']

        log(f"   Creating {specs['ratio']} text overlay image for {platform.upper()}", "INFO")

        # Create image with professional gradient background
        img = Image.new('RGB', (width, height))
        draw = ImageDraw.Draw(img)

        # Create professional gradient background (deep blue to vibrant purple)
        for y in range(height):
            # Smooth gradient transition
            ratio = y / height
            r = int(20 + (80 - 20) * ratio)
            g = int(30 + (50 - 30) * ratio)
            b = int(80 + (150 - 80) * ratio)
            draw.rectangle([(0, y), (width, y + 1)], fill=(r, g, b))

        # Try to use professional fonts with better sizing
        try:
            # Try multiple professional fonts
            font_options = [
                ("C:/Windows/Fonts/ariblk.ttf", 120),  # Arial Black - bold and clear
                ("C:/Windows/Fonts/impact.ttf", 130),   # Impact - very bold
                ("C:/Windows/Fonts/arial.ttf", 110),
                ("arial.ttf", 110)
            ]

            title_font = None
            for font_path, size in font_options:
                try:
                    title_font = ImageFont.truetype(font_path, size)
                    break
                except:
                    continue

            if not title_font:
                # Use a larger default font
                title_font = ImageFont.load_default()
        except:
            title_font = ImageFont.load_default()

        # Process topic text - split into multiple lines if too long
        text = topic.upper()
        words = text.split()

        # Smart line breaking
        lines = []
        current_line = []
        for word in words:
            test_line = ' '.join(current_line + [word])
            bbox = draw.textbbox((0, 0), test_line, font=title_font)
            if bbox[2] - bbox[0] > width - 200:  # Leave margin
                if current_line:
                    lines.append(' '.join(current_line))
                    current_line = [word]
                else:
                    lines.append(word)
            else:
                current_line.append(word)

        if current_line:
            lines.append(' '.join(current_line))

        # Calculate total height needed
        line_height = 140
        total_height = len(lines) * line_height
        start_y = (height - total_height) / 2

        # Draw each line with 3D effect
        for i, line in enumerate(lines):
            bbox = draw.textbbox((0, 0), line, font=title_font)
            text_width = bbox[2] - bbox[0]
            text_height = bbox[3] - bbox[1]

            # Center each line
            x = (width - text_width) / 2
            y = start_y + (i * line_height)

            # Create professional 3D effect with multiple shadow layers
            shadow_layers = [
                (15, (0, 0, 0, 200)),      # Deepest shadow
                (12, (0, 0, 0, 180)),
                (9, (0, 0, 0, 150)),
                (6, (30, 30, 60, 120)),
                (3, (50, 50, 100, 80)),
            ]

            for offset, color in shadow_layers:
                draw.text((x + offset, y + offset), line, fill=color, font=title_font)

            # Main text with bright white for maximum contrast
            draw.text((x, y), line, fill=(255, 255, 255), font=title_font)

        # Add professional decorative elements with better visibility
        accent_color = (100, 200, 255)  # Brighter blue

        # Top-left accent - larger and more visible
        draw.rectangle([(50, 50), (250, 60)], fill=accent_color)
        draw.rectangle([(50, 50), (60, 250)], fill=accent_color)

        # Bottom-right accent - larger and more visible
        draw.rectangle([(width - 250, height - 60), (width - 50, height - 50)], fill=accent_color)
        draw.rectangle([(width - 60, height - 250), (width - 50, height - 50)], fill=accent_color)

        # Add corner highlights for depth - more visible
        draw.ellipse([(30, 30), (100, 100)], outline=accent_color, width=5)
        draw.ellipse([(width - 100, height - 100), (width - 30, height - 30)], outline=accent_color, width=5)

        # Save image with high quality
        image_path = os.path.join(IMAGES_FOLDER, filename)
        img.save(image_path, 'PNG', quality=95, optimize=True)

        log(f"Professional 3D style image created: {image_path}", "INFO")
        return image_path

    except Exception as e:
        log(f"Error creating professional image: {e}", "ERROR")
        return None


def generate_post_image(topic, image_prompt=None, use_dalle=True, platform='linkedin'):
    """Generate image for social media post with platform-specific sizing"""
    try:
        timestamp = int(time.time())
        filename = f"{platform}_post_{timestamp}.png"

        log(f"🖼 Generating image for {platform.upper()} post", "INFO")

        if use_dalle and OPENAI_API_KEY:
            # Use DALL-E to generate image with platform-specific sizing
            prompt = image_prompt if image_prompt else topic
            image_url = generate_image_with_dalle(prompt, topic, platform)

            if image_url:
                image_path = download_image(image_url, filename)
                if image_path:
                    log(f"   ✓ Image saved: {filename}", "SUCCESS")
                    return image_path

        # Fallback to text overlay image
        log(f"   Using text overlay image as fallback for {platform.upper()}", "INFO")
        return create_text_overlay_image(topic, filename, platform)

    except Exception as e:
        log(f"Error in generate_post_image: {e}", "ERROR")
        return None


def retry_operation(func, max_retries=MAX_RETRIES, *args, **kwargs):
    """
    Retry an operation with exponential backoff

    Args:
        func: Function to retry
        max_retries: Maximum retry attempts
        *args, **kwargs: Arguments for function

    Returns:
        Result from function or None on failure
    """
    for attempt in range(max_retries):
        try:
            result = func(*args, **kwargs)
            reset_error_count()
            return result
        except Exception as e:
            if attempt < max_retries - 1:
                wait_time = RETRY_DELAY * (2 ** attempt)  # Exponential backoff
                log(f"Retry {attempt + 1}/{max_retries} after {wait_time}s: {str(e)}", "WARNING")
                time.sleep(wait_time)
            else:
                handle_error(e, func.__name__)
                return None

    return None


# ============================================================================
# FILE WATCHER FUNCTIONS
# ============================================================================

def create_metadata_file(filename, original_path):
    """Create metadata file for detected file"""
    try:
        metadata_filename = f"metadata_{filename}.md"
        metadata_path = os.path.join(NEEDS_ACTION_FOLDER, metadata_filename)

        file_size = os.path.getsize(original_path)
        timestamp = get_iso_timestamp()

        metadata_content = f"""---
type: file_metadata
status: pending
created_at: {timestamp}
original_file: {filename}
file_size: {file_size} bytes
---

# File Metadata: {filename}

## Details
- **Original Location:** {original_path}
- **Detected At:** {timestamp}
- **File Size:** {file_size} bytes

## Action Required
- [ ] Review the file
- [ ] Determine what needs to be done
- [ ] Process or escalate as needed

## Notes
This file was automatically detected by the file watcher system.
"""

        with open(metadata_path, 'w', encoding='utf-8') as f:
            f.write(metadata_content)

        log(f"Created metadata: {metadata_filename}", "DEBUG")

    except Exception as e:
        log(f"Error creating metadata: {e}", "ERROR")


def move_file_to_needs_action(filename):
    """Move file from Inbox to Needs_Action and handle auto-post generation"""
    try:
        source_path = os.path.join(INBOX_FOLDER, filename)
        dest_path = os.path.join(NEEDS_ACTION_FOLDER, filename)

        if not os.path.exists(source_path):
            return False

        if os.path.exists(dest_path):
            log(f"File already exists in Needs_Action: {filename}", "WARNING")
            return False

        # Read file content
        with open(source_path, 'r', encoding='utf-8') as f:
            content = f.read()

        # Check if this is a topic file that needs auto-post generation
        if re.search(r'AUTO_POST:\s*true', content, re.IGNORECASE) or \
           re.search(r'TOPIC:', content, re.IGNORECASE):

            log(f"Auto-post generation detected for: {filename}", "INFO")

            # Parse scheduling info
            schedule_info = parse_schedule_info(content)

            # Extract topic and content
            topic, post_content = extract_topic_and_content(content)

            # Detect platform from original file
            detected_platform = "linkedin"  # default
            platform_match = re.search(r'PLATFORM:\s*(\w+)', content, re.IGNORECASE)
            if platform_match:
                detected_platform = platform_match.group(1).lower()
                log(f"Platform detected in Inbox file: {detected_platform}", "INFO")

            # Check if image generation is requested
            generate_image = re.search(r'GENERATE_IMAGE:\s*true', content, re.IGNORECASE)
            image_prompt_match = re.search(r'IMAGE_PROMPT:\s*(.+?)(?:\n|$)', content, re.IGNORECASE)
            image_prompt = image_prompt_match.group(1).strip() if image_prompt_match else None

            image_path = None
            if generate_image and topic:
                log(f"🎨 Image generation requested for {detected_platform.upper()}", "INFO")
                if image_prompt:
                    log(f"   Using custom image prompt: {image_prompt}", "INFO")
                else:
                    log(f"   Using default image prompt based on topic", "INFO")
                image_path = generate_post_image(topic, image_prompt, use_dalle=True, platform=detected_platform)

            if topic:
                # Generate post for detected platform
                if detected_platform == "instagram":
                    # For Instagram, use the original content as-is (no AI generation needed)
                    generated_post = post_content
                elif detected_platform == "twitter":
                    # For Twitter, use the original content as-is
                    generated_post = post_content
                elif detected_platform == "facebook":
                    # For Facebook, use the original content as-is
                    generated_post = post_content
                else:
                    # Default to LinkedIn post generation
                    generated_post = generate_linkedin_post(topic, post_content)

                if generated_post:
                    if schedule_info['is_scheduled'] and schedule_info['scheduled_time']:
                        # Create scheduled post
                        create_scheduled_post_file(filename, topic, generated_post, schedule_info['scheduled_time'], image_path)
                        log(f"Created scheduled post for: {filename}", "INFO")
                    else:
                        # Create immediate post in Needs_Action with CORRECT platform
                        post_filename = f"auto_post_{filename}"
                        post_path = os.path.join(NEEDS_ACTION_FOLDER, post_filename)
                        os.makedirs(NEEDS_ACTION_FOLDER, exist_ok=True)

                        image_info = f"\nIMAGE_PATH: {image_path}" if image_path else ""

                        with open(post_path, 'w', encoding='utf-8') as f:
                            f.write(f"""TASK_ID: auto_generated_{int(time.time())}
TASK_TYPE: {detected_platform}_post
PLATFORM: {detected_platform}
ACTION: create_optimize_post_execute
EXECUTE: true
PRIORITY: medium
BRAND_MODE: ai_engineer
TONE: professional_insightful
AUTO_OPTIMIZE: true
ADD_HASHTAGS: true
SCHEDULE: immediate
CREATED_AT: {get_iso_timestamp()}
ORIGINAL_FILE: {filename}{image_info}

--- TOPIC ---
{topic}

--- CORE MESSAGE ---

{generated_post}
""")
                        processed_inbox_files.add(post_filename)
                        log(f"Created auto-post: {post_filename}", "INFO")

        # Create metadata
        create_metadata_file(filename, source_path)

        # Move file
        shutil.move(source_path, dest_path)
        log(f"Moved to Needs_Action: {filename}", "INFO")

        return True

    except Exception as e:
        log(f"Error moving file {filename}: {e}", "ERROR")
        return False


def check_inbox():
    """Check Inbox for new files"""
    try:
        os.makedirs(INBOX_FOLDER, exist_ok=True)
        os.makedirs(NEEDS_ACTION_FOLDER, exist_ok=True)

        files = os.listdir(INBOX_FOLDER)

        if files:
            log(f"\n📥 INBOX CHECK: {len(files)} files found", "INFO")

        for filename in files:
            if filename.startswith('.'):
                log(f"   ⏭ Skipping hidden file: {filename}", "DEBUG")
                continue

            full_path = os.path.join(INBOX_FOLDER, filename)

            if os.path.isdir(full_path):
                log(f"   ⏭ Skipping directory: {filename}", "DEBUG")
                continue

            if filename in processed_inbox_files:
                log(f"   ⏭ Already processed: {filename}", "DEBUG")
                continue

            log(f"   🆕 NEW FILE DETECTED: {filename}", "INFO")

            if move_file_to_needs_action(filename):
                processed_inbox_files.add(filename)
                reset_error_count()  # Reset on success
                log(f"   ✓ Successfully moved to Needs_Action", "SUCCESS")

    except Exception as e:
        handle_error(e, "check_inbox")
        if degraded_mode:
            log("Degraded mode: Skipping inbox check", "WARNING")


# ============================================================================
# LINKEDIN EXECUTOR FUNCTIONS
# ============================================================================

def save_screenshot(page, name_prefix="linkedin"):
    """Save screenshot for debugging"""
    try:
        os.makedirs(DEBUG_SCREENSHOTS_DIR, exist_ok=True)
        timestamp = int(time.time())
        screenshot_path = f"{DEBUG_SCREENSHOTS_DIR}/{name_prefix}_{get_date_string()}_{timestamp}.png"
        page.screenshot(path=screenshot_path, full_page=True)
        log(f"Screenshot saved: {screenshot_path}", "DEBUG")
        return screenshot_path
    except Exception as e:
        log(f"Failed to save screenshot: {e}", "ERROR")
        return None


def check_login_status(page):
    """Check if logged into LinkedIn"""
    try:
        time.sleep(5)

        # Check for login indicators
        login_indicators = [
            'input[name="session_key"]',
            'input[name="session_password"]'
        ]

        for selector in login_indicators:
            if page.locator(selector).count() > 0:
                return False

        # Check for feed indicators
        feed_indicators = [
            'button[data-testid="feed-share-button"]',
            'button[aria-label*="Start a post"]'
        ]

        for selector in feed_indicators:
            try:
                if page.locator(selector).first.is_visible(timeout=5000):
                    return True
            except:
                pass

        return '/feed' in page.url

    except Exception as e:
        log(f"Error checking login: {e}", "ERROR")
        return False


def find_post_button(page):
    """Find Start a post button"""
    try:
        page.wait_for_load_state('networkidle', timeout=10000)
    except:
        pass

    time.sleep(2)

    strategies = [
        ('button[data-testid="feed-share-button"]', "data-testid"),
        ('button[aria-label*="Start a post"]', "aria-label"),
        ('.share-box-feed-entry__trigger', "class")
    ]

    for selector, name in strategies:
        try:
            btn = page.locator(selector).first
            if btn.is_visible(timeout=5000):
                log(f"Found post button using {name}", "DEBUG")
                return btn
        except:
            continue

    try:
        btn = page.get_by_role("button", name="Start a post").first
        if btn.is_visible(timeout=5000):
            return btn
    except:
        pass

    return None


def find_post_submit_button(page):
    """Find Post submit button"""
    strategies = [
        ('button[aria-label*="Post"]', "aria-label"),
        ('.share-actions__primary-action', "share-actions")
    ]

    for selector, name in strategies:
        try:
            btn = page.locator(selector).first
            if btn.is_visible(timeout=5000):
                log(f"Found submit button using {name}", "DEBUG")
                return btn
        except:
            continue

    try:
        buttons = page.locator('button')
        for i in range(buttons.count()):
            btn = buttons.nth(i)
            try:
                text = btn.inner_text(timeout=1000).strip()
                if text.lower() == "post" and btn.is_visible(timeout=1000):
                    return btn
            except:
                continue
    except:
        pass

    return None


def parse_task_file(filepath):
    """Parse task file and extract content for any platform"""
    try:
        with open(filepath, 'r', encoding='utf-8') as f:
            content = f.read()

        # Detect platform - CASE INSENSITIVE and check PLATFORM first
        platform = None
        content_lower = content.lower()

        # Check for explicit PLATFORM declaration (highest priority)
        platform_match = re.search(r'PLATFORM:\s*(\w+)', content, re.IGNORECASE)
        if platform_match:
            platform = platform_match.group(1).lower()
            log(f"Platform detected from PLATFORM tag: {platform}", "DEBUG")
        # Check for type declaration
        elif "type: linkedin_post" in content_lower or "type:linkedin_post" in content_lower:
            platform = "linkedin"
        elif "type: facebook_post" in content_lower or "type:facebook_post" in content_lower:
            platform = "facebook"
        elif "type: instagram_post" in content_lower or "type:instagram_post" in content_lower:
            platform = "instagram"
        elif "type: twitter_post" in content_lower or "type:twitter_post" in content_lower:
            platform = "twitter"
        elif "type: gmail_send" in content_lower or "type:gmail_send" in content_lower:
            platform = "gmail"
        elif "type: whatsapp_send" in content_lower or "type:whatsapp_send" in content_lower:
            platform = "whatsapp"
        else:
            # Default to LinkedIn only if no platform specified
            platform = "linkedin"
            log(f"No platform specified, defaulting to LinkedIn", "WARNING")

        post_content = ""
        image_path = None
        recipient = None
        subject = None

        # Extract image path if present
        image_match = re.search(r'IMAGE_PATH:\s*(.+?)(?:\n|$)', content)
        if image_match:
            image_path = image_match.group(1).strip()
            if image_path and os.path.exists(image_path):
                log(f"Image found: {image_path}", "INFO")
            else:
                image_path = None

        # Check if image generation is requested (for files directly in Needs_Action)
        if not image_path:
            generate_image = re.search(r'GENERATE_IMAGE:\s*true', content, re.IGNORECASE)
            if generate_image:
                log(f"🎨 Image generation requested for {platform.upper()}", "INFO")

                # Extract topic and image prompt
                topic_match = re.search(r'TOPIC:\s*(.+?)(?:\n|$)', content, re.IGNORECASE)
                topic = topic_match.group(1).strip() if topic_match else None

                image_prompt_match = re.search(r'IMAGE_PROMPT:\s*(.+?)(?:\n|$)', content, re.IGNORECASE)
                image_prompt = image_prompt_match.group(1).strip() if image_prompt_match else None

                if topic:
                    if image_prompt:
                        log(f"   Using custom image prompt: {image_prompt}", "INFO")
                    else:
                        log(f"   Using default image prompt based on topic", "INFO")

                    # Generate image
                    image_path = generate_post_image(topic, image_prompt, use_dalle=True, platform=platform)
                    if image_path:
                        log(f"   ✓ Image generated: {image_path}", "SUCCESS")
                    else:
                        log(f"   ⚠ Image generation failed", "WARNING")
                else:
                    log(f"   ⚠ No TOPIC found for image generation", "WARNING")

        # Extract recipient for email/messaging
        recipient_match = re.search(r'RECIPIENT:\s*(.+?)(?:\n|$)', content)
        if recipient_match:
            recipient = recipient_match.group(1).strip()

        # Extract subject for email
        subject_match = re.search(r'SUBJECT:\s*(.+?)(?:\n|$)', content)
        if subject_match:
            subject = subject_match.group(1).strip()

        # Parse autonomous task format
        if "--- CORE MESSAGE ---" in content:
            core_msg = content.split('--- CORE MESSAGE ---')[1].split('---')[0].strip()

            # Format the message
            lines = core_msg.strip().split('\n')
            formatted_lines = []

            for line in lines:
                line = line.strip()
                if line.startswith('-'):
                    formatted_lines.append('•' + line[1:])
                else:
                    formatted_lines.append(line)

            post_content = '\n'.join(formatted_lines)

            # Only add hashtags for social media platforms if not already present
            if platform in ['linkedin', 'facebook', 'instagram', 'twitter']:
                if '#AI' not in post_content and '#Automation' not in post_content:
                    hashtags = "\n\n#AI #Automation #AIEngineering #DigitalEmployee #MachineLearning #ArtificialIntelligence #TechInnovation #FutureOfWork #AIWorkforce #AutonomousSystems #AIAgent #LLM #ProductivityTools #AITools #TechLeadership #Innovation #SoftwareEngineering #AIResearch #BuildInPublic #TechCommunity"
                    post_content += hashtags

        # Parse standard format
        elif "## Content" in content:
            post_content = content.split('## Content')[1].split('##')[0].strip()

        if not post_content:
            return None

        # Remove any "END OF" markers or similar text
        post_content = re.sub(r'=== END OF.*?===', '', post_content, flags=re.IGNORECASE | re.DOTALL)
        post_content = post_content.strip()

        return {
            'platform': platform,
            'content': post_content,
            'filepath': filepath,
            'filename': os.path.basename(filepath),
            'image_path': image_path,
            'recipient': recipient,
            'subject': subject
        }

    except Exception as e:
        log(f"Error parsing task file: {e}", "ERROR")
        return None


def post_to_linkedin(post_content, source_file, image_path=None):
    """Post content to LinkedIn with optional image"""
    result = {
        'success': False,
        'message': '',
        'error': None,
        'timestamp': get_iso_timestamp(),
        'source_file': source_file
    }

    # Check degraded mode
    if degraded_mode:
        result['error'] = 'System in degraded mode'
        result['message'] = 'Skipping LinkedIn post due to system errors'
        log(result['message'], "WARNING")
        return result

    try:
        log("Starting LinkedIn post execution", "INFO")
        if image_path:
            log(f"Image will be attached: {image_path}", "INFO")

        os.makedirs(BROWSER_DATA_DIR_LINKEDIN, exist_ok=True)

        with sync_playwright() as p:
            context = p.chromium.launch_persistent_context(
                user_data_dir=BROWSER_DATA_DIR_LINKEDIN,
                headless=False,
                args=['--disable-blink-features=AutomationControlled', '--start-maximized'],
                timeout=PAGE_LOAD_TIMEOUT
            )

            page = context.pages[0] if context.pages else context.new_page()

            log(f"Navigating to {LINKEDIN_URL}", "INFO")
            page.goto(LINKEDIN_URL, wait_until='domcontentloaded', timeout=PAGE_LOAD_TIMEOUT)
            time.sleep(5)

            save_screenshot(page, "after_nav")

            if not check_login_status(page):
                result['error'] = 'Not logged in'
                result['message'] = 'Please log in to LinkedIn'
                log(result['message'], "ERROR")
                time.sleep(60)
                context.close()
                return result

            log("Login verified", "INFO")
            time.sleep(3)

            # Find Start a post button
            post_button = find_post_button(page)
            if not post_button:
                result['error'] = 'Post button not found'
                result['message'] = 'Could not find Start a post button'
                save_screenshot(page, "no_post_button")
                context.close()
                return result

            post_button.scroll_into_view_if_needed()
            time.sleep(1)
            post_button.click(force=True)
            log("Clicked Start a post", "INFO")

            # Wait for editor
            try:
                page.wait_for_selector('div[role="textbox"]', timeout=ELEMENT_WAIT_TIMEOUT)
            except:
                result['error'] = 'Editor not found'
                result['message'] = 'Post editor did not appear'
                save_screenshot(page, "no_editor")
                context.close()
                return result

            time.sleep(random.uniform(MIN_DELAY, MAX_DELAY))

            # Upload image if provided - MUST BE DONE BEFORE TYPING
            if image_path and os.path.exists(image_path):
                try:
                    log(f"Image upload requested: {image_path}", "INFO")
                    time.sleep(2)

                    image_uploaded = False

                    # Simple approach: Find and click the media/photo button
                    try:
                        # Try multiple common selectors for the image button
                        selectors = [
                            'button[aria-label*="photo"]',
                            'button[aria-label*="Photo"]',
                            'button[aria-label*="image"]',
                            'button[aria-label*="Image"]',
                            'button[aria-label*="media"]',
                            'button[aria-label*="Media"]',
                        ]

                        for selector in selectors:
                            try:
                                btn = page.locator(selector).first
                                if btn.count() > 0 and btn.is_visible(timeout=2000):
                                    log(f"Found image button: {selector}", "INFO")

                                    # Click button and handle file chooser
                                    with page.expect_file_chooser(timeout=5000) as fc_info:
                                        btn.click()

                                    file_chooser = fc_info.value
                                    file_chooser.set_files(image_path)

                                    log("Image uploaded successfully", "SUCCESS")
                                    image_uploaded = True
                                    time.sleep(5)  # Wait for upload to complete

                                    # After image upload, look for and click "Next" button
                                    try:
                                        next_button_selectors = [
                                            'button[aria-label*="Next"]',
                                            'button[aria-label*="next"]',
                                            'button:has-text("Next")',
                                            'button:has-text("Done")',
                                            'button.share-box-footer__next-btn',
                                        ]

                                        for next_selector in next_button_selectors:
                                            try:
                                                next_btn = page.locator(next_selector).first
                                                if next_btn.count() > 0 and next_btn.is_visible(timeout=3000):
                                                    log(f"Found Next button: {next_selector}", "INFO")
                                                    next_btn.click()
                                                    log("Clicked Next button", "SUCCESS")
                                                    time.sleep(3)  # Wait for editor to appear
                                                    break
                                            except:
                                                continue
                                    except Exception as e:
                                        log(f"Next button not found or not needed: {str(e)}", "DEBUG")

                                    break
                            except:
                                continue

                        if not image_uploaded:
                            log("Image button not found, posting without image", "WARNING")

                    except Exception as e:
                        log(f"Image upload failed: {str(e)}", "WARNING")

                except Exception as e:
                    log(f"Error in image upload: {e}", "WARNING")

            # Wait a bit more for the editor to be ready
            time.sleep(2)

            # Type content
            editor = page.locator('div[role="textbox"]').first
            editor.click()
            time.sleep(0.5)

            log("Typing post content...", "INFO")
            for char in post_content:
                editor.type(char)
                time.sleep(random.uniform(CHAR_DELAY_MIN, CHAR_DELAY_MAX))

            log("Content typed successfully", "INFO")
            time.sleep(2)

            # Find and click Post button
            post_submit = find_post_submit_button(page)
            if not post_submit:
                result['error'] = 'Submit button not found'
                result['message'] = 'Could not find Post button'
                save_screenshot(page, "no_submit")
                context.close()
                return result

            post_submit.scroll_into_view_if_needed()
            time.sleep(1)
            post_submit.click(force=True)
            log("Clicked Post button", "INFO")

            time.sleep(5)
            save_screenshot(page, "after_post")

            # Check success
            try:
                page.wait_for_load_state('networkidle', timeout=10000)
            except:
                pass

            time.sleep(5)

            # MANDATORY VERIFICATION - Check if post actually published
            log("Verifying LinkedIn post was published...", "INFO")
            success, post_url, error = verify_post_by_platform('linkedin', page, post_content)

            if success:
                result['success'] = True
                result['post_url'] = post_url
                result['message'] = f'Post published successfully - URL: {post_url}'
                log(result['message'], "SUCCESS")
                reset_error_count()
            else:
                result['success'] = False
                result['error'] = error or 'Post verification failed'
                result['message'] = f'Post may have failed - {error}'
                log(result['message'], "ERROR")

            context.close()

    except Exception as e:
        result['error'] = str(e)
        result['message'] = f'Error: {str(e)}'
        log(result['message'], "ERROR")
        handle_error(e, "post_to_linkedin")

    return result


def post_to_facebook(post_content, source_file, image_path=None):
    """Post content to Facebook"""
    result = {
        'success': False,
        'message': '',
        'error': None,
        'timestamp': get_iso_timestamp(),
        'source_file': source_file
    }

    if degraded_mode:
        result['error'] = 'System in degraded mode'
        result['message'] = 'Skipping Facebook post due to system errors'
        log(result['message'], "WARNING")
        return result

    try:
        log("Starting Facebook post execution", "INFO")
        os.makedirs(BROWSER_DATA_DIR_FACEBOOK, exist_ok=True)

        with sync_playwright() as p:
            context = p.chromium.launch_persistent_context(
                user_data_dir=BROWSER_DATA_DIR_FACEBOOK,
                headless=False,
                args=['--disable-blink-features=AutomationControlled', '--start-maximized'],
                timeout=PAGE_LOAD_TIMEOUT
            )

            page = context.pages[0] if context.pages else context.new_page()
            page.goto(FACEBOOK_URL, wait_until='domcontentloaded', timeout=PAGE_LOAD_TIMEOUT)
            time.sleep(5)

            # Check login
            if '/login' in page.url or page.locator('input[name="email"]').count() > 0:
                result['error'] = 'Not logged in'
                result['message'] = 'Please log in to Facebook manually in the browser window'
                log(result['message'], "WARNING")
                log("Waiting 120 seconds for you to log in...", "INFO")
                time.sleep(120)  # Give 2 minutes to log in

                # Check again after waiting
                page.reload()
                time.sleep(5)
                if '/login' in page.url or page.locator('input[name="email"]').count() > 0:
                    log("Still not logged in. Please try again.", "ERROR")
                    context.close()
                    return result
                else:
                    log("Login successful! Session saved.", "SUCCESS")

            log("Login verified", "INFO")

            # Find and click post box
            post_box_selectors = [
                'div[aria-label*="Create a post"]',
                'div[role="button"][aria-label*="What\'s on your mind"]',
                'span:has-text("What\'s on your mind")'
            ]

            post_box = None
            for selector in post_box_selectors:
                try:
                    element = page.locator(selector).first
                    if element.is_visible(timeout=5000):
                        post_box = element
                        break
                except:
                    continue

            if not post_box:
                result['error'] = 'Post box not found'
                result['message'] = 'Could not find post creation box'
                log(result['message'], "ERROR")
                context.close()
                return result

            post_box.click()
            log("Clicked post box", "INFO")
            time.sleep(3)

            # Check for and close any popup dialogs (e.g., audience merge dialog)
            try:
                close_button_selectors = [
                    'div[aria-label="Close"]',
                    'div[role="button"][aria-label="Close"]',
                    'i[data-visualcompletion="css-img"]',
                ]
                for selector in close_button_selectors:
                    try:
                        close_btn = page.locator(selector).first
                        if close_btn.is_visible(timeout=2000):
                            close_btn.click()
                            log("Closed popup dialog", "INFO")
                            time.sleep(2)
                            break
                    except:
                        continue
            except:
                pass

            # Type content
            text_area = page.locator('div[role="textbox"][contenteditable="true"]').first
            text_area.click(force=True)
            time.sleep(1)

            log("Typing content with human-like delays...", "INFO")
            for char in post_content:
                text_area.type(char, delay=random.uniform(CHAR_DELAY_MIN, CHAR_DELAY_MAX) * 1000)  # delay is in milliseconds

            log("Content typed successfully", "INFO")
            time.sleep(2)

            # Click Post button - try multiple strategies
            post_button_selectors = [
                'div[role="button"][aria-label*="Post"]',
                'div[aria-label="Post"]',
                'div[role="button"]:has-text("Post")',
            ]

            post_clicked = False
            post_button = None

            for selector in post_button_selectors:
                try:
                    element = page.locator(selector).first
                    if element.is_visible(timeout=3000):
                        post_button = element
                        log(f"Found Post button using: {selector}", "INFO")
                        break
                except:
                    continue

            if post_button:
                # Try multiple click methods and verify
                click_methods = [
                    ("force click", lambda: post_button.click(force=True)),
                    ("JavaScript click", lambda: page.evaluate("(element) => element.click()", post_button.element_handle())),
                    ("regular click", lambda: post_button.click()),
                ]

                for method_name, click_func in click_methods:
                    if post_clicked:
                        break

                    try:
                        log(f"Attempting {method_name}...", "INFO")
                        click_func()
                        time.sleep(2)

                        # Check if dialog closed (indicates post was submitted)
                        try:
                            page.locator('div[role="dialog"]').first.wait_for(state='hidden', timeout=8000)
                            log(f"{method_name} succeeded - dialog closing", "INFO")
                            post_clicked = True
                        except:
                            log(f"{method_name} did not close dialog", "DEBUG")

                    except Exception as e:
                        log(f"{method_name} failed: {e}", "DEBUG")

            if post_clicked:
                time.sleep(5)

                # MANDATORY VERIFICATION - Check if post actually published
                log("Verifying post was published...", "INFO")
                success, post_url, error = verify_post_by_platform('facebook', page, post_content)

                if success:
                    result['success'] = True
                    result['post_url'] = post_url
                    result['message'] = f'Post published successfully - URL: {post_url}'
                    log(result['message'], "SUCCESS")
                    reset_error_count()
                else:
                    result['success'] = False
                    result['error'] = error or 'Post verification failed'
                    result['message'] = f'Post may have failed - {error}'
                    log(result['message'], "ERROR")
            else:
                result['error'] = 'Post button click failed'
                result['message'] = 'Could not successfully click Post button'
                log(result['message'], "ERROR")

            save_screenshot(page, "facebook_after_post")
            context.close()

    except Exception as e:
        result['error'] = str(e)
        result['message'] = f'Error: {str(e)}'
        log(result['message'], "ERROR")
        handle_error(e, "post_to_facebook")

    return result


def post_to_instagram(post_content, source_file, image_path=None):
    """Post content to Instagram (requires image)"""
    result = {
        'success': False,
        'message': '',
        'error': None,
        'timestamp': get_iso_timestamp(),
        'source_file': source_file
    }

    if not image_path:
        result['error'] = 'Image required'
        result['message'] = 'Instagram requires an image for posts'
        log(result['message'], "WARNING")
        return result

    if degraded_mode:
        result['error'] = 'System in degraded mode'
        result['message'] = 'Skipping Instagram post due to system errors'
        log(result['message'], "WARNING")
        return result

    try:
        log("Starting Instagram post execution", "INFO")
        os.makedirs(BROWSER_DATA_DIR_INSTAGRAM, exist_ok=True)

        with sync_playwright() as p:
            context = p.chromium.launch_persistent_context(
                user_data_dir=BROWSER_DATA_DIR_INSTAGRAM,
                headless=False,
                args=['--disable-blink-features=AutomationControlled', '--start-maximized'],
                timeout=PAGE_LOAD_TIMEOUT
            )

            page = context.pages[0] if context.pages else context.new_page()
            page.goto(INSTAGRAM_URL, wait_until='domcontentloaded', timeout=PAGE_LOAD_TIMEOUT)
            time.sleep(5)

            # Check login
            if '/accounts/login' in page.url or page.locator('input[name="username"]').count() > 0:
                result['error'] = 'Not logged in'
                result['message'] = 'Please log in to Instagram manually in the browser window'
                log(result['message'], "WARNING")
                log("Waiting 120 seconds for you to log in...", "INFO")
                time.sleep(120)  # Give 2 minutes to log in

                # Check again after waiting
                page.reload()
                time.sleep(5)
                if '/accounts/login' in page.url or page.locator('input[name="username"]').count() > 0:
                    log("Still not logged in. Please try again.", "ERROR")
                    context.close()
                    return result
                else:
                    log("Login successful! Session saved.", "SUCCESS")

            log("Login verified", "INFO")
            time.sleep(3)

            # Find Create button - try multiple strategies
            create_selectors = [
                'svg[aria-label="New post"]',
                'svg[aria-label="Create"]',
                'a[href="#"]:has(svg[aria-label="New post"])',
                'a[href="#"]:has(svg[aria-label="Create"])',
                'div[role="menuitem"]:has-text("Create")',
                'span:has-text("Create")',
            ]

            create_button = None
            for selector in create_selectors:
                try:
                    element = page.locator(selector).first
                    if element.count() > 0 and element.is_visible(timeout=5000):
                        create_button = element
                        log(f"Found Create button with: {selector}", "INFO")
                        break
                except:
                    continue

            if not create_button:
                result['error'] = 'Create button not found'
                result['message'] = 'Could not find Create button'
                log(result['message'], "ERROR")
                save_screenshot(page, "instagram_no_create")
                context.close()
                return result

            create_button.click()
            log("Clicked Create button", "INFO")
            time.sleep(3)

            # After clicking Create, a menu appears - click "Post" option
            try:
                post_option_selectors = [
                    'span:has-text("Post")',
                    'div:has-text("Post")',
                    'button:has-text("Post")',
                ]

                post_option_clicked = False
                for selector in post_option_selectors:
                    try:
                        post_option = page.locator(selector).first
                        if post_option.count() > 0 and post_option.is_visible(timeout=3000):
                            post_option.click()
                            log(f"Clicked Post option from Create menu", "INFO")
                            post_option_clicked = True
                            break
                    except:
                        continue

                if post_option_clicked:
                    time.sleep(3)
            except Exception as e:
                log(f"No Post option in menu, continuing: {str(e)}", "DEBUG")

            # Upload image - wait for file input to appear
            try:
                file_input = page.locator('input[type="file"]').first
                file_input.wait_for(state='attached', timeout=10000)
                file_input.set_input_files(image_path)
                log(f"Uploaded image: {image_path}", "INFO")
                time.sleep(8)  # Wait longer for image to process
            except Exception as e:
                result['error'] = 'File input not found'
                result['message'] = f'Could not find file input after clicking Create: {str(e)}'
                log(result['message'], "ERROR")
                save_screenshot(page, "instagram_no_file_input")
                context.close()
                return result

            # Click Next button - try multiple times and selectors
            next_clicked_count = 0
            for attempt in range(3):  # Try up to 3 times for Next buttons
                try:
                    next_selectors = [
                        'button:has-text("Next")',
                        'div[role="button"]:has-text("Next")',
                        'button:text("Next")',
                    ]

                    next_found = False
                    for selector in next_selectors:
                        try:
                            next_button = page.locator(selector).first
                            if next_button.is_visible(timeout=5000):
                                next_button.click()
                                next_clicked_count += 1
                                log(f"Clicked Next ({next_clicked_count})", "INFO")
                                time.sleep(3)
                                next_found = True
                                break
                        except:
                            continue

                    if not next_found:
                        log(f"No more Next buttons found after {next_clicked_count} clicks", "INFO")
                        break
                except Exception as e:
                    log(f"Next button attempt {attempt + 1} failed: {str(e)}", "DEBUG")
                    break

            # Add caption - try multiple selectors
            caption_selectors = [
                'textarea[aria-label*="caption"]',
                'textarea[aria-label*="Caption"]',
                'textarea[placeholder*="caption"]',
                'div[contenteditable="true"][aria-label*="caption"]',
                'div[contenteditable="true"]',
            ]

            caption_area = None
            for selector in caption_selectors:
                try:
                    element = page.locator(selector).first
                    if element.is_visible(timeout=5000):
                        caption_area = element
                        log(f"Found caption area with: {selector}", "INFO")
                        break
                except:
                    continue

            if not caption_area:
                result['error'] = 'Caption area not found'
                result['message'] = 'Could not find caption text area'
                log(result['message'], "ERROR")
                save_screenshot(page, "instagram_no_caption")
                context.close()
                return result

            caption_area.click()
            time.sleep(1)

            log("Typing caption with human-like delays...", "INFO")
            for char in post_content:
                caption_area.type(char, delay=random.uniform(CHAR_DELAY_MIN, CHAR_DELAY_MAX) * 1000)  # delay is in milliseconds

            log("Caption typed successfully", "INFO")
            time.sleep(2)

            # Click Share button - try multiple selectors
            share_selectors = [
                'button:has-text("Share")',
                'div[role="button"]:has-text("Share")',
                'button:text("Share")',
            ]

            share_button = None
            for selector in share_selectors:
                try:
                    element = page.locator(selector).first
                    if element.is_visible(timeout=5000):
                        share_button = element
                        log(f"Found Share button with: {selector}", "INFO")
                        break
                except:
                    continue

            if not share_button:
                result['error'] = 'Share button not found'
                result['message'] = 'Could not find Share button'
                log(result['message'], "ERROR")
                save_screenshot(page, "instagram_no_share")
                context.close()
                return result

            # Click Share button
            share_clicked = False
            for selector in share_selectors:
                try:
                    btn = page.locator(selector).first
                    if btn.is_visible(timeout=5000):
                        btn.click()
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
                result['error'] = 'Share button click failed'
                result['message'] = 'Could not click Share button'
                log(result['message'], "ERROR")
                save_screenshot(page, "instagram_share_failed")
                context.close()
                return result

            time.sleep(5)
            save_screenshot(page, "instagram_after_share_click")

            # Wait for post to be published - look for success indicators
            log("Waiting for post to be published...", "INFO")
            time.sleep(10)

            # Handle tags dialog if it appears - skip tagging people
            try:
                skip_button = page.locator('button:has-text("Skip")').first
                if skip_button.is_visible(timeout=5000):
                    skip_button.click()
                    log("Clicked Skip on tags dialog", "INFO")
                    time.sleep(2)
            except:
                log("No tags dialog appeared", "DEBUG")

            # Wait for Instagram to process and publish the post
            log("Waiting for Instagram to process and publish post...", "INFO")
            time.sleep(10)

            save_screenshot(page, "instagram_after_share_wait")

            # MANDATORY VERIFICATION - Check if post actually published
            log("Verifying Instagram post was published...", "INFO")
            success, post_url, error = verify_post_by_platform('instagram', page, post_content)

            if success:
                result['success'] = True
                result['post_url'] = post_url
                result['message'] = f'Post published successfully - URL: {post_url}'
                log(result['message'], "SUCCESS")
                reset_error_count()
            else:
                result['success'] = False
                result['error'] = error or 'Post verification failed'
                result['message'] = f'Post may have failed - {error}'
                log(result['message'], "ERROR")

            context.close()

    except Exception as e:
        result['error'] = str(e)
        result['message'] = f'Error: {str(e)}'
        log(result['message'], "ERROR")
        handle_error(e, "post_to_instagram")

    return result


def post_to_twitter(post_content, source_file, image_path=None):
    """Post content to Twitter/X"""
    result = {
        'success': False,
        'message': '',
        'error': None,
        'timestamp': get_iso_timestamp(),
        'source_file': source_file
    }

    # Check character limit and truncate if needed
    if len(post_content) > 280:
        log(f"Tweet exceeds 280 characters ({len(post_content)} chars) - truncating", "WARNING")
        post_content = post_content[:277] + "..."  # Truncate and add ellipsis
        log(f"Truncated to: {len(post_content)} characters", "INFO")

    if degraded_mode:
        result['error'] = 'System in degraded mode'
        result['message'] = 'Skipping Twitter post due to system errors'
        log(result['message'], "WARNING")
        return result

    try:
        log("Starting Twitter post execution", "INFO")
        os.makedirs(BROWSER_DATA_DIR_TWITTER, exist_ok=True)

        with sync_playwright() as p:
            context = p.chromium.launch_persistent_context(
                user_data_dir=BROWSER_DATA_DIR_TWITTER,
                headless=False,
                args=['--disable-blink-features=AutomationControlled', '--start-maximized'],
                timeout=PAGE_LOAD_TIMEOUT
            )

            page = context.pages[0] if context.pages else context.new_page()
            page.goto(TWITTER_URL, wait_until='domcontentloaded', timeout=PAGE_LOAD_TIMEOUT)
            time.sleep(5)

            save_screenshot(page, "twitter_after_nav")

            # Check login
            if '/login' in page.url or '/i/flow/login' in page.url:
                result['error'] = 'Not logged in'
                result['message'] = 'Please log in to Twitter manually in the browser window'
                log(result['message'], "WARNING")
                log("Waiting 120 seconds for you to log in...", "INFO")
                time.sleep(120)  # Give 2 minutes to log in

                # Check again after waiting
                page.reload()
                time.sleep(5)
                if '/login' in page.url or '/i/flow/login' in page.url:
                    log("Still not logged in. Please try again.", "ERROR")
                    context.close()
                    return result
                else:
                    log("Login successful! Session saved.", "SUCCESS")

            log("Login verified", "INFO")
            time.sleep(3)

            # Check if this content was already posted by looking at recent tweets
            try:
                log("Checking if content already posted...", "DEBUG")
                # Get first few words of the content to search for
                search_text = post_content[:50].strip()

                # Look for tweets containing this text
                tweets = page.locator('article[data-testid="tweet"]').all()
                for tweet in tweets[:5]:  # Check first 5 tweets
                    try:
                        tweet_text = tweet.inner_text()
                        if search_text in tweet_text:
                            log(f"Found matching tweet: '{search_text}' already posted", "INFO")
                            result['success'] = True
                            result['message'] = 'Tweet already posted (found in feed)'
                            log(result['message'], "SUCCESS")
                            reset_error_count()
                            save_screenshot(page, "twitter_already_posted")
                            context.close()
                            return result
                    except:
                        continue
                log("Content not found in recent tweets, proceeding to post...", "DEBUG")
            except Exception as e:
                log(f"Could not check for existing tweet: {e}", "DEBUG")

            # Find tweet box - try multiple strategies
            tweet_box_selectors = [
                'div[data-testid="tweetTextarea_0"]',
                'div[role="textbox"][aria-label*="Tweet"]',
                'div[role="textbox"][aria-label*="Post"]',
                'div[role="textbox"][contenteditable="true"]',
                'div.public-DraftEditor-content',
                'div[data-testid="tweetTextarea_0RichTextInputContainer"]'
            ]

            tweet_box = None
            for selector in tweet_box_selectors:
                try:
                    element = page.locator(selector).first
                    if element.count() > 0 and element.is_visible(timeout=5000):
                        tweet_box = element
                        log(f"Found tweet box with selector: {selector}", "INFO")
                        break
                except:
                    continue

            if not tweet_box:
                result['error'] = 'Tweet box not found'
                result['message'] = 'Could not find tweet composition box'
                log(result['message'], "ERROR")
                save_screenshot(page, "twitter_no_box")
                context.close()
                return result

            tweet_box.click()
            time.sleep(1)

            # Type content with human-like delays
            log("Typing tweet with human-like delays...", "INFO")
            for char in post_content:
                tweet_box.type(char, delay=random.uniform(CHAR_DELAY_MIN, CHAR_DELAY_MAX) * 1000)  # delay is in milliseconds

            log("Tweet typed successfully", "INFO")

            # Upload image if provided
            if image_path and os.path.exists(image_path):
                try:
                    log(f"Uploading image: {image_path}", "INFO")

                    # Find the image upload input
                    image_input_selectors = [
                        'input[data-testid="fileInput"]',
                        'input[type="file"][accept*="image"]',
                        'input[type="file"]'
                    ]

                    image_input = None
                    for selector in image_input_selectors:
                        try:
                            input_elem = page.locator(selector).first
                            if input_elem.count() > 0:
                                image_input = input_elem
                                log(f"Found image input with: {selector}", "INFO")
                                break
                        except:
                            continue

                    if image_input:
                        # Set the file
                        abs_image_path = os.path.abspath(image_path)
                        image_input.set_input_files(abs_image_path)
                        log("Image file set, waiting for upload to complete...", "INFO")

                        # Wait for image preview with multiple selectors
                        image_uploaded = False
                        preview_selectors = [
                            'div[data-testid="attachments"] img',
                            'div[aria-label*="Image"] img',
                            'img[alt*="Image"]',
                            'div[data-testid="tweetPhoto"]'
                        ]

                        for preview_selector in preview_selectors:
                            try:
                                page.locator(preview_selector).first.wait_for(state='visible', timeout=15000)
                                log(f"Image preview detected with: {preview_selector}", "INFO")
                                image_uploaded = True
                                break
                            except:
                                continue

                        if not image_uploaded:
                            log("Image preview not detected after 15s, checking Post button state...", "WARNING")
                            time.sleep(2)
                        else:
                            # Image preview detected, wait for Twitter to process and enable Post button
                            log("Image preview detected, waiting for Post button to be enabled...", "INFO")
                            time.sleep(5)
                    else:
                        log("Could not find image upload input", "WARNING")

                except Exception as e:
                    log(f"Image upload failed: {e}", "ERROR")

            # Wait additional time for Twitter to enable the Post button
            log("Waiting for Post button to become enabled...", "INFO")
            time.sleep(3)

            # Check if we're already at the home feed (tweet already posted in previous attempt)
            try:
                current_url = page.url
                if '/home' in current_url or '/feed' in current_url:
                    # Check if compose box is not visible (already posted)
                    compose_box_visible = page.locator('div[data-testid="tweetTextarea_0"]').first.is_visible(timeout=2000)
                    if not compose_box_visible:
                        log("Tweet already posted (compose box not found, at home feed)", "INFO")
                        result['success'] = True
                        result['message'] = 'Tweet already posted successfully'
                        log(result['message'], "SUCCESS")
                        reset_error_count()
                        save_screenshot(page, "twitter_already_posted")
                        context.close()
                        return result
            except:
                pass

            # Find and click Post button - try multiple strategies
            post_button_selectors = [
                'button[data-testid="tweetButtonInline"]',
                'button[data-testid="tweetButton"]',
                'div[role="button"]:has-text("Post")',
                'div[role="button"]:has-text("Tweet")',
                'button:has-text("Post")',
                'button:has-text("Tweet")',
            ]

            post_button = None
            for selector in post_button_selectors:
                try:
                    element = page.locator(selector).first
                    if element.count() > 0 and element.is_visible(timeout=5000):
                        post_button = element
                        log(f"Found Post button with: {selector}", "INFO")
                        break
                except:
                    continue

            post_clicked = False

            if post_button:
                # Wait for button to be enabled (not disabled)
                log("Checking Post button state...", "INFO")

                # Poll for button to become enabled (wait up to 15 seconds)
                button_enabled = False
                for attempt in range(15):
                    try:
                        is_disabled = post_button.get_attribute('aria-disabled')
                        if is_disabled != 'true':
                            log(f"Post button is enabled after {attempt + 1} seconds", "INFO")
                            button_enabled = True
                            break
                        else:
                            if attempt == 0:
                                log("Post button is disabled, waiting for it to be enabled...", "INFO")
                            time.sleep(1)
                    except Exception as e:
                        log(f"Button state check error: {e}", "DEBUG")
                        time.sleep(1)

                if not button_enabled:
                    log("Post button still disabled after 15 seconds", "ERROR")
                    result['error'] = 'Post button disabled'
                    result['message'] = 'Post button remained disabled - Twitter may be processing the image'
                    log(result['message'], "ERROR")
                    save_screenshot(page, "twitter_button_disabled")
                    save_screenshot(page, "twitter_after_post")
                    context.close()
                    return result

                # Try keyboard shortcut first (most reliable)
                try:
                    log("Attempting keyboard shortcut (Ctrl+Enter)...", "INFO")
                    page.keyboard.press("Control+Enter")
                    time.sleep(5)

                    # Check if tweet was posted by looking for success indicators
                    # Don't check if compose box closed - Twitter shows a new one immediately
                    tweet_posted = False

                    # Check if the textarea is now empty (content was posted)
                    try:
                        textarea_content = page.locator('div[data-testid="tweetTextarea_0"]').first.inner_text()
                        if not textarea_content or len(textarea_content.strip()) == 0:
                            log("Textarea is empty - tweet posted successfully", "INFO")
                            tweet_posted = True
                    except:
                        pass

                    # Or check if we can see tweets in the feed
                    if not tweet_posted:
                        try:
                            page.locator('article[data-testid="tweet"]').first.wait_for(state='visible', timeout=5000)
                            log("Tweet feed visible - tweet posted successfully", "INFO")
                            tweet_posted = True
                        except:
                            pass

                    if tweet_posted:
                        log("Keyboard shortcut succeeded - tweet posted", "INFO")
                        post_clicked = True
                    else:
                        log("Could not verify tweet was posted after keyboard shortcut", "DEBUG")

                except Exception as e:
                    log(f"Keyboard shortcut failed: {e}", "DEBUG")

                # If keyboard shortcut didn't work, try click methods
                if not post_clicked:
                    click_methods = [
                        ("JavaScript click", lambda: page.evaluate("(element) => element.click()", post_button.element_handle())),
                        ("force click", lambda: post_button.click(force=True, timeout=5000)),
                        ("regular click", lambda: post_button.click(timeout=5000)),
                    ]

                    for method_name, click_func in click_methods:
                        if post_clicked:
                            break

                        try:
                            log(f"Attempting {method_name}...", "INFO")
                            click_func()
                            time.sleep(5)

                            # Check if tweet was posted (textarea empty or feed visible)
                            tweet_posted = False

                            try:
                                textarea_content = page.locator('div[data-testid="tweetTextarea_0"]').first.inner_text()
                                if not textarea_content or len(textarea_content.strip()) == 0:
                                    log(f"{method_name} succeeded - textarea is empty", "INFO")
                                    tweet_posted = True
                            except:
                                pass

                            if not tweet_posted:
                                try:
                                    page.locator('article[data-testid="tweet"]').first.wait_for(state='visible', timeout=3000)
                                    log(f"{method_name} succeeded - feed visible", "INFO")
                                    tweet_posted = True
                                except:
                                    pass

                            if tweet_posted:
                                post_clicked = True
                            else:
                                log(f"{method_name} did not trigger post", "DEBUG")

                        except Exception as e:
                            log(f"{method_name} failed: {e}", "DEBUG")

            if post_clicked:
                log("Tweet posted successfully", "INFO")
                time.sleep(5)

                # MANDATORY VERIFICATION - Check if tweet actually published
                log("Verifying tweet was published...", "INFO")
                success, post_url, error = verify_post_by_platform('twitter', page, post_content)

                if success:
                    result['success'] = True
                    result['post_url'] = post_url
                    result['message'] = f'Tweet posted successfully - URL: {post_url}'
                    log(result['message'], "SUCCESS")
                    reset_error_count()
                else:
                    result['success'] = False
                    result['error'] = error or 'Tweet verification failed'
                    result['message'] = f'Tweet may have failed - {error}'
                    log(result['message'], "ERROR")
            else:
                # All automated clicks failed
                result['error'] = 'Post button click failed'
                result['message'] = 'Could not click Post button or verify tweet was posted'
                log(result['message'], "ERROR")
                save_screenshot(page, "twitter_post_failed")

            save_screenshot(page, "twitter_after_post")
            context.close()

    except Exception as e:
        result['error'] = str(e)
        result['message'] = f'Error: {str(e)}'
        log(result['message'], "ERROR")
        handle_error(e, "post_to_twitter")

    return result


def authenticate_gmail():
    """
    Authenticate with Gmail API

    Returns:
        Gmail service object or None if authentication fails
    """
    try:
        creds = None

        # Check if we have saved credentials
        if os.path.exists(GMAIL_TOKEN_FILE):
            with open(GMAIL_TOKEN_FILE, 'rb') as token:
                creds = pickle.load(token)

        # If no valid credentials, let user log in
        if not creds or not creds.valid:
            if creds and creds.expired and creds.refresh_token:
                # Refresh expired credentials
                creds.refresh(Request())
            else:
                # Need to authenticate from scratch
                if not os.path.exists(GMAIL_CREDENTIALS_FILE):
                    log(f"Gmail credentials.json not found", "WARNING")
                    log("Download OAuth credentials from Google Cloud Console", "INFO")
                    log("Visit: https://console.cloud.google.com/apis/credentials", "INFO")
                    return None

                flow = InstalledAppFlow.from_client_secrets_file(
                    GMAIL_CREDENTIALS_FILE, GMAIL_SCOPES)
                creds = flow.run_local_server(port=0)

            # Save credentials for next time
            with open(GMAIL_TOKEN_FILE, 'wb') as token:
                pickle.dump(creds, token)

        # Build Gmail service
        service = build('gmail', 'v1', credentials=creds)
        log("Gmail authentication successful", "INFO")
        return service

    except Exception as e:
        log(f"Error authenticating Gmail: {e}", "ERROR")
        return None


def send_gmail(content, recipient, subject, source_file):
    """Send email via Gmail API"""
    result = {
        'success': False,
        'message': '',
        'error': None,
        'timestamp': get_iso_timestamp(),
        'source_file': source_file
    }

    if not recipient:
        result['error'] = 'Recipient required'
        result['message'] = 'Gmail requires RECIPIENT field'
        log(result['message'], "WARNING")
        return result

    if not subject:
        result['error'] = 'Subject required'
        result['message'] = 'Gmail requires SUBJECT field'
        log(result['message'], "WARNING")
        return result

    if degraded_mode:
        result['error'] = 'System in degraded mode'
        result['message'] = 'Skipping Gmail send due to system errors'
        log(result['message'], "WARNING")
        return result

    try:
        log("Starting Gmail send execution", "INFO")
        log(f"To: {recipient}", "INFO")
        log(f"Subject: {subject}", "INFO")

        # Authenticate
        service = authenticate_gmail()
        if not service:
            result['error'] = 'Gmail authentication failed'
            result['message'] = 'Could not authenticate with Gmail API'
            log(result['message'], "ERROR")
            return result

        # Create message
        message = MIMEMultipart()
        message['to'] = recipient
        message['subject'] = subject

        # Add body
        msg_body = MIMEText(content, 'plain')
        message.attach(msg_body)

        # Encode message
        raw_message = base64.urlsafe_b64encode(message.as_bytes()).decode('utf-8')

        # Send message
        send_message = service.users().messages().send(
            userId='me',
            body={'raw': raw_message}
        ).execute()

        log(f"Email sent successfully. Message ID: {send_message['id']}", "INFO")

        result['success'] = True
        result['message'] = 'Email sent successfully'
        log(result['message'], "SUCCESS")
        reset_error_count()

    except Exception as e:
        result['error'] = str(e)
        result['message'] = f'Error: {str(e)}'
        log(result['message'], "ERROR")
        handle_error(e, "send_gmail")

    return result


def send_whatsapp(content, recipient, source_file):
    """Send WhatsApp message (placeholder - requires WhatsApp Web automation)"""
    result = {
        'success': False,
        'message': '',
        'error': None,
        'timestamp': get_iso_timestamp(),
        'source_file': source_file
    }

    result['error'] = 'WhatsApp integration not yet implemented'
    result['message'] = 'WhatsApp sending requires Web automation - coming soon'
    log(result['message'], "WARNING")

    return result


def execute_platform_task(task_data, filename):
    """Route task to appropriate platform"""
    platform = task_data.get('platform', 'linkedin')
    content = task_data['content']
    image_path = task_data.get('image_path')
    recipient = task_data.get('recipient')
    subject = task_data.get('subject')

    log(f"   🚀 Executing {platform.upper()} task: {filename}", "INFO")
    log(f"   Platform: {platform}", "DEBUG")
    log(f"   Content length: {len(content)} chars", "DEBUG")
    log(f"   Image: {image_path if image_path else 'None'}", "DEBUG")

    if platform == 'linkedin':
        log(f"   → Calling post_to_linkedin()...", "DEBUG")
        return post_to_linkedin(content, filename, image_path)
    elif platform == 'facebook':
        log(f"   → Calling post_to_facebook()...", "DEBUG")
        return post_to_facebook(content, filename, image_path)
    elif platform == 'instagram':
        log(f"   → Calling post_to_instagram()...", "DEBUG")
        return post_to_instagram(content, filename, image_path)
    elif platform == 'twitter':
        log(f"   → Calling post_to_twitter()...", "DEBUG")
        return post_to_twitter(content, filename, image_path)
    elif platform == 'gmail':
        log(f"   → Calling send_gmail()...", "DEBUG")
        return send_gmail(content, recipient, subject, filename)
    elif platform == 'whatsapp':
        log(f"   → Calling send_whatsapp()...", "DEBUG")
        return send_whatsapp(content, recipient, filename)
    else:
        log(f"   ✗ Unknown platform: {platform}", "ERROR")
        return {
            'success': False,
            'message': f'Unknown platform: {platform}',
            'error': f'Platform {platform} not supported',
            'timestamp': get_iso_timestamp(),
            'source_file': filename
        }


def log_to_json(log_data):
    """Log execution to JSON"""
    try:
        os.makedirs(LOGS_FOLDER, exist_ok=True)
        log_file = os.path.join(LOGS_FOLDER, f"{get_date_string()}_linkedin_posts.json")

        logs = []
        if os.path.exists(log_file):
            try:
                with open(log_file, 'r') as f:
                    logs = json.load(f)
            except:
                logs = []

        logs.append(log_data)

        with open(log_file, 'w') as f:
            json.dump(logs, f, indent=2)

        log("Logged to JSON", "DEBUG")

    except Exception as e:
        log(f"Failed to write JSON log: {e}", "ERROR")


def update_dashboard(task_description):
    """Update dashboard with completed task"""
    try:
        if not os.path.exists(DASHBOARD_FILE):
            return

        with open(DASHBOARD_FILE, 'r', encoding='utf-8') as f:
            content = f.read()

        timestamp = datetime.now(timezone.utc).strftime("%Y-%m-%d %I:%M %p")
        new_entry = f"- **{timestamp}** - {task_description}\n"

        if "## Completed Tasks" in content:
            content = content.replace(
                "## Completed Tasks\n\n",
                f"## Completed Tasks\n\n{new_entry}"
            )

        with open(DASHBOARD_FILE, 'w', encoding='utf-8') as f:
            f.write(content)

        log("Dashboard updated", "INFO")

    except Exception as e:
        log(f"Failed to update dashboard: {e}", "ERROR")


def move_to_done(source_file, source_folder):
    """Move file to Done folder and handle related auto_post files"""
    try:
        source_path = os.path.join(source_folder, source_file)
        dest_path = os.path.join(DONE_FOLDER, source_file)

        os.makedirs(DONE_FOLDER, exist_ok=True)
        shutil.move(source_path, dest_path)
        log(f"Moved to Done: {source_file}", "INFO")

        # Check if there's a corresponding auto_post file
        if not source_file.startswith('auto_post_'):
            auto_post_file = f"auto_post_{source_file}"
            auto_post_path = os.path.join(source_folder, auto_post_file)

            if os.path.exists(auto_post_path):
                # Move auto_post file to Done as well (it's a duplicate)
                auto_post_dest = os.path.join(DONE_FOLDER, auto_post_file)
                shutil.move(auto_post_path, auto_post_dest)
                log(f"Moved related auto_post file to Done: {auto_post_file}", "INFO")

        # If this IS an auto_post file, check if original exists and move it too
        elif source_file.startswith('auto_post_'):
            original_file = source_file.replace('auto_post_', '', 1)
            original_path = os.path.join(source_folder, original_file)

            if os.path.exists(original_path):
                original_dest = os.path.join(DONE_FOLDER, original_file)
                shutil.move(original_path, original_dest)
                log(f"Moved related original file to Done: {original_file}", "INFO")

        return True
    except Exception as e:
        log(f"Failed to move file: {e}", "ERROR")
        return False


# ============================================================================
# TASK PROCESSOR
# ============================================================================

def process_linkedin_tasks():
    """
    STRICT WORKFLOW PROCESSOR
    Enforces: Inbox → Needs_Approval → Needs_Action → Approved → Done
    """
    try:
        log("=" * 70, "INFO")
        log("🔍 STRICT WORKFLOW - CHECKING FOR TASKS", "INFO")
        log("=" * 70, "INFO")

        # STEP 1: Process Inbox → Needs_Approval
        process_inbox_to_approval()

        # STEP 2: Process Needs_Approval → Needs_Action
        process_approval_to_action()

        # STEP 3: Process Needs_Action → Approved (with execution)
        process_action_to_approved()

        # STEP 4: Process Approved → Done
        process_approved_to_done()

    except Exception as e:
        log(f"Error in workflow processor: {e}", "ERROR")
        handle_error(e, "process_linkedin_tasks")


def process_inbox_to_approval():
    """STEP 1: Inbox → Needs_Approval (Assign TASK_ID, Check Duplicates)"""
    log("\n📥 STEP 1: Processing Inbox → Needs_Approval", "INFO")

    if not os.path.exists(INBOX_FOLDER):
        return

    files = [f for f in os.listdir(INBOX_FOLDER) if f.endswith('.txt') and not f.startswith('metadata_')]

    if not files:
        log("   No files in Inbox", "DEBUG")
        return

    for filename in files:
        filepath = os.path.join(INBOX_FOLDER, filename)

        log(f"\n📄 Processing: {filename}", "INFO")

        # Generate TASK_ID
        task_id, content = generate_task_id_from_file(filepath)

        if not task_id:
            log(f"   ✗ Failed to generate TASK_ID", "ERROR")
            move_file_with_state(filename, INBOX_FOLDER, ERRORS_FOLDER)
            continue

        log(f"   TASK_ID: {task_id}", "INFO")

        # LOOP PREVENTION: Check if already processed
        if check_if_already_processed(task_id):
            log(f"   ⚠ TASK_ID already processed - SKIPPING (Loop Prevention)", "WARNING")
            continue

        # Check file status marker
        if check_file_completed_status(filepath):
            log(f"   ⚠ File marked COMPLETED - SKIPPING (Loop Prevention)", "WARNING")
            continue

        # Register task
        task_tracker.register_task(task_id, filename, "inbox")

        # Move to Needs_Approval
        try:
            move_file_with_state(filename, INBOX_FOLDER, NEEDS_APPROVAL_FOLDER, task_id)
            task_tracker.update_state(task_id, "needs_approval")
            log(f"   ✓ Moved to Needs_Approval", "SUCCESS")
        except Exception as e:
            log(f"   ✗ Failed to move: {e}", "ERROR")


def process_approval_to_action():
    """STEP 2: Needs_Approval → Needs_Action (Validate Format)"""
    log("\n✅ STEP 2: Validating Needs_Approval → Needs_Action", "INFO")

    if not os.path.exists(NEEDS_APPROVAL_FOLDER):
        return

    files = [f for f in os.listdir(NEEDS_APPROVAL_FOLDER) if f.endswith('.txt') and not f.startswith('metadata_')]

    if not files:
        log("   No files in Needs_Approval", "DEBUG")
        return

    for filename in files:
        filepath = os.path.join(NEEDS_APPROVAL_FOLDER, filename)

        log(f"\n📄 Validating: {filename}", "INFO")

        # Get TASK_ID
        with open(filepath, 'r', encoding='utf-8') as f:
            content = f.read()

        task_id_match = re.search(r'TASK_ID:\s*(.+)', content)
        if not task_id_match:
            log(f"   ✗ No TASK_ID found", "ERROR")
            move_file_with_state(filename, NEEDS_APPROVAL_FOLDER, ERRORS_FOLDER)
            continue

        task_id = task_id_match.group(1).strip()
        log(f"   TASK_ID: {task_id}", "INFO")

        # Validate format
        is_valid, error_msg = validate_file_format(filepath)

        if not is_valid:
            log(f"   ✗ Validation failed: {error_msg}", "ERROR")
            move_file_with_state(filename, NEEDS_APPROVAL_FOLDER, ERRORS_FOLDER, task_id)
            task_tracker.update_state(task_id, "errors", {"error": error_msg})

            # Extract platform for log
            platform_match = re.search(r'PLATFORM:\s*(\w+)', content, re.IGNORECASE)
            platform = platform_match.group(1) if platform_match else "unknown"

            create_task_log_file(task_id, platform, "FAILED", error=error_msg)
            continue

        # Move to Needs_Action
        try:
            move_file_with_state(filename, NEEDS_APPROVAL_FOLDER, NEEDS_ACTION_FOLDER, task_id)
            task_tracker.update_state(task_id, "needs_action")
            log(f"   ✓ Validation passed - Moved to Needs_Action", "SUCCESS")
        except Exception as e:
            log(f"   ✗ Failed to move: {e}", "ERROR")


def process_action_to_approved():
    """STEP 3: Needs_Action → Approved (Execute with Verification)"""
    log("\n🚀 STEP 3: Executing Needs_Action → Approved", "INFO")

    if not os.path.exists(NEEDS_ACTION_FOLDER):
        return

    files = [f for f in os.listdir(NEEDS_ACTION_FOLDER) if f.endswith('.txt') and not f.startswith('metadata_')]

    if not files:
        log("   No files in Needs_Action", "DEBUG")
        return

    for filename in files:
        filepath = os.path.join(NEEDS_ACTION_FOLDER, filename)

        log(f"\n📄 Executing: {filename}", "INFO")

        # Get TASK_ID
        with open(filepath, 'r', encoding='utf-8') as f:
            content = f.read()

        task_id_match = re.search(r'TASK_ID:\s*(.+)', content)
        if not task_id_match:
            log(f"   ✗ No TASK_ID found", "ERROR")
            continue

        task_id = task_id_match.group(1).strip()
        log(f"   TASK_ID: {task_id}", "INFO")

        # Parse task file
        log(f"   📖 Parsing file...", "INFO")
        task_data = parse_task_file(filepath)

        if not task_data:
            log(f"   ✗ Failed to parse file", "ERROR")
            move_file_with_state(filename, NEEDS_ACTION_FOLDER, ERRORS_FOLDER, task_id)
            task_tracker.update_state(task_id, "errors", {"error": "Parse failed"})
            create_task_log_file(task_id, "unknown", "FAILED", error="Failed to parse file")
            continue

        platform = task_data.get('platform', 'unknown')
        log(f"   Platform: {platform.upper()}", "INFO")

        # Execute with retry (max 2 attempts)
        result = None
        for attempt in range(1, MAX_RETRIES + 1):
            log(f"   🔄 Attempt {attempt}/{MAX_RETRIES}", "INFO")

            result = execute_platform_task(task_data, filename)

            if result and result.get('success'):
                break

            if attempt < MAX_RETRIES:
                log(f"   ⚠ Attempt {attempt} failed, retrying in {RETRY_DELAY}s...", "WARNING")
                time.sleep(RETRY_DELAY)

        if not result or not result.get('success'):
            # FAILED after retries → Move to Errors
            error_msg = result.get('message', 'Unknown error') if result else 'Execution failed'
            log(f"   ✗ FAILED after {MAX_RETRIES} attempts: {error_msg}", "ERROR")

            move_file_with_state(filename, NEEDS_ACTION_FOLDER, ERRORS_FOLDER, task_id)
            task_tracker.update_state(task_id, "errors", {"error": error_msg})
            create_task_log_file(task_id, platform, "FAILED", error=error_msg)
            continue

        # SUCCESS → Move to Approved
        log(f"   ✓ Execution successful", "SUCCESS")

        # Get post URL from result (if available)
        post_url = result.get('post_url', result.get('message', 'N/A'))

        try:
            move_file_with_state(filename, NEEDS_ACTION_FOLDER, APPROVED_FOLDER, task_id)
            task_tracker.update_state(task_id, "approved", {"post_url": post_url})
            log(f"   ✓ Moved to Approved", "SUCCESS")

            # Create success log
            create_task_log_file(task_id, platform, "SUCCESS", post_url=post_url)

        except Exception as e:
            log(f"   ✗ Failed to move to Approved: {e}", "ERROR")

        # Wait before next task
        time.sleep(5)


def process_approved_to_done():
    """STEP 4: Approved → Done (Mark Completed)"""
    log("\n✅ STEP 4: Finalizing Approved → Done", "INFO")

    if not os.path.exists(APPROVED_FOLDER):
        return

    files = [f for f in os.listdir(APPROVED_FOLDER) if f.endswith('.txt') and not f.startswith('metadata_')]

    if not files:
        log("   No files in Approved", "DEBUG")
        return

    for filename in files:
        filepath = os.path.join(APPROVED_FOLDER, filename)

        log(f"\n📄 Finalizing: {filename}", "INFO")

        # Get TASK_ID
        with open(filepath, 'r', encoding='utf-8') as f:
            content = f.read()

        task_id_match = re.search(r'TASK_ID:\s*(.+)', content)
        if not task_id_match:
            log(f"   ✗ No TASK_ID found", "ERROR")
            continue

        task_id = task_id_match.group(1).strip()

        # Mark as completed
        mark_file_completed(filepath)

        # Move to Done
        try:
            move_file_with_state(filename, APPROVED_FOLDER, DONE_FOLDER, task_id)
            task_tracker.update_state(task_id, "done")
            log(f"   ✓ Moved to Done - Task Complete", "SUCCESS")

            # Move metadata files
            metadata_file = f"metadata_{filename}.md"
            metadata_path = os.path.join(APPROVED_FOLDER, metadata_file)
            if os.path.exists(metadata_path):
                shutil.move(metadata_path, os.path.join(DONE_FOLDER, metadata_file))
                log(f"   ✓ Moved metadata", "DEBUG")

            # Handle auto_post duplicates
            if not filename.startswith('auto_post_'):
                auto_post_file = f"auto_post_{filename}"
                for folder in [NEEDS_ACTION_FOLDER, APPROVED_FOLDER]:
                    auto_post_path = os.path.join(folder, auto_post_file)
                    if os.path.exists(auto_post_path):
                        shutil.move(auto_post_path, os.path.join(DONE_FOLDER, auto_post_file))
                        log(f"   ✓ Moved duplicate auto_post file", "DEBUG")

        except Exception as e:
            log(f"   ✗ Failed to move to Done: {e}", "ERROR")

    log("✓ Workflow cycle completed\n", "INFO")


# ============================================================================
# MAIN LOOP
# ============================================================================

def main():
    """Main function - integrated watcher and executor"""

    print("=" * 70)
    print("  MASTER WATCHER - FULLY INTEGRATED AI EMPLOYEE SYSTEM")
    print("=" * 70)
    print()
    print("This system will:")
    print("  1. Monitor Inbox folder for new files")
    print("  2. Auto-detect platform from PLATFORM: tag")
    print("  3. Route to correct platform (LinkedIn/Facebook/Instagram/Twitter)")
    print("  4. Auto-generate optimized posts from topics")
    print("  5. Schedule posts for specific dates/times")
    print("  6. Move files to Needs_Action automatically")
    print("  7. Process tasks from Needs_Action and Approved folders")
    print("  8. Execute posts automatically to correct platform")
    print("  9. Update Dashboard and create logs")
    print("  10. Move completed tasks to Done folder")
    print()
    print("Supported Platforms:")
    print("  • LinkedIn (PLATFORM: linkedin)")
    print("  • Facebook (PLATFORM: facebook)")
    print("  • Instagram (PLATFORM: instagram) - requires image")
    print("  • Twitter/X (PLATFORM: twitter) - 280 char limit")
    print("  • Gmail (PLATFORM: gmail)")
    print("  • WhatsApp (PLATFORM: whatsapp)")
    print()
    print("Workflow:")
    print("  Inbox -> Platform Detection -> Needs_Action -> Platform Executor -> Done")
    print()
    print("Auto-Post Features:")
    print("  * Add 'PLATFORM: instagram' to specify platform")
    print("  * Add 'AUTO_POST: true' or 'TOPIC: your topic' to trigger")
    print("  * Add 'SCHEDULE: 2026-03-20 14:30' for scheduled posts")
    print("  * Add 'SCHEDULE: immediate' for instant posting")
    print()
    print("Just drop files in AI_Employee_Vault/Inbox/ and watch!")
    print()
    print("Press Ctrl+C to stop")
    print("=" * 70)
    print()

    log("Master Watcher started", "INFO")
    log(f"Monitoring Inbox: {INBOX_FOLDER}", "INFO")
    log(f"Processing tasks from: {NEEDS_ACTION_FOLDER}", "INFO")
    log(f"Scheduled posts folder: {SCHEDULED_FOLDER}", "INFO")
    log(f"Inbox check interval: {INBOX_CHECK_INTERVAL} seconds", "INFO")
    log(f"Task check interval: {TASK_CHECK_INTERVAL} seconds", "INFO")
    print()

    last_inbox_check = 0
    last_task_check = 0
    last_schedule_check = 0

    try:
        while True:
            current_time = time.time()

            # Check inbox every 5 seconds
            if current_time - last_inbox_check >= INBOX_CHECK_INTERVAL:
                log(f"\n⏰ [{datetime.now(timezone.utc).strftime('%H:%M:%S')}] Checking Inbox...", "DEBUG")
                check_inbox()
                last_inbox_check = current_time

            # Check scheduled posts every 30 seconds
            if current_time - last_schedule_check >= 30:
                log(f"\n⏰ [{datetime.now(timezone.utc).strftime('%H:%M:%S')}] Checking Scheduled Posts...", "DEBUG")
                check_scheduled_posts()
                last_schedule_check = current_time

            # Check for tasks every 10 seconds
            if current_time - last_task_check >= TASK_CHECK_INTERVAL:
                log(f"\n⏰ [{datetime.now(timezone.utc).strftime('%H:%M:%S')}] Checking for Tasks...", "DEBUG")
                process_linkedin_tasks()
                last_task_check = current_time

            time.sleep(1)

    except KeyboardInterrupt:
        print()
        log("=" * 70, "INFO")
        log("Master Watcher stopped by user", "INFO")
        log(f"Total inbox files processed: {len(processed_inbox_files)}", "INFO")
        log(f"Total tasks executed: {len(processed_task_files)}", "INFO")
        log("=" * 70, "INFO")
        sys.exit(0)

    except Exception as e:
        log(f"Fatal error: {e}", "ERROR")
        sys.exit(1)


if __name__ == "__main__":
    main()
