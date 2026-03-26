#!/usr/bin/env python3
"""
Gmail Send Script - Production Ready
Sends real emails using Gmail SMTP
"""

import os
import sys
import smtplib
import argparse
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart


def send_email(to_address, subject, body):
    """
    Send email via Gmail SMTP

    Args:
        to_address: Recipient email
        subject: Email subject
        body: Email body text

    Returns:
        bool: True if successful, False otherwise
    """
    # Get credentials from environment
    email_address = os.getenv('EMAIL_ADDRESS')
    email_password = os.getenv('EMAIL_PASSWORD')

    if not email_address or not email_password:
        print("Error: EMAIL_ADDRESS and EMAIL_PASSWORD environment variables must be set")
        return False

    try:
        # Create message
        msg = MIMEMultipart()
        msg['From'] = email_address
        msg['To'] = to_address
        msg['Subject'] = subject

        # Attach body
        msg.attach(MIMEText(body, 'plain'))

        # Connect to Gmail SMTP
        server = smtplib.SMTP('smtp.gmail.com', 587)
        server.starttls()

        # Login
        server.login(email_address, email_password)

        # Send email
        text = msg.as_string()
        server.sendmail(email_address, to_address, text)

        # Close connection
        server.quit()

        print(f"Email sent successfully to {to_address}")
        return True

    except Exception as e:
        print(f"Failed to send email: {str(e)}")
        return False


def main():
    parser = argparse.ArgumentParser(description='Send email via Gmail SMTP')
    parser.add_argument('--to', required=True, help='Recipient email address')
    parser.add_argument('--subject', required=True, help='Email subject')
    parser.add_argument('--body', required=True, help='Email body text')

    args = parser.parse_args()

    success = send_email(args.to, args.subject, args.body)
    sys.exit(0 if success else 1)


if __name__ == '__main__':
    main()
