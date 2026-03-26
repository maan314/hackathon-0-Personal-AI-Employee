# LinkedIn Watcher Setup

## Requirements

Install Playwright for Python:

```bash
pip install playwright
playwright install chromium
```

## How It Works

The script uses Playwright to automate LinkedIn and monitor for unread messages.

## First Run

On first run:
1. Browser window will open automatically
2. Navigate to LinkedIn Messaging
3. **Log in with your LinkedIn credentials**
4. Session is saved in `./linkedin_session/` folder
5. Subsequent runs will use saved session (no login needed)

## Usage

```bash
cd /mnt/d/Quarter-4/hackathon-0
python linkedin_watcher.py
```

## What It Does

- Opens LinkedIn Messaging in browser
- Checks for unread conversations every 60 seconds
- Extracts sender name and message preview
- Creates task files in AI_Employee_Vault/Needs_Action/
- Tracks processed messages to avoid duplicates
- Runs continuously until stopped with Ctrl+C

## Task File Format

Each LinkedIn message creates a markdown file with:
- Sender name
- Message preview
- Detected timestamp
- Status: pending
- Priority: normal
- Action checklist

## Files/Folders Created

- `linkedin_session/` - Saved browser session (keeps you logged in)
- `AI_Employee_Vault/Needs_Action/linkedin_SENDER_YYYYMMDD_HHMMSS.md` - Task files

## Browser Behavior

- Browser runs in **non-headless mode** (visible window)
- This is required for login on first run
- Window stays open while monitoring
- Browser closes cleanly when you press Ctrl+C

## Customization

Edit the script to change:
- `CHECK_INTERVAL = 60` - How often to check (seconds)
- Conversation limit (currently first 10)

## Notes

- Keep browser window open while running
- Don't close LinkedIn manually
- Session persists between runs
- If logged out, delete `linkedin_session/` folder and restart

## Security

- Session data is stored locally in `linkedin_session/`
- Add to `.gitignore` to keep private
- Never commit session data to version control

## Troubleshooting

**If messages not detected:**
- Check if you're logged in
- Verify unread messages exist
- Check browser console for errors

**If login fails:**
- Delete `linkedin_session/` folder
- Restart script and log in again
- Check LinkedIn credentials

**If script crashes:**
- Check Playwright is installed
- Verify Chromium browser is installed
- Check internet connection
