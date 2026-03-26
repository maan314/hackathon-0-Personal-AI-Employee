# Email Execution Skill

**Skill Type:** Silver Tier - MCP Integration
**Purpose:** Execute approved email actions via email MCP server

---

## Trigger

When an approved email task file appears in `AI_Employee_Vault/Approved/`

---

## Workflow

### Step 1: Detect Approved Email Task

Monitor `AI_Employee_Vault/Approved/` folder for files with:
- `type: email` in metadata
- Status indicates approval received

**File Identification:**
```yaml
---
type: email
from: sender@example.com
subject: Email subject
status: approved
---
```

### Step 2: Read Metadata and Content

Extract required information:
- **To:** Recipient email address
- **Subject:** Email subject line
- **Body:** Email content/message
- **From:** Original sender (for context)
- **Priority:** Urgency level
- **Attachments:** Any files to attach (if applicable)

**Parse the approved file:**
```python
# Read file
with open(approved_file, 'r') as f:
    content = f.read()

# Extract metadata
to_address = extract_metadata(content, 'to')
subject = extract_metadata(content, 'subject')
body = extract_body(content)
```

### Step 3: Validate Email Parameters

Before calling MCP, verify:
- [ ] Recipient email is valid format
- [ ] Subject is not empty
- [ ] Body content exists
- [ ] No sensitive data exposed
- [ ] Approval is confirmed

**Validation Checks:**
```python
def validate_email_params(to, subject, body):
    if not to or '@' not in to:
        return False, "Invalid recipient email"

    if not subject or len(subject) < 3:
        return False, "Subject too short or empty"

    if not body or len(body) < 10:
        return False, "Body too short or empty"

    return True, "Valid"
```

### Step 4: Call Email MCP Server

Use the email-mcp server configured in `~/.config/claude-code/mcp.json`

**MCP Call Structure:**

```python
import subprocess
import json

def send_email_via_mcp(to, subject, body):
    """
    Send email using email MCP server

    Args:
        to: Recipient email
        subject: Email subject
        body: Email body

    Returns:
        bool: Success status
    """
    try:
        # Prepare email data
        email_data = {
            "to": to,
            "subject": subject,
            "body": body
        }

        # Call MCP server (adjust based on actual MCP interface)
        # This is a placeholder - actual implementation depends on MCP server API
        result = subprocess.run(
            ['claude-mcp', 'email-send', json.dumps(email_data)],
            capture_output=True,
            text=True,
            timeout=30
        )

        if result.returncode == 0:
            return True, "Email sent successfully"
        else:
            return False, f"MCP error: {result.stderr}"

    except subprocess.TimeoutExpired:
        return False, "MCP call timeout"
    except Exception as e:
        return False, f"Error calling MCP: {str(e)}"
```

**Alternative: Direct SMTP (if MCP unavailable):**

```python
import smtplib
from email.mime.text import MIMEText

def send_email_direct(to, subject, body):
    """
    Fallback: Send email directly via SMTP

    Args:
        to: Recipient email
        subject: Email subject
        body: Email body

    Returns:
        bool: Success status
    """
    try:
        # Get credentials from environment
        email_address = os.getenv('EMAIL_ADDRESS')
        email_password = os.getenv('EMAIL_PASSWORD')

        # Create message
        msg = MIMEText(body)
        msg['Subject'] = subject
        msg['From'] = email_address
        msg['To'] = to

        # Send via SMTP
        with smtplib.SMTP('smtp.gmail.com', 587) as server:
            server.starttls()
            server.login(email_address, email_password)
            server.send_message(msg)

        return True, "Email sent successfully"

    except Exception as e:
        return False, f"SMTP error: {str(e)}"
```

### Step 5: Log Result

Create detailed log entry in `Logs/email_execution.log`

**Log Format:**

```
[2026-02-24 11:50:22] Email Execution Started
  File: approval_request_20260224_115022.md
  To: client@example.com
  Subject: Project Proposal Update

[2026-02-24 11:50:25] MCP Call: email-mcp
  Status: Success
  Message ID: <msg-12345@gmail.com>

[2026-02-24 11:50:26] Email Sent Successfully
  Recipient: client@example.com
  Delivery: Confirmed
```

**Also log to JSON:**

```json
{
  "timestamp": "2026-02-24T11:50:22Z",
  "action_type": "email_sent",
  "actor": "ai_employee",
  "target": "client@example.com",
  "parameters": {
    "subject": "Project Proposal Update",
    "approval_file": "approval_request_20260224_115022.md",
    "mcp_server": "email-mcp"
  },
  "result": "success",
  "notes": "Email sent via MCP server"
}
```

