# Vault File Manager Skill

**Purpose:** Manage task workflow by moving files between vault folders

## Usage

Call this skill to move task files through the workflow pipeline.

## How to Use

```bash
python scripts/move_task.py --file "task.md" --from inbox --to needs_action
```

## Parameters

- `--file` - Filename to move (required)
- `--from` - Source folder: inbox, needs_action, needs_approval, done (required)
- `--to` - Destination folder: inbox, needs_action, needs_approval, done (required)

## Folder Mapping

- `inbox` → AI_Employee_Vault/Inbox/
- `needs_action` → AI_Employee_Vault/Needs_Action/
- `needs_approval` → AI_Employee_Vault/Needs_Approval/
- `done` → AI_Employee_Vault/Done/

## Output

Success: "Moved task.md from Inbox to Needs_Action"
Error: "Failed to move file: [error message]"

## Notes

- Validates file exists before moving
- Creates destination folder if needed
- Prevents overwriting existing files
- Returns clear error messages
