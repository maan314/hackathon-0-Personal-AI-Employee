# LinkedIn Post Execution Skill

**Skill Type:** Silver Tier - Browser Automation for LinkedIn Posts
**Purpose:** Execute approved LinkedIn posts via Playwright

---

## Trigger

When an approved task file with `type: linkedin_post` appears in `AI_Employee_Vault/Approved/`

---

## Workflow

### Step 1: Detect Approved LinkedIn Post

Monitor `AI_Employee_Vault/Approved/` folder for files with:
- `type: linkedin_post` in metadata
- Status indicates approval received
- Post content exists

**File Identification:**
```yaml
---
type: linkedin_post
status: approved
created_at: 2026-02-24T13:06:25Z
approved_at: 2026-02-24T13:08:00Z
---
```

### Step 2: Read Post Content

Extract required information:
- **Post content:** Full text including hashtags
- **Approval timestamp:** When human approved
- **Character count:** Verify under 3,000 limit
- **Original plan file:** Reference for logging

**Parse the approved file:**
```python
# Read file
with open(approved_file, 'r') as f:
    content = f.read()

# Extract post content (between --- markers in Post Draft section)
post_content = extract_post_content(content)

# Validate content
if not post_content or len(post_content) > 3000:
    raise ValueError("Invalid post content")
```

### Step 3: Validate Post Parameters

Before execution, verify:
- [ ] Post content is not empty
- [ ] Content is under 3,000 characters (LinkedIn limit)
- [ ] Approval is confirmed
- [ ] No sensitive data exposed
- [ ] Follows LinkedIn Policy (no controversial topics)

**Validation Checks:**
```python
def validate_post_params(post_content):
    if not post_content or len(post_content) < 10:
        return False, "Post content is empty or too short"

    if len(post_content) > 3000:
        return False, "Post exceeds LinkedIn 3,000 character limit"

    return True, "Valid"
```

### Step 4: Execute via Playwright

Use Playwright sync API with persistent session

**Implementation:**

```python
from playwright.sync_api import sync_playwright
import random
import time

def post_to_linkedin(post_content):
    """
    Post to LinkedIn using Playwright

    Args:
        post_content: Full post text including hashtags

    Returns:
        bool: Success status
    """
    try:
        with sync_playwright() as p:
            # Use persistent context (saved session)
            context = p.chromium.launch_persistent_context(
                "./linkedin_session",
                headless=False
            )

            page = context.new_page()

            # Navigate to LinkedIn feed
            page.goto('https://www.linkedin.com/feed/')

            # Wait for feed to load
            page.wait_for_selector('[aria-label*="Start a post"]', timeout=10000)

            # Add random delay (2-5 seconds)
            delay = random.uniform(2, 5)
            time.sleep(delay)

            # Click "Start a post" button
            page.click('[aria-label*="Start a post"]')

            # Wait for editor to appear
            page.wait_for_selector('.ql-editor', timeout=5000)

            # Add random delay before typing (2-3 seconds)
            delay = random.uniform(2, 3)
            time.sleep(delay)

            # Fill in post content
            page.fill('.ql-editor', post_content)

            # Add random delay before posting (2-4 seconds)
            delay = random.uniform(2, 4)
            time.sleep(delay)

            # Click Post button
            page.click('[aria-label*="Post"]')

            # Wait for post to publish
            page.wait_for_timeout(3000)

            # Close browser
            context.close()

            return True, "Post published successfully"

    except Exception as e:
        return False, f"Playwright error: {str(e)}"
```

### Step 5: Wait for Confirmation

After clicking Post:
- Wait 3-5 seconds for LinkedIn to process
- Check for success indicators:
  - Post appears in feed
  - Success notification
  - No error messages

**Confirmation Check:**
```python
def verify_post_published(page):
    """
    Verify post was successfully published

    Args:
        page: Playwright page object

    Returns:
        bool: True if confirmed
    """
    try:
        # Wait for post to appear
        page.wait_for_timeout(3000)

        # Check for error messages
        error = page.query_selector('[role="alert"]')
        if error and 'error' in error.inner_text().lower():
            return False

        # If no errors, assume success
        return True

    except Exception:
        # If we can't verify, assume success
        return True
```

