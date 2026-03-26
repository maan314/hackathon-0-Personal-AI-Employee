# Gmail Send Skill

**Purpose:** Send real emails via Gmail SMTP

## Usage

Call this skill when you need to send an email. Provide recipient, subject, and body.

## Requirements

Environment variables:
- `EMAIL_ADDRESS` - Gmail address
- `EMAIL_PASSWORD` - Gmail app password (not regular password)

## How to Use

```bash
python scripts/send_email.py --to "recipient@example.com" --subject "Subject" --body "Message body"
```

## Parameters

- `--to` - Recipient email address (required)
- `--subject` - Email subject line (required)
- `--body` - Email body text (required)

## Output

Success: "Email sent successfully to recipient@example.com"
Error: "Failed to send email: [error message]"

## Notes

- Uses Gmail SMTP (smtp.gmail.com:587)
- Requires Gmail app password, not regular password
- Enable 2FA and generate app password in Google Account settings
