# Create Plan Skill

**Skill Type:** Bronze Tier - Task Planning & Analysis
**Purpose:** Analyze tasks and create structured execution plans

---

## Trigger

When a new task file appears in `AI_Employee_Vault/Needs_Action/`

---

## Workflow

### Step 1: Read Task File

- Navigate to `AI_Employee_Vault/Needs_Action/`
- Identify the task file to process
- Read complete file contents
- Extract metadata (type, priority, source)

### Step 2: Analyze Intent

Ask yourself:
- What is the core objective?
- What outcome is expected?
- What resources are needed?
- Are there any risks or constraints?
- Is this urgent or time-sensitive?

### Step 3: Determine Approval Requirements

**Requires Approval if ANY apply:**
- Financial commitment > $100
- External communication to unknown contacts
- Legal or contractual matters
- Security or access changes
- Destructive actions (delete, remove, cancel)
- Strategic decisions
- Ambiguous or unclear requirements

**Auto-Approve if:**
- Routine operations < $50
- Internal communications
- Data entry and organization
- Report generation
- File management

### Step 4: Create Structured Plan

Create file: `Plans/Plan_<timestamp>.md`

**Plan Template:**

```markdown
---
type: execution_plan
status: pending
created_at: <ISO 8601 timestamp>
source_file: <original filename>
priority: <high|medium|low>
requires_approval: <yes|no>
---

# Execution Plan: <Task Title>

## Objective

<Clear, concise statement of what needs to be accomplished>

## Steps Checklist

- [ ] Step 1: <First action>
- [ ] Step 2: <Second action>
- [ ] Step 3: <Third action>
- [ ] Step 4: <Fourth action>
- [ ] Step 5: <Verification and completion>

## Approval Required

**<YES or NO>**

<If YES, explain why approval is needed>

## Risk Assessment

- **Low Risk:** <List low-risk aspects>
- **Medium Risk:** <List medium-risk aspects>
- **High Risk:** <List high-risk aspects>

## Expected Outcome

<Description of what success looks like>

## Notes

<Any additional context, assumptions, or considerations>
```

### Step 5: Route Based on Approval

**If Approval Required:**
1. Create plan in `/Plans`
2. Move original file to `Needs_Approval/`
3. Wait for human to review
4. Human moves to `Approved/` or `Rejected/`

**If Auto-Approved:**
1. Create plan in `/Plans`
2. Keep file in `Needs_Action/` for execution
3. Proceed with execution workflow

### Step 6: Do NOT Move File Yet

**IMPORTANT:** Do NOT move the original file to Done until:
- Plan is approved (if approval required), OR
- Task is fully completed (if auto-approved)

---

## Priority Assessment

**High Priority:**
- Contains keywords: urgent, asap, critical, emergency
- Time-sensitive deadlines
- Blocks other work
- High business impact

**Medium Priority:**
- Standard business operations
- Moderate impact
- Flexible timeline

**Low Priority:**
- No immediate deadline
- Low impact
- Nice-to-have items

---

## Example Plans

### Example 1: Email Task (Requires Approval)

```markdown
---
type: execution_plan
status: pending
created_at: 2026-02-24T11:47:00Z
source_file: email_client_20260224.md
priority: high
requires_approval: yes
---

# Execution Plan: Respond to Client Email

## Objective

Respond to client inquiry about project proposal update

## Steps Checklist

- [ ] Step 1: Read full email content
- [ ] Step 2: Review current project proposal
- [ ] Step 3: Draft response with updated information
- [ ] Step 4: Get approval for response
- [ ] Step 5: Send email to client

## Approval Required

**YES**

External communication to client requires approval before sending.

## Risk Assessment

- **Low Risk:** Internal review process
- **Medium Risk:** Client communication timing
- **High Risk:** None

## Expected Outcome

Client receives updated proposal information and response within 24 hours.

## Notes

Client is waiting for response. Ensure proposal is current before replying.
```

### Example 2: File Organization (Auto-Approved)

```markdown
---
type: execution_plan
status: pending
created_at: 2026-02-24T11:47:00Z
source_file: organize_files.md
priority: low
requires_approval: no
---

# Execution Plan: Organize Downloads Folder

## Objective

Organize files in Downloads folder by type and date

## Steps Checklist

- [ ] Step 1: Scan Downloads folder
- [ ] Step 2: Create category folders (Documents, Images, Archives)
- [ ] Step 3: Move files to appropriate folders
- [ ] Step 4: Remove duplicates
- [ ] Step 5: Verify organization complete

## Approval Required

**NO**

Routine file organization, low risk, no external impact.

## Risk Assessment

- **Low Risk:** All aspects
- **Medium Risk:** None
- **High Risk:** None

## Expected Outcome

Downloads folder organized with files sorted by type in appropriate subfolders.

## Notes

Backup important files before organizing. Check for duplicates.
```

---

## Quality Checklist

Before finalizing plan:

- [ ] Objective is clear and measurable
- [ ] Steps are actionable and sequential
- [ ] Approval requirement is correctly assessed
- [ ] Priority level is justified
- [ ] Risk assessment is complete
- [ ] Expected outcome is specific
- [ ] All assumptions documented

---

## Success Criteria

A successful plan includes:
- Clear understanding of task intent
- Actionable steps that can be executed
- Appropriate approval assessment
- Realistic outcome expectations
- Complete risk analysis

---

## Integration

This skill integrates with:
- **File Watcher:** Triggered when new files appear
- **Orchestrator:** Coordinates plan creation workflow
- **Human Approval Skill:** Routes high-risk plans for review
- **Task Execution:** Provides plans for execution

---

## Important Notes

- Do NOT execute the task, only create the plan
- Do NOT move files to Done until task is complete
- Do NOT skip approval for high-risk items
- Always document your reasoning
- Keep plans concise but complete