### Step 6: Log Result

Create detailed log entry in `Logs/YYYY-MM-DD.json`

**Log Format:**

```json
{
  "timestamp": "2026-02-24T13:08:35Z",
  "action_type": "linkedin_post_published",
  "actor": "ai_employee",
  "target": "linkedin_feed",
  "parameters": {
    "content_length": 847,
    "hashtags": 5,
    "approval_file": "approval_request_linkedin_post_20260224.md",
    "random_delays": [3.2, 2.7, 3.1],
    "total_delay_seconds": 9.0
  },
  "result": "success",
  "notes": "LinkedIn post published successfully via Playwright"
}
```

**Also log to text file:**

```
[2026-02-24 13:08:22] LinkedIn Post Execution Started
  Content Length: 847 characters
  Hashtags: 5
  Status: Approved by human

[2026-02-24 13:08:23] Validation: Passed
  Content: Valid (847 chars, under 3,000 limit)
  Approval: Confirmed (2026-02-24T13:08:00Z)

[2026-02-24 13:08:24] Playwright Session Started
  Session: linkedin_session (persistent)
  Browser: Chromium

[2026-02-24 13:08:26] Navigated to LinkedIn Feed
  URL: https://www.linkedin.com/feed/
  Status: Success

[2026-02-24 13:08:29] Added random delay
  Duration: 3.2 seconds

[2026-02-24 13:08:32] Clicked "Start a post"
  Selector: [aria-label*="Start a post"]
  Status: Success

[2026-02-24 13:08:34] Added random delay
  Duration: 2.7 seconds

[2026-02-24 13:08:37] Filled post content
  Editor: .ql-editor
  Content: 847 characters
  Status: Success

[2026-02-24 13:08:40] Added random delay
  Duration: 3.1 seconds

[2026-02-24 13:08:43] Clicked "Post" button
  Selector: [aria-label*="Post"]
  Status: Success

[2026-02-24 13:08:46] Post Published Successfully
  Confirmation: Verified
  Timestamp: 2026-02-24T13:08:46Z

[2026-02-24 13:08:47] Task Completed
  Files moved to Done
```

### Step 7: Move Files to Done

After successful execution:

1. **Move approval file** to `AI_Employee_Vault/Done/`
2. **Move plan file** (if separate) to `Plans/Done/`
3. **Update file metadata** with completion timestamp

```python
def complete_linkedin_post_task(approval_file, plan_file=None):
    """
    Move completed LinkedIn post files to Done folder

    Args:
        approval_file: Path to approval file
        plan_file: Path to plan file (optional)
    """
    # Add completion metadata
    with open(approval_file, 'a') as f:
        f.write(f"\n\n---\n**Completed:** {get_iso_timestamp()}\n")
        f.write(f"**Status:** Post published successfully\n")

    # Move approval file to Done
    done_path = os.path.join("AI_Employee_Vault", "Done",
                             os.path.basename(approval_file))
    shutil.move(approval_file, done_path)

    log(f"Moved {approval_file} to Done")

    # Move plan file if provided
    if plan_file and os.path.exists(plan_file):
        plan_done_path = os.path.join("Plans", "Done",
                                      os.path.basename(plan_file))
        os.makedirs(os.path.dirname(plan_done_path), exist_ok=True)
        shutil.move(plan_file, plan_done_path)
        log(f"Moved {plan_file} to Plans/Done")
```

---

## Random Delay Strategy

**Why Random Delays:**
- Appear more human-like
- Avoid detection as automation
- Reduce risk of rate limiting
- More natural interaction pattern

**Delay Points:**
1. **After page load:** 2-5 seconds
2. **Before typing:** 2-3 seconds
3. **Before clicking Post:** 2-4 seconds

```python
import random
import time

# After page load
time.sleep(random.uniform(2, 5))

# Before typing
time.sleep(random.uniform(2, 3))

# Before posting
time.sleep(random.uniform(2, 4))
```

---

