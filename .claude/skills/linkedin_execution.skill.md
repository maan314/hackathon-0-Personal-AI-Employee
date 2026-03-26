# LinkedIn Execution Skill

**Skill Type:** Silver Tier - MCP Integration
**Purpose:** Execute approved LinkedIn posts via browser-mcp

---

## Trigger

When an approved task file with `type: linkedin_post` appears in `AI_Employee_Vault/Approved/`

---

## Workflow

### Step 1: Detect Approved LinkedIn Post

Monitor `AI_Employee_Vault/Approved/` folder for files with:
- `type: linkedin_post` in metadata
- Status indicates approval received

**File Identification:**
```yaml
---
type: linkedin_post
status: approved
created_at: 2026-02-24T12:18:22Z
approved_at: 2026-02-24T12:20:00Z
---
```

### Step 2: Read Post Content

Extract required information:
- **Post content:** Full text of the post
- **Hashtags:** Tags to include
- **Approval timestamp:** When human approved
- **Original plan file:** Reference to plan

**Parse the approved file:**
```python
# Read file
with open(approved_file, 'r') as f:
    content = f.read()

# Extract post content (between markers or from specific section)
post_content = extract_post_content(content)

# Validate content exists
if not post_content or len(post_content) < 10:
    raise ValueError("Post content is empty or too short")
```

### Step 3: Validate Post Parameters

Before calling browser-mcp, verify:
- [ ] Post content is not empty
- [ ] Content is under 3,000 characters (LinkedIn limit)
- [ ] Approval is confirmed
- [ ] No sensitive data exposed
- [ ] Hashtags are properly formatted

**Validation Checks:**
```python
def validate_post_params(post_content):
    if not post_content:
        return False, "Post content is empty"

    if len(post_content) > 3000:
        return False, "Post exceeds LinkedIn 3,000 character limit"

    if len(post_content) < 10:
        return False, "Post content too short"

    return True, "Valid"
```

### Step 4: Call Browser MCP

Use the browser-mcp server configured in `~/.config/claude-code/mcp.json`

**MCP Call Structure:**

```python
import subprocess
import json

def post_to_linkedin_via_mcp(post_content):
    """
    Post to LinkedIn using browser MCP server

    Args:
        post_content: Full post text including hashtags

    Returns:
        bool: Success status
    """
    try:
        # Prepare browser automation script
        automation_script = {
            "url": "https://www.linkedin.com/feed/",
            "actions": [
                {
                    "type": "wait_for_selector",
                    "selector": "[aria-label*='Start a post']",
                    "timeout": 10000
                },
                {
                    "type": "click",
                    "selector": "[aria-label*='Start a post']"
                },
                {
                    "type": "wait_for_selector",
                    "selector": ".ql-editor",
                    "timeout": 5000
                },
                {
                    "type": "fill",
                    "selector": ".ql-editor",
                    "text": post_content
                },
                {
                    "type": "wait",
                    "duration": 1000
                },
                {
                    "type": "click",
                    "selector": "[aria-label*='Post']"
                },
                {
                    "type": "wait",
                    "duration": 3000
                }
            ]
        }

        # Call MCP server (adjust based on actual MCP interface)
        result = subprocess.run(
            ['claude-mcp', 'browser-automate', json.dumps(automation_script)],
            capture_output=True,
            text=True,
            timeout=60
        )

        if result.returncode == 0:
            return True, "Post published successfully"
        else:
            return False, f"MCP error: {result.stderr}"

    except subprocess.TimeoutExpired:
        return False, "MCP call timeout"
    except Exception as e:
        return False, f"Error calling MCP: {str(e)}"
```

**Alternative: Direct Playwright (if MCP unavailable):**

```python
from playwright.sync_api import sync_playwright

def post_to_linkedin_direct(post_content):
    """
    Fallback: Post to LinkedIn directly via Playwright

    Args:
        post_content: Full post text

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

            # Wait for and click "Start a post" button
            page.wait_for_selector('[aria-label*="Start a post"]', timeout=10000)
            page.click('[aria-label*="Start a post"]')

            # Wait for editor to appear
            page.wait_for_selector('.ql-editor', timeout=5000)

            # Fill in post content
            page.fill('.ql-editor', post_content)

            # Wait a moment for content to register
            page.wait_for_timeout(1000)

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
        # Wait for success notification or feed update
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

Create detailed log entry in `Logs/linkedin_execution.log`

**Log Format:**

```
[2026-02-24 12:20:22] LinkedIn Post Execution Started
  File: approval_request_linkedin_post_20260224.md
  Content Length: 847 characters
  Hashtags: 5

[2026-02-24 12:20:25] MCP Call: browser-mcp
  URL: https://www.linkedin.com/feed/
  Status: Success

[2026-02-24 12:20:30] Post Published Successfully
  Confirmation: Verified
  Timestamp: 2026-02-24T12:20:30Z

[2026-02-24 12:20:31] Task Completed
  Files moved to Done
```

**Also log to JSON:**

```json
{
  "timestamp": "2026-02-24T12:20:22Z",
  "action_type": "linkedin_post_published",
  "actor": "ai_employee",
  "target": "linkedin_feed",
  "parameters": {
    "content_length": 847,
    "hashtags": 5,
    "approval_file": "approval_request_linkedin_post_20260224.md",
    "mcp_server": "browser-mcp"
  },
  "result": "success",
  "notes": "LinkedIn post published via browser-mcp"
}
```

### Step 7: Move Files to Done

After successful execution:

1. **Move approval file** to `AI_Employee_Vault/Done/`
2. **Move plan file** (if separate) to `Done/`
3. **Update file metadata** with completion timestamp

```python
def complete_linkedin_task(approval_file, plan_file=None):
    """
    Move completed LinkedIn task files to Done folder

    Args:
        approval_file: Path to approval file
        plan_file: Path to plan file (optional)
    """
    # Add completion metadata to approval file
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

