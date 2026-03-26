---
name: twitter-post
description: Post content to Twitter/X with 280 character limit validation
trigger: When user wants to post to Twitter or X
---

# Twitter Post Skill

Posts content to Twitter/X automatically with character limit validation.

## Usage

```
/twitter-post "Your tweet content here"
```

## Features

- 280 character limit validation
- Human-like typing simulation
- Automatic login detection
- Comprehensive error handling
- Audit logging integration
- Activity summary generation

## Parameters

- `content` (required): Tweet text (max 280 characters)

## Returns

- Success/failure status
- Error messages if any
- Audit log entry

## Examples

```
/twitter-post "Just achieved Gold Tier! 🚀 #AI #Automation"
```

## Notes

- First run requires manual Twitter login
- Session is saved for future posts
- Character limit strictly enforced
- All activity logged to audit system
