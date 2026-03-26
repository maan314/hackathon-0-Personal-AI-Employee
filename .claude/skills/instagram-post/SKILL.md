---
name: instagram-post
description: Post content to Instagram with image
trigger: When user wants to post to Instagram
---

# Instagram Post Skill

Posts content to Instagram automatically with image upload support.

## Usage

```
/instagram-post "Caption text" "path/to/image.jpg"
```

## Features

- Image upload support (required)
- Caption with human-like typing
- Automatic login detection
- Comprehensive error handling
- Audit logging integration
- Screenshot debugging

## Parameters

- `caption` (required): Post caption text
- `image_path` (required): Path to image file

## Returns

- Success/failure status
- Error messages if any
- Audit log entry

## Examples

```
/instagram-post "Just achieved Gold Tier! 🚀 #AI #Automation" "./images/achievement.jpg"
```

## Notes

- Instagram REQUIRES an image for posts
- Text-only posts are not supported
- First run requires manual Instagram login
- Session is saved for future posts
- All activity logged to audit system
- Supports JPG, PNG image formats