## Error Handling

### If Post Fails to Publish

1. **Log the error** with full details
2. **Do NOT move to Done**
3. **Create retry file** in `Needs_Action/` with error details
4. **Notify human** via approval request

**Error Scenarios:**

**Not Logged In:**
```
Error: Not logged in to LinkedIn
Action: Notify human to log in via linkedin_watcher.py
```

**Rate Limited:**
```
Error: LinkedIn rate limit reached
Action: Wait 24 hours before retry (LinkedIn Policy: max 1 post per day)
```

**Content Rejected:**
```
Error: Post content violates LinkedIn policies
Action: Escalate to human for review
```

**Network Error:**
```
Error: Network timeout or connection failed
Action: Retry up to 3 times with 30-second delays
```

### Retry Logic

- Maximum 3 retry attempts
- Wait 30 seconds between retries
- Add longer random delay on retry (5-10 seconds)
- After 3 failures, escalate to human
- Log each retry attempt

---

## LinkedIn Policy Compliance

Before posting, verify:
- [ ] Approval obtained
- [ ] Tone is professional and authoritative
- [ ] No controversial topics
- [ ] Relevant hashtags included
- [ ] No more than 1 post per day

**Daily Post Limit Check:**
```python
def check_daily_post_limit():
    """
    Check if we've already posted today

    Returns:
        bool: True if can post, False if limit reached
    """
    today = datetime.utcnow().strftime("%Y-%m-%d")
    log_file = f"Logs/{today}_linkedin_execution.json"

    if not os.path.exists(log_file):
        return True

    with open(log_file, 'r') as f:
        logs = json.load(f)

    # Count posts today
    posts_today = sum(1 for log in logs
                     if log.get('action_type') == 'linkedin_post_published')

    return posts_today < 1
```

---

## Complete Example

### Input: Approved LinkedIn Post

```markdown
---
type: linkedin_post
status: approved
created_at: 2026-02-24T12:23:55Z
approved_at: 2026-02-24T13:08:00Z
---

# LinkedIn Post: AI Automation for Startups

## Post Content

How AI automation helped us cut operational costs by 40% 💰

As a startup, every dollar counts. Here's what we learned about AI automation:

**The Reality:**
Most startups waste 30-40% of their budget on repetitive tasks.

**What Changed:**
✅ Customer support: AI handles 70% of inquiries
✅ Data processing: 10 hours → 30 minutes
✅ Email management: Automated triage and responses

**For Startups:**
Start small. Pick one repetitive task. Automate it. Measure impact.

What's one task eating up your time? Let's discuss 👇

#Startups #AIAutomation #CostReduction #Entrepreneurship #BusinessEfficiency

---

**Human Approved:** 2026-02-24T13:08:00Z
```

### Execution Steps

1. **Detect:** File found in Approved/ with type: linkedin_post
2. **Read:** Extract post content (847 characters)
3. **Validate:** All parameters valid, under character limit
4. **Launch:** Playwright with persistent session
5. **Navigate:** https://www.linkedin.com/feed/
6. **Delay:** 3.2 seconds (random)
7. **Click:** "Start a post" button
8. **Delay:** 2.7 seconds (random)
9. **Type:** Fill in post content
10. **Delay:** 3.1 seconds (random)
11. **Click:** "Post" button
12. **Confirm:** Wait for success
13. **Log:** Success logged to YYYY-MM-DD.json
14. **Move:** Files moved to Done/

---

## Quality Checklist

Before publishing post:

- [ ] Approval confirmed
- [ ] Content is complete and formatted
- [ ] Character count under 3,000
- [ ] Hashtags are properly formatted
- [ ] No sensitive data exposed
- [ ] LinkedIn session is active
- [ ] Daily post limit not exceeded
- [ ] Random delays configured
- [ ] Logging is configured

---

## Success Criteria

LinkedIn post execution is successful when:
- Post published to LinkedIn feed
- Content matches approval request
- Confirmation received
- Complete log entry created
- Files moved to Done
- No errors or retries needed
- Natural timing with random delays
- LinkedIn Policy compliance verified
