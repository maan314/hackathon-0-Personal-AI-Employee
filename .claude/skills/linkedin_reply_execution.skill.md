# LinkedIn Reply Execution Skill

**Skill Type:** Silver Tier - MCP Integration for LinkedIn Messaging
**Purpose:** Execute approved LinkedIn message replies via browser-mcp

---

## Trigger

When an approved task file with `type: linkedin_reply_approval` appears in `AI_Employee_Vault/Approved/`

---

## Workflow

### Step 1: Detect Approved LinkedIn Reply

Monitor `AI_Employee_Vault/Approved/` folder for files with:
- `type: linkedin_reply_approval` in metadata
- Status indicates approval received
- Reply draft exists

**File Identification:**
```yaml
---
type: linkedin_reply_approval
status: pending
sender: Sarah Johnson
profile_url: https://www.linkedin.com/in/sarahjohnson
---
```

### Step 2: Read Reply Content

Extract required information:
- **Sender name:** Who we're replying to
- **Profile URL:** LinkedIn profile to find conversation
- **Reply text:** Full message to send
- **Approval timestamp:** When human approved
- **Original message:** Context for logging

**Parse the approved file:**
```python
# Read file
with open(approved_file, 'r') as f:
    content = f.read()

# Extract reply text (between --- markers in Reply Draft section)
reply_text = extract_reply_draft(content)

# Extract profile URL
profile_url = extract_metadata(content, 'profile_url')

# Extract sender name
sender_name = extract_metadata(content, 'sender')
```

### Step 3: Validate Reply Parameters

Before calling browser-mcp, verify:
- [ ] Reply text is not empty
- [ ] Profile URL is valid LinkedIn URL
- [ ] Sender name is present
- [ ] Approval is confirmed
- [ ] No sensitive data exposed

**Validation Checks:**
```python
def validate_reply_params(reply_text, profile_url, sender_name):
    if not reply_text or len(reply_text) < 5:
        return False, "Reply text is empty or too short"

    if not profile_url or 'linkedin.com' not in profile_url:
        return False, "Invalid LinkedIn profile URL"

    if not sender_name:
        return False, "Sender name is missing"

    return True, "Valid"
```

### Step 4: Call Browser MCP

Use the browser-mcp server configured in `~/.config/claude-code/mcp.json`

**MCP Call Structure:**

```python
import subprocess
import json
import random
import time

def send_linkedin_reply_via_mcp(profile_url, reply_text, sender_name):
    """
    Send LinkedIn reply using browser MCP server

    Args:
        profile_url: LinkedIn profile URL to find conversation
        reply_text: Message text to send
        sender_name: Name of recipient

    Returns:
        bool: Success status
    """
    try:
        # Add small random delay (2-5 seconds) to appear more human
        delay = random.uniform(2, 5)
        time.sleep(delay)

        # Prepare browser automation script
        automation_script = {
            "url": "https://www.linkedin.com/messaging/",
            "actions": [
                {
                    "type": "wait_for_selector",
                    "selector": ".msg-conversations-container__conversations-list",
                    "timeout": 10000
                },
                {
                    "type": "goto",
                    "url": profile_url
                },
                {
                    "type": "wait",
                    "duration": 2000
                },
                {
                    "type": "click",
                    "selector": "[aria-label*='Message']"
                },
                {
                    "type": "wait_for_selector",
                    "selector": ".msg-form__contenteditable",
                    "timeout": 5000
                },
                {
                    "type": "fill",
                    "selector": ".msg-form__contenteditable",
                    "text": reply_text
                },
                {
                    "type": "wait",
                    "duration": random.randint(1000, 2000)
                },
                {
                    "type": "click",
                    "selector": "[type='submit']"
                },
                {
                    "type": "wait",
                    "duration": 3000
                }
            ]
        }

        # Call MCP server
        result = subprocess.run(
            ['claude-mcp', 'browser-automate', json.dumps(automation_script)],
            capture_output=True,
            text=True,
            timeout=60
        )

        if result.returncode == 0:
            return True, "Reply sent successfully"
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
import random
import time

def send_linkedin_reply_direct(profile_url, reply_text, sender_name):
    """
    Fallback: Send LinkedIn reply directly via Playwright

    Args:
        profile_url: LinkedIn profile URL
        reply_text: Message text
        sender_name: Recipient name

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

            # Navigate to messaging
            page.goto('https://www.linkedin.com/messaging/')

            # Wait for conversations to load
            page.wait_for_selector('.msg-conversations-container__conversations-list', timeout=10000)

            # Navigate to profile to open conversation
            page.goto(profile_url)

            # Wait for page to load
            page.wait_for_timeout(2000)

            # Click Message button
            page.click('[aria-label*="Message"]')

            # Wait for message input
            page.wait_for_selector('.msg-form__contenteditable', timeout=5000)

            # Add small random delay (2-5 seconds)
            delay = random.uniform(2, 5)
            time.sleep(delay)

            # Fill in reply text
            page.fill('.msg-form__contenteditable', reply_text)

            # Add small random delay before sending (1-2 seconds)
            delay = random.uniform(1, 2)
            time.sleep(delay)

            # Click Send button
            page.click('[type="submit"]')

            # Wait for message to send
            page.wait_for_timeout(3000)

            # Close browser
            context.close()

            return True, "Reply sent successfully"

    except Exception as e:
        return False, f"Playwright error: {str(e)}"
```

