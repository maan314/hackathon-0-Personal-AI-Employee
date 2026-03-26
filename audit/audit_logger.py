#!/usr/bin/env python3
"""
Comprehensive Audit Logger - Gold Tier
Centralized logging system for all AI Employee actions
"""

import os
import json
from datetime import datetime, timezone
from pathlib import Path


# Configuration
AUDIT_LOGS_DIR = "audit/logs"
MASTER_LOG_FILE = "audit/logs/master_audit.log"
JSON_LOG_DIR = "audit/logs/json"


class AuditLogger:
    """Centralized audit logger for all system actions"""

    def __init__(self):
        """Initialize audit logger"""
        self.ensure_directories()

    def ensure_directories(self):
        """Ensure all log directories exist"""
        os.makedirs(AUDIT_LOGS_DIR, exist_ok=True)
        os.makedirs(JSON_LOG_DIR, exist_ok=True)

    def get_timestamp(self):
        """Get current timestamp in readable format"""
        return datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M:%S")

    def get_iso_timestamp(self):
        """Get current timestamp in ISO 8601 format"""
        return datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")

    def get_date_string(self):
        """Get current date string"""
        return datetime.now(timezone.utc).strftime("%Y-%m-%d")

    def log(self, action, platform, status, details=None, error=None):
        """
        Log an action to both text and JSON logs

        Args:
            action: Action performed (e.g., "post_created", "message_sent")
            platform: Platform name (e.g., "linkedin", "facebook", "twitter")
            status: Status (e.g., "success", "failed", "pending")
            details: Additional details dictionary
            error: Error message if failed
        """
        timestamp = self.get_timestamp()
        iso_timestamp = self.get_iso_timestamp()

        # Create log entry
        log_entry = {
            'timestamp': iso_timestamp,
            'action': action,
            'platform': platform,
            'status': status,
            'details': details or {},
            'error': error
        }

        # Write to master text log
        self._write_text_log(timestamp, action, platform, status, error)

        # Write to JSON log
        self._write_json_log(platform, log_entry)

        # Print to console
        level = "SUCCESS" if status == "success" else "ERROR" if status == "failed" else "INFO"
        print(f"[{timestamp}] [{level}] {platform.upper()}: {action} - {status}")

    def _write_text_log(self, timestamp, action, platform, status, error):
        """Write to master text log file"""
        try:
            log_line = f"[{timestamp}] [{platform.upper()}] {action} - {status}"
            if error:
                log_line += f" | Error: {error}"
            log_line += "\n"

            with open(MASTER_LOG_FILE, 'a', encoding='utf-8') as f:
                f.write(log_line)

        except Exception as e:
            print(f"Failed to write text log: {e}")

    def _write_json_log(self, platform, log_entry):
        """Write to platform-specific JSON log"""
        try:
            date_str = self.get_date_string()
            json_file = os.path.join(JSON_LOG_DIR, f"{date_str}_{platform}.json")

            # Load existing logs
            logs = []
            if os.path.exists(json_file):
                try:
                    with open(json_file, 'r', encoding='utf-8') as f:
                        logs = json.load(f)
                except:
                    logs = []

            # Append new log
            logs.append(log_entry)

            # Save logs
            with open(json_file, 'w', encoding='utf-8') as f:
                json.dump(logs, f, indent=2)

        except Exception as e:
            print(f"Failed to write JSON log: {e}")

    def log_linkedin_post(self, success, filename, content_length, error=None):
        """Log LinkedIn post action"""
        self.log(
            action="linkedin_post",
            platform="linkedin",
            status="success" if success else "failed",
            details={
                'filename': filename,
                'content_length': content_length
            },
            error=error
        )

    def log_facebook_post(self, success, content, error=None):
        """Log Facebook post action"""
        self.log(
            action="facebook_post",
            platform="facebook",
            status="success" if success else "failed",
            details={
                'content_preview': content[:100] if content else None
            },
            error=error
        )

    def log_instagram_post(self, success, content, error=None):
        """Log Instagram post action"""
        self.log(
            action="instagram_post",
            platform="instagram",
            status="success" if success else "failed",
            details={
                'content_preview': content[:100] if content else None
            },
            error=error
        )

    def log_twitter_post(self, success, content, error=None):
        """Log Twitter post action"""
        self.log(
            action="twitter_post",
            platform="twitter",
            status="success" if success else "failed",
            details={
                'content_preview': content[:100] if content else None
            },
            error=error
        )

    def log_email_sent(self, success, recipient, subject, error=None):
        """Log email sent action"""
        self.log(
            action="email_sent",
            platform="gmail",
            status="success" if success else "failed",
            details={
                'recipient': recipient,
                'subject': subject
            },
            error=error
        )

    def log_whatsapp_message(self, success, recipient, message, error=None):
        """Log WhatsApp message action"""
        self.log(
            action="whatsapp_message",
            platform="whatsapp",
            status="success" if success else "failed",
            details={
                'recipient': recipient,
                'message_preview': message[:50] if message else None
            },
            error=error
        )

    def log_odoo_action(self, success, action_type, details=None, error=None):
        """Log Odoo accounting action"""
        self.log(
            action=f"odoo_{action_type}",
            platform="odoo",
            status="success" if success else "failed",
            details=details,
            error=error
        )

    def log_file_detected(self, filename, source_folder):
        """Log file detection"""
        self.log(
            action="file_detected",
            platform="file_watcher",
            status="success",
            details={
                'filename': filename,
                'source': source_folder
            }
        )

    def log_task_processed(self, success, task_name, error=None):
        """Log task processing"""
        self.log(
            action="task_processed",
            platform="orchestrator",
            status="success" if success else "failed",
            details={
                'task_name': task_name
            },
            error=error
        )

    def get_daily_summary(self, date=None):
        """
        Get summary of all actions for a specific date

        Args:
            date: Date string (YYYY-MM-DD), defaults to today

        Returns:
            Dictionary with summary statistics
        """
        if not date:
            date = self.get_date_string()

        summary = {
            'date': date,
            'total_actions': 0,
            'successful_actions': 0,
            'failed_actions': 0,
            'by_platform': {}
        }

        # Read all JSON logs for the date
        for json_file in Path(JSON_LOG_DIR).glob(f"{date}_*.json"):
            try:
                with open(json_file, 'r', encoding='utf-8') as f:
                    logs = json.load(f)

                platform = json_file.stem.replace(f"{date}_", "")

                platform_stats = {
                    'total': len(logs),
                    'success': sum(1 for log in logs if log['status'] == 'success'),
                    'failed': sum(1 for log in logs if log['status'] == 'failed')
                }

                summary['by_platform'][platform] = platform_stats
                summary['total_actions'] += platform_stats['total']
                summary['successful_actions'] += platform_stats['success']
                summary['failed_actions'] += platform_stats['failed']

            except Exception as e:
                print(f"Error reading {json_file}: {e}")

        return summary

    def generate_summary_report(self, days=7):
        """
        Generate summary report for last N days

        Args:
            days: Number of days to include

        Returns:
            String report
        """
        report = "=" * 70 + "\n"
        report += f"AUDIT SUMMARY - Last {days} Days\n"
        report += "=" * 70 + "\n\n"

        # Get summaries for each day
        from datetime import timedelta
        today = datetime.now(timezone.utc)

        total_actions = 0
        total_success = 0
        total_failed = 0

        for i in range(days):
            date = (today - timedelta(days=i)).strftime("%Y-%m-%d")
            summary = self.get_daily_summary(date)

            if summary['total_actions'] > 0:
                report += f"Date: {date}\n"
                report += f"  Total Actions: {summary['total_actions']}\n"
                report += f"  Successful: {summary['successful_actions']}\n"
                report += f"  Failed: {summary['failed_actions']}\n"

                for platform, stats in summary['by_platform'].items():
                    report += f"    {platform.upper()}: {stats['success']}/{stats['total']} successful\n"

                report += "\n"

                total_actions += summary['total_actions']
                total_success += summary['successful_actions']
                total_failed += summary['failed_actions']

        report += "=" * 70 + "\n"
        report += f"TOTALS:\n"
        report += f"  Total Actions: {total_actions}\n"
        report += f"  Successful: {total_success}\n"
        report += f"  Failed: {total_failed}\n"
        report += f"  Success Rate: {(total_success/total_actions*100) if total_actions > 0 else 0:.1f}%\n"
        report += "=" * 70 + "\n"

        return report


# Global instance
audit_logger = AuditLogger()


# Convenience functions
def log_action(action, platform, status, details=None, error=None):
    """Convenience function to log an action"""
    audit_logger.log(action, platform, status, details, error)


def get_daily_summary(date=None):
    """Convenience function to get daily summary"""
    return audit_logger.get_daily_summary(date)


def generate_summary_report(days=7):
    """Convenience function to generate summary report"""
    return audit_logger.generate_summary_report(days)


if __name__ == "__main__":
    # Test the audit logger
    print("Testing Audit Logger...")

    logger = AuditLogger()

    # Test various log types
    logger.log_linkedin_post(True, "test_post.txt", 500)
    logger.log_facebook_post(True, "Test Facebook post content")
    logger.log_twitter_post(False, "Test tweet", error="API rate limit exceeded")
    logger.log_file_detected("new_task.txt", "Inbox")

    # Generate summary
    print("\n" + logger.generate_summary_report(days=1))
