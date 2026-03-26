# Human Approval Skill

**Purpose:** Human-in-the-loop workflow for sensitive actions

## Usage

Call this skill when an action requires human approval. Creates approval request and waits for decision.

## How to Use

```bash
python scripts/request_approval.py --action "Send email to client" --details "Email content..." --timeout 3600
```

## Parameters

- `--action` - Brief description of action (required)
- `--details` - Full details of what will be done (required)
- `--timeout` - Max wait time in seconds (optional, default: 3600)

## Workflow

1. Creates approval request file in AI_Employee_Vault/Needs_Approval/
2. Waits for human to add APPROVED or REJECTED to the file
3. Returns approval status

## Output

Success: "Action approved by human"
Rejected: "Action rejected by human"
Timeout: "Approval request timed out after X seconds"

## Notes

- Human must edit the approval file and add "APPROVED" or "REJECTED"
- Checks file every 5 seconds
- Default timeout: 1 hour
- File remains in Needs_Approval folder for audit trail