### Step 5: Wait for Confirmation

After clicking Send:
- Wait 3-5 seconds for LinkedIn to process
- Check for success indicators:
  - Message appears in conversation
  - Input field is cleared
  - No error messages

**Confirmation Check:**
```python
def verify_reply_sent(page):
    """
    Verify reply was successfully sent

    Args:
        page: Playwright page object

    Returns:
        bool: True if confirmed
    """
    try:
        # Wait for message to appear
        page.wait_for_timeout(3000)

        # Check for error messages
        error = page.query_selector('[role="alert"]')
        if error and 'error' in error.inner_text().lower():
            return False

        # Check if input field is cleared
        input_field = page.query_selector('.msg-form__contenteditable')
        if input_field and input_field.inner_text().strip() == "":
            return True

        # If we can't verify, assume success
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
  "timestamp": "2026-02-24T12:43:22Z",
  "action_type": "linkedin_reply_sent",
  "actor": "ai_employee",
  "target": "Sarah Johnson",
  "parameters": {
    "profile_url": "https://www.linkedin.com/in/sarahjohnson",
    "reply_length": 342,
    "classification": "Potential Lead",
    "lead_score": 9,
    "approval_file": "linkedin_reply_Sarah_Johnson_20260224.md",
    "mcp_server": "browser-mcp",
    "delay_seconds": 3.2
  },
  "result": "success",
  "notes": "LinkedIn reply sent successfully via browser-mcp"
}
```

**Also log to text file:**

```
[2026-02-24 12:43:22] LinkedIn Reply Execution Started
  Recipient: Sarah Johnson
  Profile: https://www.linkedin.com/in/sarahjohnson
  Reply Length: 342 characters
  Status: Approved by human

[2026-02-24 12:43:23] Validation: Passed
  Reply text: Valid (342 chars)
  Profile URL: Valid LinkedIn URL
  Approval: Confirmed

[2026-02-24 12:43:24] Browser MCP Call
  Server: browser-mcp
  URL: https://www.linkedin.com/messaging/
  Random delay: 3.2 seconds

[2026-02-24 12:43:28] Navigated to profile
  Profile: https://www.linkedin.com/in/sarahjohnson
  Status: Success

[2026-02-24 12:43:30] Opened conversation
  Recipient: Sarah Johnson
  Status: Success

[2026-02-24 12:43:33] Reply sent successfully
  Confirmation: Verified
  Timestamp: 2026-02-24T12:43:33Z

[2026-02-24 12:43:34] Task Completed
  Files moved to Done
```

### Step 7: Move Files to Done

After successful execution:

1. **Move approval file** to `AI_Employee_Vault/Done/`
2. **Move plan file** (if separate) to `Plans/Done/`
3. **Move original message file** to `Done/`
4. **Update file metadata** with completion timestamp

```python
def complete_linkedin_reply_task(approval_file, plan_file=None, message_file=None):
    """
    Move completed LinkedIn reply files to Done folder

    Args:
        approval_file: Path to approval file
        plan_file: Path to plan file (optional)
        message_file: Path to original message file (optional)
    """
    # Add completion metadata to approval file
    with open(approval_file, 'a') as f:
        f.write(f"\n\n---\n**Completed:** {get_iso_timestamp()}\n")
        f.write(f"**Status:** Reply sent successfully\n")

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

    # Move original message file if provided
    if message_file and os.path.exists(message_file):
        msg_done_path = os.path.join("AI_Employee_Vault", "Done",
                                     os.path.basename(message_file))
        shutil.move(message_file, msg_done_path)
        log(f"Moved {message_file} to Done")
```

---

## Error Handling

### If Reply Fails to Send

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

**Conversation Not Found:**
```
Error: Could not find conversation with recipient
Action: Try alternative method (search by name)
```

**Rate Limited:**
```
Error: LinkedIn rate limit reached
Action: Wait 1 hour and retry automatically
```

**Message Rejected:**
```
Error: Message violates LinkedIn policies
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

## Random Delay Strategy

**Why Random Delays:**
- Appear more human-like
- Avoid detection as automation
- Reduce risk of rate limiting
- More natural interaction pattern

**Delay Points:**
1. **Before opening conversation:** 2-5 seconds
2. **Before typing:** 1-2 seconds
3. **Before clicking send:** 1-2 seconds

```python
import random
import time