### Step 6: Move Files to Done

After successful execution:

1. **Move approval file** to `AI_Employee_Vault/Done/`
2. **Move original task file** (if separate) to `Done/`
3. **Update file metadata** with completion timestamp

```python
def complete_email_task(approval_file):
    """
    Move completed email task to Done folder

    Args:
        approval_file: Path to approval file
    """
    # Add completion metadata
    with open(approval_file, 'a') as f:
        f.write(f"\n\n---\n**Completed:** {get_iso_timestamp()}\n")
        f.write(f"**Status:** Email sent successfully\n")

    # Move to Done
    done_path = os.path.join("AI_Employee_Vault", "Done",
                             os.path.basename(approval_file))
    shutil.move(approval_file, done_path)

    log(f"Moved {approval_file} to Done")
```

---

## Error Handling

### If Email Fails to Send

1. **Log the error** with full details
2. **Do NOT move to Done**
3. **Create retry file** in `Needs_Action/` with error details
4. **Notify human** via approval request

**Error Log Entry:**

```
[2026-02-24 11:50:22] Email Execution Failed
  File: approval_request_20260224_115022.md
  To: client@example.com
  Error: SMTP authentication failed
  Action: Created retry task in Needs_Action
```

### Retry Logic

- Maximum 3 retry attempts
- Wait 5 minutes between retries
- After 3 failures, escalate to human

---

## Complete Example

### Input: Approved Email Task

```markdown
---
type: email
to: client@example.com
subject: Project Proposal Update
from: urgent_message@whatsapp
status: approved
created_at: 2026-02-24T11:45:00Z
approved_at: 2026-02-24T11:48:00Z
---

# Email Task: Project Proposal Update

## To
client@example.com

## Subject
Project Proposal Update

## Body

Dear Client,

Thank you for your inquiry about the project proposal.

I'm pleased to share the updated proposal with the latest information
you requested. The key changes include:

- Updated timeline for Q2 2026
- Revised budget estimates
- Additional feature specifications

Please review and let me know if you have any questions.

Best regards,
AI Employee

---

**Human Approved:** 2026-02-24T11:48:00Z
**Approved By:** Human Supervisor
```

### Execution Steps

1. **Detect:** File found in Approved/ with type: email
2. **Read:** Extract to, subject, body
3. **Validate:** All parameters valid
4. **Call MCP:** email-mcp server
5. **Log:** Success logged to email_execution.log
6. **Move:** File moved to Done/

### Output: Log Entry

```
[2026-02-24 11:50:22] Email Execution Started
  File: email_client_20260224.md
  To: client@example.com
  Subject: Project Proposal Update

[2026-02-24 11:50:25] Validation: Passed
  Recipient: Valid
  Subject: Valid (26 chars)
  Body: Valid (234 chars)

[2026-02-24 11:50:26] MCP Call: email-mcp
  Server: email-mcp (configured in mcp.json)
  Timeout: 30s

[2026-02-24 11:50:28] Email Sent Successfully
  Recipient: client@example.com
  Message ID: <abc123@gmail.com>
  Delivery: Confirmed

[2026-02-24 11:50:29] Task Completed
  Moved to: AI_Employee_Vault/Done/email_client_20260224.md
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
        # Check if email task
        if is_email_task(file):
            # Execute email skill
            execute_email_skill(file)
```

### With Approval Manager

- Approval Manager creates approval request
- Human moves to Approved/
- Email Execution Skill detects and executes
- Complete workflow logged

---

## Quality Checklist

Before sending email:

- [ ] Approval confirmed
- [ ] Recipient email validated
- [ ] Subject is clear and appropriate
- [ ] Body content is complete
- [ ] No sensitive data exposed
- [ ] MCP server is available
- [ ] Logging is configured

---

## Security Considerations

1. **Validate recipient** - Ensure email is correct
2. **Check content** - No passwords, API keys, or sensitive data
3. **Verify approval** - Confirm human approved
4. **Log everything** - Complete audit trail
5. **Handle errors** - Don't expose system details in errors

---

## Success Criteria

Email execution is successful when:
- Email sent to correct recipient
- Content matches approval request
- Delivery confirmed by MCP/SMTP
- Complete log entry created
- Files moved to Done
- No errors or retries needed
