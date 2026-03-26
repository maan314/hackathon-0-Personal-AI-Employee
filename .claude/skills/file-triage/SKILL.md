# File Triage Skill

**Skill Type:** Bronze Tier - Basic Decision Making
**Purpose:** Analyze incoming files and determine appropriate routing

---

## Overview

This skill enables you to process files from the Inbox, understand their content, and route them to the appropriate folder based on their requirements.

---

## Step-by-Step Procedure

### Step 1: Read the Task File

1. Navigate to `AI_Employee_Vault/Inbox/`
2. Identify all files present (ignore hidden files starting with `.`)
3. For each file, read the entire contents
4. Note the file type (text, markdown, data file, etc.)

### Step 2: Analyze the Content

Ask yourself these questions:

**Content Analysis:**
- What is the main subject or topic?
- What information does this file contain?
- Is there a clear request or action item?
- Who is the intended audience or recipient?

**Action Requirements:**
- Does this require a response or action from me?
- Does this require human approval or decision?
- Is this informational only (FYI)?
- Is this already complete or resolved?

**Urgency Assessment:**
- Are there time-sensitive elements?
- Are there explicit deadlines mentioned?
- What is the priority level (high/medium/low)?

### Step 3: Categorize the File

Based on your analysis, determine the appropriate category:

**Category A: Needs Action**
- File contains a clear task or request
- Action can be taken without human approval
- Examples: data entry, report generation, routine emails

**Category B: Needs Approval**
- File requires human decision or approval
- High-risk or high-value actions
- Examples: financial commitments, external communications, legal matters

**Category C: Done/Archive**
- File is informational only
- No action required
- Already completed or resolved
- Examples: receipts, confirmations, FYI messages

### Step 4: Create Summary

Write a concise summary including:

1. **File Name:** Original filename
2. **Type:** Document type (email, report, invoice, etc.)
3. **Subject:** One-line description of content
4. **Key Points:** 2-3 bullet points of main information
5. **Recommended Action:** What should be done next
6. **Routing Decision:** Which folder (Needs_Action, Needs_Approval, or Done)

### Step 5: Write Output Markdown

Create a task file in the appropriate destination folder using this format:

```
---
type: general_task
status: pending
priority: [low|medium|high]
created_at: [ISO 8601 timestamp]
related_files: ["AI_Employee_Vault/Inbox/[filename]"]
source_file: [original filename]
triage_decision: [needs_action|needs_approval|done]
---

# [Clear Task Title]

## Summary
[2-3 sentence overview of what this file contains]

## Key Information
- [Key point 1]
- [Key point 2]
- [Key point 3]

## Recommended Action
[What should be done with this file]

## Routing Rationale
[Brief explanation of why this was routed to this folder]

## Notes
Triaged on [timestamp] by AI Employee file triage system.
```

### Step 6: Route the File

1. Create the task markdown file in the destination folder:
   - `Needs_Action/` for actionable items
   - `Needs_Approval/` for items requiring human review
   - `Done/` for informational/completed items

2. Leave the original file in `Inbox/` (do not delete or move it)

3. Update the Dashboard with the triage action

---

## Decision Matrix

Use this matrix to guide routing decisions:

| Condition | Route To |
|-----------|----------|
| Clear action + Low risk + No approval needed | Needs_Action |
| Requires decision or approval | Needs_Approval |
| Financial commitment > $100 | Needs_Approval |
| External communication to unknown contact | Needs_Approval |
| Informational only, no action needed | Done |
| Already completed or resolved | Done |
| Uncertain or ambiguous | Needs_Approval |

---

## Quality Checklist

Before completing triage, verify:

- [ ] File has been fully read and understood
- [ ] Summary accurately reflects content
- [ ] Priority level is appropriate
- [ ] Routing decision follows the decision matrix
- [ ] Task markdown is properly formatted
- [ ] Related files are correctly referenced
- [ ] Rationale is clearly documented

---

## Common Pitfalls to Avoid

1. **Don't assume context** - Read the entire file before deciding
2. **Don't route high-risk items to Needs_Action** - When in doubt, use Needs_Approval
3. **Don't delete original files** - Always preserve the source
4. **Don't skip documentation** - Always explain your routing decision
5. **Don't rush** - Take time to understand the content fully

---

## Examples

**Example 1: Invoice (Needs_Approval)**
- Contains financial commitment
- Requires payment authorization
- Route to Needs_Approval for human review

**Example 2: Meeting Notes (Done)**
- Informational only
- No action items for AI employee
- Route to Done for archival

**Example 3: Data Entry Request (Needs_Action)**
- Clear task with specific instructions
- Low risk, routine operation
- Route to Needs_Action for processing

---

## Success Criteria

Triage is successful when:
- Files are routed to the correct folder
- Task descriptions are clear and actionable
- Priority levels are accurate
- No high-risk items bypass approval
- All decisions are documented with rationale
