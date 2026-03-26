---
name: facebook-post
description: Post content to Facebook automatically
trigger: When user wants to post to Facebook
---

# Facebook Post Skill

Posts content to Facebook automatically with human-like typing simulation.

## Usage

```
/facebook-post "Your post content here"
```

## Features

- Human-like typing simulation
- Automatic login detection
- Comprehensive error handling
- Audit logging integration
- Screenshot debugging

## Parameters

- `content` (required): Post text content

## Returns

- Success/failure status
- Error messages if any
- Audit log entry

## Examples

```
/facebook-post "Just achieved Gold Tier! 🚀 Full Digital FTE capability achieved. #AI #Automation"
```

## Notes

- First run requires manual Facebook login
- Session is saved for future posts
- All activity logged to audit system
- Screenshots saved for debugging
