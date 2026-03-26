# Approval Manager Skill

**Skill Type:** Silver Tier - Human-in-the-Loop Workflow
**Purpose:** Manage approval workflow for high-risk actions

---

## Trigger

When an action is about to be executed that requires human approval

---

## Workflow

### Step 1: Detect Approval Requirement

Before executing ANY action, check if it requires approval:

**Requires Approval:**
- Financial commitments > $100
- Payments, purchases, or contracts
- External communications to unknown contacts
- Emails to recipients not in known contacts list
- Bulk communications (>10 recipients)
- Legal or contractual matters
- Security or access changes
- Destructive actions (delete, remove, cancel)
- Strategic decisions (hiring, partnerships, roadmap)
- Public statements or social media posts
- Ambiguous or unclear requirements

**Auto-Approve:**
- Tasks < $50
- Emails to known contacts (in Company_Handbook)
- Internal communications
- Routine data entry and organization
- Report generation
- File management within vault
- Meeting scheduling with known contacts

### Step 2: Create Approval Request

If approval required, create file in `AI_Employee_Vault/Needs_Approval/`

**Filename Format:** `approval_request_<timestamp>.md`

**Template:**

```markdown
---
type: approval_request
status: pending
created_at: <ISO 8601 timestamp>
action_type: <email|payment|communication|security|other>
risk_level: <low|medium|high>
---

# Approval Request: <Brief Title>

## Action Summary

<2-3 sentence overview of what you want to do>

## Details

**Action Type:** <Type of action>

**What will be done:**
<Detailed description of the action>

**Why this is needed:**
<Justification and context>

**Risk Assessment:**
<What could go wrong, potential impact>

**Cost/Impact:**
<Financial cost or operational impact>

## Approval Criteria

This action requires approval because:
- [ ] <Reason 1>
- [ ] <Reason 2>
- [ ] <Reason 3>

## Recommendation

**I recommend:** <APPROVE or REJECT>

**Reasoning:** <Why you recommend this>

## Alternatives Considered

1. **Alternative 1:** <Description>
   - Pros: <Benefits>
   - Cons: <Drawbacks>

2. **Alternative 2:** <Description>
   - Pros: <Benefits>
   - Cons: <Drawbacks>

## If Approved

Next steps:
1. <Step 1>
2. <Step 2>
3. <Step 3>

Expected completion: <Timeframe>

## If Rejected

Alternative actions:
1. <Alternative action 1>
2. <Alternative action 2>

---

## Instructions for Human

**To approve:** Move this file to `AI_Employee_Vault/Approved/`

**To reject:** Move this file to `AI_Employee_Vault/Rejected/`

**To request changes:** Edit this file and add your feedback below

---

## Human Decision

[Add APPROVED or REJECTED here]

[Add any notes or conditions here]
```

### Step 3: Wait for Human Decision

**Polling Mechanism:**

1. Check every 30 seconds if file has been moved
2. Look in `Approved/` folder for the file
3. Look in `Rejected/` folder for the file
4. Maximum wait time: 24 hours (configurable)

**While Waiting:**
- Log status: "Waiting for approval on [filename]"
- Do NOT proceed with action
- Do NOT timeout prematurely
- Continue monitoring other tasks

### Step 4: Process Decision

**If Approved:**
1. Log: "Action approved by human: [filename]"
2. Read any conditions or notes from human
3. Proceed with MCP execution
4. Move approval file to `Done/` after completion

**If Rejected:**
1. Log: "Action rejected by human: [filename]"
2. Read rejection reason
3. Do NOT execute action
4. Consider alternatives from approval request
5. Move rejection file to `Done/`

**If Timeout (24 hours):**
1. Log: "Approval request timed out: [filename]"
2. Do NOT execute action
3. Create notification for human
4. Move to `Needs_Approval/` with timeout note

### Step 5: Execute Only After Approval

**CRITICAL RULE:** Only call MCP or execute action AFTER approval received

```python
# Pseudocode
if requires_approval(action):
    approval_file = create_approval_request(action)
    decision = wait_for_approval(approval_file, timeout=86400)

    if decision == "APPROVED":
        execute_action(action)
    else:
        log("Action not approved, skipping execution")
else:
    # Auto-approved, execute immediately
    execute_action(action)
```

---

## Approval Request Examples

### Example 1: Email to Unknown Contact

