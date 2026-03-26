# LinkedIn Post Skill

**Purpose:** Create real LinkedIn posts using browser automation

## Usage

Call this skill to post content to LinkedIn. Provide the post text.

## Requirements

Environment variables:
- `LINKEDIN_EMAIL` - LinkedIn account email
- `LINKEDIN_PASSWORD` - LinkedIn account password

Python packages:
- `playwright` (install: `pip install playwright && playwright install chromium`)

## How to Use

```bash
python scripts/post_linkedin.py --text "Your post content here"
```

## Parameters

- `--text` - Post content (required)
- `--headless` - Run browser in headless mode (optional, default: True)

## Output

Success: "LinkedIn post created successfully"
Error: "Failed to create post: [error message]"

## Notes

- Uses Playwright for browser automation
- Logs into LinkedIn and creates a text post
- Headless mode by default (use --headless=False to see browser)
- Takes 10-15 seconds to complete
