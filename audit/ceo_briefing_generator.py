#!/usr/bin/env python3
"""
CEO Briefing Generator - Gold Tier
Generates weekly business and accounting audit with CEO briefing
"""

import os
import sys
import json
from datetime import datetime, timezone, timedelta
from pathlib import Path

# Add parent directory to path
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from audit.audit_logger import audit_logger


class CEOBriefingGenerator:
    """Generate comprehensive CEO briefing from all systems"""

    def __init__(self):
        """Initialize briefing generator"""
        self.reports_dir = "audit/reports/weekly_ceo_briefing"
        os.makedirs(self.reports_dir, exist_ok=True)

    def get_timestamp(self):
        """Get current timestamp"""
        return datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M:%S")

    def get_week_range(self):
        """Get date range for current week"""
        today = datetime.now(timezone.utc)
        start_of_week = today - timedelta(days=today.weekday())
        end_of_week = start_of_week + timedelta(days=6)

        return start_of_week.strftime("%Y-%m-%d"), end_of_week.strftime("%Y-%m-%d")

    def get_social_media_summary(self):
        """Get summary of all social media activity"""
        summary = {
            'linkedin': {'posts': 0, 'success': 0, 'failed': 0},
            'facebook': {'posts': 0, 'success': 0, 'failed': 0},
            'instagram': {'posts': 0, 'success': 0, 'failed': 0},
            'twitter': {'posts': 0, 'success': 0, 'failed': 0}
        }

        # Get data from audit logs for last 7 days
        for i in range(7):
            date = (datetime.now(timezone.utc) - timedelta(days=i)).strftime("%Y-%m-%d")
            daily_summary = audit_logger.get_daily_summary(date)

            for platform in ['linkedin', 'facebook', 'instagram', 'twitter']:
                if platform in daily_summary['by_platform']:
                    stats = daily_summary['by_platform'][platform]
                    summary[platform]['posts'] += stats['total']
                    summary[platform]['success'] += stats['success']
                    summary[platform]['failed'] += stats['failed']

        return summary

    def get_communication_summary(self):
        """Get summary of email and messaging activity"""
        summary = {
            'gmail': {'sent': 0, 'success': 0, 'failed': 0},
            'whatsapp': {'sent': 0, 'success': 0, 'failed': 0}
        }

        # Get data from audit logs for last 7 days
        for i in range(7):
            date = (datetime.now(timezone.utc) - timedelta(days=i)).strftime("%Y-%m-%d")
            daily_summary = audit_logger.get_daily_summary(date)

            for platform in ['gmail', 'whatsapp']:
                if platform in daily_summary['by_platform']:
                    stats = daily_summary['by_platform'][platform]
                    summary[platform]['sent'] += stats['total']
                    summary[platform]['success'] += stats['success']
                    summary[platform]['failed'] += stats['failed']

        return summary

    def get_odoo_summary(self):
        """Get Odoo accounting summary"""
        try:
            # Try to import and get Odoo data
            from mcp_servers.odoo_mcp.server import OdooClient, OdooAccountingMCP, load_config

            config = load_config()
            client = OdooClient(config['url'], config['db'], config['username'], config['password'])
            mcp = OdooAccountingMCP(client)

            return mcp.get_business_summary()

        except Exception as e:
            return {
                'error': f'Odoo not connected: {str(e)}',
                'note': 'Install and configure Odoo to see accounting data'
            }

    def get_system_health(self):
        """Get overall system health metrics"""
        # Get total actions from last 7 days
        total_actions = 0
        total_success = 0
        total_failed = 0

        for i in range(7):
            date = (datetime.now(timezone.utc) - timedelta(days=i)).strftime("%Y-%m-%d")
            daily_summary = audit_logger.get_daily_summary(date)

            total_actions += daily_summary['total_actions']
            total_success += daily_summary['successful_actions']
            total_failed += daily_summary['failed_actions']

        success_rate = (total_success / total_actions * 100) if total_actions > 0 else 0

        return {
            'total_actions': total_actions,
            'successful_actions': total_success,
            'failed_actions': total_failed,
            'success_rate': success_rate,
            'health_status': 'Excellent' if success_rate >= 95 else 'Good' if success_rate >= 85 else 'Needs Attention'
        }

    def generate_briefing(self):
        """Generate comprehensive CEO briefing"""

        week_start, week_end = self.get_week_range()

        briefing = "=" * 80 + "\n"
        briefing += "CEO WEEKLY BRIEFING\n"
        briefing += "AI Employee System Performance Report\n"
        briefing += "=" * 80 + "\n\n"

        briefing += f"Report Generated: {self.get_timestamp()} UTC\n"
        briefing += f"Week: {week_start} to {week_end}\n\n"

        # Executive Summary
        briefing += "=" * 80 + "\n"
        briefing += "EXECUTIVE SUMMARY\n"
        briefing += "=" * 80 + "\n\n"

        system_health = self.get_system_health()
        briefing += f"System Health: {system_health['health_status']}\n"
        briefing += f"Total Actions Executed: {system_health['total_actions']}\n"
        briefing += f"Success Rate: {system_health['success_rate']:.1f}%\n"
        briefing += f"Failed Actions: {system_health['failed_actions']}\n\n"

        # Social Media Performance
        briefing += "=" * 80 + "\n"
        briefing += "SOCIAL MEDIA PERFORMANCE\n"
        briefing += "=" * 80 + "\n\n"

        social_summary = self.get_social_media_summary()

        for platform, stats in social_summary.items():
            if stats['posts'] > 0:
                success_rate = (stats['success'] / stats['posts'] * 100) if stats['posts'] > 0 else 0
                briefing += f"{platform.upper()}:\n"
                briefing += f"  Total Posts: {stats['posts']}\n"
                briefing += f"  Successful: {stats['success']}\n"
                briefing += f"  Failed: {stats['failed']}\n"
                briefing += f"  Success Rate: {success_rate:.1f}%\n\n"

        # Communication Summary
        briefing += "=" * 80 + "\n"
        briefing += "COMMUNICATION SUMMARY\n"
        briefing += "=" * 80 + "\n\n"

        comm_summary = self.get_communication_summary()

        for platform, stats in comm_summary.items():
            if stats['sent'] > 0:
                success_rate = (stats['success'] / stats['sent'] * 100) if stats['sent'] > 0 else 0
                briefing += f"{platform.upper()}:\n"
                briefing += f"  Messages Sent: {stats['sent']}\n"
                briefing += f"  Successful: {stats['success']}\n"
                briefing += f"  Failed: {stats['failed']}\n"
                briefing += f"  Success Rate: {success_rate:.1f}%\n\n"

        # Accounting Summary
        briefing += "=" * 80 + "\n"
        briefing += "ACCOUNTING SUMMARY (ODOO)\n"
        briefing += "=" * 80 + "\n\n"

        odoo_summary = self.get_odoo_summary()

        if 'error' in odoo_summary:
            briefing += f"Status: {odoo_summary['error']}\n"
            briefing += f"Note: {odoo_summary.get('note', '')}\n\n"
        else:
            briefing += f"Revenue: ${odoo_summary['revenue']['total']:,.2f}\n"
            briefing += f"  Invoices: {odoo_summary['revenue']['invoice_count']}\n\n"
            briefing += f"Expenses: ${odoo_summary['expenses']['total']:,.2f}\n"
            briefing += f"  Bills: {odoo_summary['expenses']['bill_count']}\n\n"
            briefing += f"Profit: ${odoo_summary['profit']:,.2f}\n\n"
            briefing += f"Pending:\n"
            briefing += f"  Invoices: {odoo_summary['pending']['invoices']}\n"
            briefing += f"  Bills: {odoo_summary['pending']['bills']}\n\n"

        # Recommendations
        briefing += "=" * 80 + "\n"
        briefing += "RECOMMENDATIONS\n"
        briefing += "=" * 80 + "\n\n"

        recommendations = []

        if system_health['failed_actions'] > 0:
            recommendations.append(f"• Review {system_health['failed_actions']} failed actions for root cause analysis")

        if system_health['success_rate'] < 95:
            recommendations.append(f"• System success rate at {system_health['success_rate']:.1f}% - investigate failures")

        for platform, stats in social_summary.items():
            if stats['failed'] > 0:
                recommendations.append(f"• {platform.upper()}: {stats['failed']} failed posts - check authentication")

        if not recommendations:
            recommendations.append("• System performing optimally - no immediate actions required")

        for rec in recommendations:
            briefing += rec + "\n"

        briefing += "\n"

        # Footer
        briefing += "=" * 80 + "\n"
        briefing += "END OF REPORT\n"
        briefing += "=" * 80 + "\n"

        return briefing

    def save_briefing(self, briefing):
        """Save briefing to file"""
        timestamp = datetime.now(timezone.utc).strftime("%Y-%m-%d_%H%M%S")
        filename = f"CEO_Briefing_{timestamp}.txt"
        filepath = os.path.join(self.reports_dir, filename)

        with open(filepath, 'w', encoding='utf-8') as f:
            f.write(briefing)

        print(f"CEO Briefing saved to: {filepath}")
        return filepath

    def generate_and_save(self):
        """Generate and save CEO briefing"""
        briefing = self.generate_briefing()
        filepath = self.save_briefing(briefing)

        # Also print to console
        print("\n" + briefing)

        return filepath


def generate_weekly_briefing():
    """Convenience function to generate weekly briefing"""
    generator = CEOBriefingGenerator()
    return generator.generate_and_save()


if __name__ == '__main__':
    print("Generating CEO Weekly Briefing...")
    print()

    generator = CEOBriefingGenerator()
    filepath = generator.generate_and_save()

    print(f"\nBriefing saved to: {filepath}")