```markdown
---
type: approval_request
status: pending
created_at: 2026-02-24T11:48:22Z
action_type: email
risk_level: medium
---

# Approval Request: Send Email to New Client

## Action Summary

Send project proposal email to new client contact at newclient@example.com

## Details

**Action Type:** External Email Communication

**What will be done:**
Send email with project proposal attachment to new client contact

**Why this is needed:**
Client requested proposal via WhatsApp message (urgent keyword detected)

**Risk Assessment:**
- Could send to wrong recipient
- Proposal might contain outdated pricing
- First contact with this client

**Cost/Impact:**
No direct cost. Potential business opportunity worth $5,000+

## Approval Criteria

This action requires approval because:
- [x] External communication to unknown contact
- [x] First interaction with new client
- [x] Contains business proposal

## Recommendation

**I recommend:** APPROVE

**Reasoning:** Client explicitly requested proposal. Contact verified via WhatsApp.

## Alternatives Considered

1. **Wait for more information**
   - Pros: More time to verify contact
   - Cons: Delays response, may lose opportunity

2. **Request human to send manually**
   - Pros: Human oversight on first contact
   - Cons: Slower response time

## If Approved

Next steps:
1. Verify proposal is current
2. Send email via email-mcp
3. Log sent email
4. Create follow-up reminder

Expected completion: Within 5 minutes

## If Rejected

Alternative actions:
1. Draft email for human review
2. Request more information about client
3. Wait for human to make first contact

---

## Instructions for Human

**To approve:** Move this file to `AI_Employee_Vault/Approved/`

**To reject:** Move this file to `AI_Employee_Vault/Rejected/`

---

## Human Decision

[Add APPROVED or REJECTED here]
```

### Example 2: Payment Processing

```markdown
---
type: approval_request
status: pending
created_at: 2026-02-24T11:48:22Z
action_type: payment
risk_level: high
---

# Approval Request: Process Invoice Payment

## Action Summary

Process payment of $250 for monthly software subscription invoice

## Details

**Action Type:** Financial Payment

**What will be done:**
Pay invoice #INV-2024-001 for $250 to SoftwareVendor Inc.

**Why this is needed:**
Monthly recurring invoice received via email (invoice keyword detected)

**Risk Assessment:**
- Financial commitment > $100
- Could pay wrong amount
- Could pay to wrong vendor
- Recurring payment commitment

**Cost/Impact:**
$250 immediate cost, $3,000 annual commitment

## Approval Criteria

This action requires approval because:
- [x] Financial commitment > $100
- [x] Recurring payment
- [x] External vendor payment

## Recommendation

**I recommend:** APPROVE

**Reasoning:** Legitimate recurring invoice, vendor verified, amount matches contract.

## Alternatives Considered

1. **Delay payment**
   - Pros: More time to verify
   - Cons: Late fees, service interruption

2. **Request human to pay manually**
   - Pros: Human verification of payment
   - Cons: Delays payment, manual work

## If Approved

Next steps:
1. Verify invoice details
2. Process payment via payment system
3. Log transaction
4. File invoice in Done/

Expected completion: Within 10 minutes

## If Rejected

Alternative actions:
1. Request human to review invoice
2. Verify vendor details
3. Check contract terms

---

## Instructions for Human

**To approve:** Move this file to `AI_Employee_Vault/Approved/`

**To reject:** Move this file to `AI_Employee_Vault/Rejected/`

---

## Human Decision

[Add APPROVED or REJECTED here]
```

---

## Integration with Orchestrator

The orchestrator monitors `Approved/` folder:

```python
# In orchestrator.py
def process_approved():
    approved_files = get_files_in_folder("AI_Employee_Vault/Approved")

    for file in approved_files:
        # Read approval request
        action_details = parse_approval_file(file)

        # Execute via MCP
        execute_mcp_action(action_details)

        # Move to Done
        move_to_done(file)
```

---

## Quality Checklist

Before creating approval request:

- [ ] Clearly explained what will be done
- [ ] Justified why approval is needed
- [ ] Assessed risks accurately
- [ ] Provided alternatives
- [ ] Included clear next steps
- [ ] Set appropriate timeout
- [ ] Made recommendation with reasoning

---

## Important Rules

1. **NEVER execute without approval** for high-risk actions
2. **ALWAYS wait** for human decision
3. **DO NOT timeout prematurely** (default: 24 hours)
4. **LOG everything** - requests, decisions, executions
5. **RESPECT rejections** - do not retry without changes
6. **DOCUMENT reasoning** - explain why approval needed

---

## Success Criteria

Approval workflow is successful when:
- High-risk actions are caught before execution
- Approval requests are clear and complete
- Human can make informed decision
- Approved actions execute correctly
- Rejected actions are not executed
- Complete audit trail maintained
