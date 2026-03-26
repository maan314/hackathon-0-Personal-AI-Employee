# 🚀 QUICK START GUIDE

## Start the System (Right Now)

```bash
cd D:\Quarter-4\hackathon-0
python core/master_watcher.py
```

That's it! The system is now running with:
- ✅ Triple loop prevention
- ✅ Mandatory verification
- ✅ Post URL capture
- ✅ Strict workflow pipeline
- ✅ Comprehensive logging

---

## What Happens Next

1. **Drop a file in Inbox**
   ```
   AI_Employee_Vault/Inbox/my_post.txt
   ```

2. **System automatically:**
   - Assigns unique TASK_ID
   - Checks for duplicates (SKIPS if already processed)
   - Validates format
   - Executes post
   - Verifies post was published
   - Captures post URL
   - Moves to Done folder
   - Creates log with URL

3. **Check the log**
   ```
   cat Logs/TASK_*.md
   ```

---

## File Format

```
PLATFORM: twitter
SCHEDULE: immediate

--- CORE MESSAGE ---
Your post content here
```

Supported platforms: `twitter`, `facebook`, `linkedin`, `instagram`

---

## Monitor the System

```bash
# Watch logs in real-time
tail -f Logs/master_watcher.log

# Check task tracker
cat core/task_tracker.json

# Verify system health
python verify_system.py
```

---

## Key Features

### Loop Prevention
- Same file dropped twice? **SKIPPED automatically**
- TASK_ID already exists? **SKIPPED automatically**
- File marked completed? **SKIPPED automatically**

### Verification
- Facebook post? **Searches feed, captures URL**
- Twitter post? **Searches timeline, captures URL**
- LinkedIn post? **Searches feed, captures URL**
- Instagram post? **Verifies dialog closed**

### Error Handling
- Post fails? **Retries max 2 times**
- Still fails? **Moves to Errors folder**
- Verification fails? **Moves to Errors folder**

---

**Ready to run. Start it now:**

```bash
python core/master_watcher.py
```
