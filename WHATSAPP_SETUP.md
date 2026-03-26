# WhatsApp Watcher Setup

## Requirements

Install Playwright for Python:

```bash
pip install playwright
playwright install chromium
```

## How It Works

The script uses Playwright to automate WhatsApp Web and monitor for urgent messages.

## First Run

On first run:
1. Browser window will open automatically
2. Navigate to WhatsApp Web
3. **Scan QR code with your phone** to log in
4. Session is saved in `./whatsapp_session/` folder
5. Subsequent runs will use saved session (no QR code needed)

## Usage

```bash
cd /mnt/d/Quarter-4/hackathon-0
python whatsapp_watcher.py
```

## What It Does

- Opens WhatsApp Web in browser
- Checks for unread messages every 30 seconds
- Filters messages containing keywords: **urgent**, **invoice**, **payment**
- Creates task files in AI_Employee_Vault/Needs_Action/
- Tracks processed messages to avoid duplicates
- Runs continuously until stopped with Ctrl+C

## Keywords Monitored

- `urgent` - Urgent requests or issues
- `invoice` - Invoice-related messages
- `payment` - Payment-related messages

## Task File Format

Each WhatsApp message creates a markdown file with:
- Sender name
- Detected keyword
- Message preview
- Status: pending
- Action checklist

## Files/Folders Created

- `whatsapp_session/` - Saved browser session (keeps you logged in)
- `AI_Employee_Vault/Needs_Action/whatsapp_SENDER_YYYYMMDD_HHMMSS.md` - Task files

## Browser Behavior

- Browser runs in **non-headless mode** (visible window)
- This is required for QR code scanning on first run
- Window stays open while monitoring
- Browser closes cleanly when you press Ctrl+C

## Customization

Edit the script to change:
- `CHECK_INTERVAL = 30` - How often to check (seconds)
- `KEYWORDS = ['urgent', 'invoice', 'payment']` - Keywords to monitor

## Notes

- Keep browser window open while running
- Don't close WhatsApp Web manually
- Session persists between runs
- If logged out, delete `whatsapp_session/` folder and restart

## Security

- Session data is stored locally in `whatsapp_session/`
- Add to `.gitignore` to keep private
- Never commit session data to version control