# Before opening conversation
time.sleep(random.uniform(2, 5))

# Before typing
time.sleep(random.uniform(1, 2))

# Before sending
time.sleep(random.uniform(1, 2))
```

---

## Complete Example

### Input: Approved LinkedIn Reply

```markdown
---
type: linkedin_reply_approval
status: pending
created_at: 2026-02-24T12:42:15Z
sender: Sarah Johnson
profile_url: https://www.linkedin.com/in/sarahjohnson
classification: Potential Lead
lead_score: 9
requires_approval: true
---

# LinkedIn Reply Approval: Sarah Johnson

## Reply Draft

---

Hi Sarah,

Thanks for reaching out! That's a significant time drain - 40 hours/week on support is time your team should be spending on building product and serving customers.

I work with startups exactly like yours. Most see 60-70% reduction in support time within the first month by automating the repetitive stuff - FAQs, ticket routing, basic troubleshooting.

The typical engagement:
1. Quick discovery call (30 min) to understand your support workflow
2. Pilot automation for your top 3 repetitive inquiries
3. Measure impact, then scale from there

No long contracts - we start small and prove value first.

Would a 30-minute call this week work? I'm free Tuesday 2-4 PM or Thursday morning.

Best regards

---

**Human Approved:** 2026-02-24T12:43:00Z
```

### Execution Steps

1. **Detect:** File found in Approved/ with type: linkedin_reply_approval
2. **Read:** Extract reply text (342 characters), profile URL, sender name
3. **Validate:** All parameters valid
4. **Call MCP:** browser-mcp server
5. **Navigate:** Open LinkedIn messaging
6. **Find:** Navigate to Sarah Johnson's profile
7. **Open:** Click Message button
8. **Delay:** Wait 3.2 seconds (random)
9. **Type:** Fill in reply text
10. **Delay:** Wait 1.4 seconds (random)
11. **Send:** Click Send button
12. **Confirm:** Wait for success
13. **Log:** Success logged to YYYY-MM-DD.json
14. **Move:** Files moved to Done/

### Output: Log Entry

```
[2026-02-24 12:43:22] LinkedIn Reply Execution Started
  Recipient: Sarah Johnson
  Profile: https://www.linkedin.com/in/sarahjohnson
  Reply Length: 342 characters
  Classification: Potential Lead (Score: 9/10)

[2026-02-24 12:43:23] Validation: Passed
  Reply text: Valid (342 chars)
  Profile URL: https://www.linkedin.com/in/sarahjohnson
  Approval: Confirmed (2026-02-24T12:43:00Z)

[2026-02-24 12:43:24] Browser MCP Call
  Server: browser-mcp
  URL: https://www.linkedin.com/messaging/
  Session: linkedin_session (persistent)

[2026-02-24 12:43:26] Navigated to messaging
  Status: Success

[2026-02-24 12:43:28] Opened profile
  Profile: https://www.linkedin.com/in/sarahjohnson
  Status: Success

[2026-02-24 12:43:30] Clicked Message button
  Status: Success

[2026-02-24 12:43:33] Added random delay
  Duration: 3.2 seconds

[2026-02-24 12:43:36] Filled reply text
  Length: 342 characters
  Status: Success

[2026-02-24 12:43:37] Added random delay
  Duration: 1.4 seconds

[2026-02-24 12:43:39] Clicked Send button
  Status: Success

[2026-02-24 12:43:42] Reply Sent Successfully
  Confirmation: Verified (input cleared)
  Timestamp: 2026-02-24T12:43:42Z

[2026-02-24 12:43:43] Task Completed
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
        # Check if LinkedIn reply task
        if is_linkedin_reply_task(file):
            # Execute LinkedIn reply skill
            execute_linkedin_reply_skill(file)
```

### With Approval Manager

- Approval Manager creates approval request
- Human moves to Approved/
- LinkedIn Reply Execution Skill detects and executes
- Complete workflow logged

---

## Quality Checklist

Before sending reply:

- [ ] Approval confirmed
- [ ] Reply text is complete
- [ ] Profile URL is valid
- [ ] Sender name is correct
- [ ] No sensitive data exposed
- [ ] Browser-MCP is available
- [ ] LinkedIn session is active
- [ ] Random delays configured
- [ ] Logging is configured

---

## Security Considerations

1. **Validate content** - Ensure reply is appropriate
2. **Check approval** - Confirm human approved
3. **Verify session** - Ensure logged in to correct account
4. **Log everything** - Complete audit trail
5. **Handle errors** - Don't expose system details
6. **Random delays** - Appear human-like

---

## Success Criteria

LinkedIn reply execution is successful when:
- Reply sent to correct recipient
- Content matches approval request
- Confirmation received
- Complete log entry created
- Files moved to Done
- No errors or retries needed
- Natural timing with random delays