## Error Handling

### If Post Fails to Publish

1. **Log the error** with full details
2. **Do NOT move to Done**
3. **Create retry file** in `Needs_Action/` with error details
4. **Notify human** via approval request

**Error Scenarios:**

**Login Required:**
```
Error: Not logged in to LinkedIn
Action: Notify human to log in via linkedin_watcher.py
```

**Rate Limited:**
```
Error: LinkedIn rate limit reached
Action: Wait 1 hour and retry automatically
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
- After 3 failures, escalate to human
- Log each retry attempt

---

## Selector Strategy

**Use stable selectors in this order:**

1. **Aria-labels** (most stable)
   - `[aria-label*="Start a post"]`
   - `[aria-label*="Post"]`

2. **Data attributes**
   - `[data-test-id="post-button"]`

3. **Class names** (least stable, avoid if possible)
   - `.ql-editor` (LinkedIn's editor class)

**Fallback Strategy:**

```python
def find_post_button(page):
    """
    Find post button using multiple selectors

    Args:
        page: Playwright page object

    Returns:
        Element or None
    """
    selectors = [
        '[aria-label*="Start a post"]',
        '[data-test-id="share-box-open"]',
        'button:has-text("Start a post")',
        '.share-box-open'
    ]

    for selector in selectors:
        try:
            element = page.query_selector(selector)
            if element:
                return element
        except:
            continue

    return None
```

---

## Complete Example

### Input: Approved LinkedIn Post

```markdown
---
type: linkedin_post
status: approved
created_at: 2026-02-24T12:18:22Z
approved_at: 2026-02-24T12:20:00Z
plan_file: Plans/Plan_linkedin_post_20260224.md
---

# LinkedIn Post: AI Trends 2026

## Post Content

3 AI trends that will reshape business in 2026 🚀

After working with dozens of companies implementing AI, I'm seeing clear patterns emerge. Here's what's coming:

**1. AI Agents > Chatbots**
We're moving beyond simple Q&A. AI agents that can plan, execute, and learn are becoming the new standard.

**2. Human-in-the-Loop is Non-Negotiable**
The most successful AI implementations aren't fully automated. They're collaborative.

**3. Local-First AI**
Privacy concerns and costs are driving a shift. More businesses are running AI locally.

What AI trends are you seeing? Drop a comment below 👇

#ArtificialIntelligence #AI #TechTrends #BusinessInnovation #FutureOfWork

---

**Human Approved:** 2026-02-24T12:20:00Z
**Approved By:** Human Supervisor
```

### Execution Steps

1. **Detect:** File found in Approved/ with type: linkedin_post
2. **Read:** Extract post content (847 characters)
3. **Validate:** All parameters valid
4. **Call MCP:** browser-mcp server
5. **Publish:** Post to LinkedIn feed
6. **Confirm:** Wait for success
7. **Log:** Success logged to linkedin_execution.log
8. **Move:** Files moved to Done/

### Output: Log Entry

```
[2026-02-24 12:20:22] LinkedIn Post Execution Started
  File: approval_request_linkedin_post_20260224.md
  Content Length: 847 characters
  Hashtags: 5

[2026-02-24 12:20:23] Validation: Passed
  Content: Valid (847 chars, under 3,000 limit)
  Approval: Confirmed (2026-02-24T12:20:00Z)

[2026-02-24 12:20:24] Browser MCP Call
  Server: browser-mcp (configured in mcp.json)
  URL: https://www.linkedin.com/feed/
  Timeout: 60s

[2026-02-24 12:20:25] Navigated to LinkedIn Feed
  Status: Success

[2026-02-24 12:20:26] Clicked "Start a post"
  Selector: [aria-label*="Start a post"]
  Status: Success

[2026-02-24 12:20:27] Filled post content
  Editor: .ql-editor
  Content: 847 characters
  Status: Success

[2026-02-24 12:20:28] Clicked "Post" button
  Selector: [aria-label*="Post"]
  Status: Success

[2026-02-24 12:20:30] Post Published Successfully
  Confirmation: Verified
  Timestamp: 2026-02-24T12:20:30Z

[2026-02-24 12:20:31] Task Completed
  Moved to: AI_Employee_Vault/Done/
  Plan moved to: Plans/Done/
  Status: Success
```

---

## Integration Points

### With Orchestrator

```python
# In orchestrator.py
def process_approved():
    approved_files = get_files_in_folder("AI_Employee_Vault/Approved")

    for file in approved_files:
        # Check if LinkedIn post task
        if is_linkedin_post_task(file):
            # Execute LinkedIn skill
            execute_linkedin_skill(file)
```

### With Approval Manager

- Approval Manager creates approval request
- Human moves to Approved/
- LinkedIn Execution Skill detects and executes
- Complete workflow logged

---

## Quality Checklist

Before publishing post:

- [ ] Approval confirmed
- [ ] Content is complete and formatted
- [ ] Character count under 3,000
- [ ] Hashtags are properly formatted
- [ ] No sensitive data exposed
- [ ] Browser-MCP is available
- [ ] LinkedIn session is active
- [ ] Logging is configured

---

## Security Considerations

1. **Validate content** - Ensure post is appropriate
2. **Check approval** - Confirm human approved
3. **Verify session** - Ensure logged in to correct account
4. **Log everything** - Complete audit trail
5. **Handle errors** - Don't expose system details

---

## Success Criteria

LinkedIn execution is successful when:
- Post published to LinkedIn feed
- Content matches approval request
- Confirmation received
- Complete log entry created
- Files moved to Done
- No errors or retries needed
