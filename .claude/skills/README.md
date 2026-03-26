# Production Agent Skills - Requirements

## Python Dependencies

Install required packages:

```bash
pip install playwright
playwright install chromium
```

## Environment Variables

Set these in your environment or `.env` file:

```bash
# Gmail Skill
export EMAIL_ADDRESS="your-email@gmail.com"
export EMAIL_PASSWORD="your-app-password"

# LinkedIn Skill
export LINKEDIN_EMAIL="your-linkedin@email.com"
export LINKEDIN_PASSWORD="your-linkedin-password"
```

## Gmail Setup

1. Enable 2-Factor Authentication in Google Account
2. Generate App Password: Google Account → Security → 2-Step Verification → App passwords
3. Use the 16-character app password (not your regular password)

## Skills Overview

### 1. gmail-send
- Sends real emails via Gmail SMTP
- Production-ready with error handling
- No simulation

### 2. linkedin-post
- Creates real LinkedIn posts
- Uses Playwright browser automation
- Headless mode by default

### 3. vault-file-manager
- Moves files between workflow folders
- Validates paths and prevents overwrites
- Clean error messages

### 4. human-approval
- Creates approval requests
- Polls for human decision
- Configurable timeout

## Testing

Test each skill individually:

```bash
# Test vault file manager
cd /mnt/d/Quarter-4/hackathon-0
python .claude/skills/vault-file-manager/scripts/move_task.py --file test.md --from inbox --to needs_action

# Test human approval
python .claude/skills/human-approval/scripts/request_approval.py --action "Test action" --details "Test details" --timeout 60

# Test gmail (requires env vars)
python .claude/skills/gmail-send/scripts/send_email.py --to "test@example.com" --subject "Test" --body "Test message"

# Test linkedin (requires env vars and playwright)
python .claude/skills/linkedin-post/scripts/post_linkedin.py --text "Test post" --headless False
```
