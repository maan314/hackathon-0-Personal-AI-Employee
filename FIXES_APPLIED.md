# Fixes Applied - 2026-03-26

## Issues Identified

1. **Files stuck in Needs_Action folder**
   - Twitter post: FAILED (Could not click Post button)
   - Instagram post: FAILED (No image - Instagram requires images)
   - Both files marked as "processed this session" even though they failed
   - Files couldn't retry because they were marked as processed

2. **Root Causes**
   - Session tracking (`processed_task_files`) marked files as processed regardless of success/failure
   - Image generation only happened in Inbox workflow, not for files directly in Needs_Action
   - Failed tasks had no retry mechanism within the same session

## Fixes Applied

### Fix 1: Only Mark Successful Tasks as Processed
**File:** `core/master_watcher.py` (lines 2462-2470)

**Before:**
```python
# Mark as processed (happens for both success and failure)
processed_task_files.add(filename)
```

**After:**
```python
if result['success']:
    # Mark as processed ONLY on success
    processed_task_files.add(filename)
    log(f"   ✓ Marked as processed (success)", "DEBUG")
else:
    log(f"✗ Task failed: {filename} - {result['message']}", "ERROR")
    log(f"   ⚠ NOT marking as processed - will retry next cycle", "WARNING")
```

**Impact:** Failed tasks will now retry automatically in the next cycle (every 10 seconds)

### Fix 2: Add Image Generation to parse_task_file
**File:** `core/master_watcher.py` (lines 1036-1070)

**Added:** Image generation logic when `GENERATE_IMAGE: true` is detected in files that are directly in Needs_Action (bypassing Inbox)

```python
# Check if image generation is requested (for files directly in Needs_Action)
if not image_path:
    generate_image = re.search(r'GENERATE_IMAGE:\s*true', content, re.IGNORECASE)
    if generate_image:
        # Extract topic and image prompt
        # Generate image using generate_post_image()
```

**Impact:** Instagram posts will now have images generated even when files are placed directly in Needs_Action

## Expected Behavior After Fixes

1. **Twitter post** (`ai_human_twitter.txt`):
   - Will retry every 10 seconds until Post button click succeeds
   - Once successful, moves to Done folder
   - Creates log entry

2. **Instagram post** (`ai_human_instagram.txt`):
   - Will generate image on next cycle
   - Will post to Instagram with the generated image
   - Once successful, moves to Done folder
   - Creates log entry

3. **General workflow**:
   - Failed tasks remain in Needs_Action
   - Retry automatically every 10 seconds
   - Only successful tasks move to Done
   - Session tracking only marks successful tasks

## Next Steps

1. Restart the master_watcher.py
2. Monitor logs to see retry attempts
3. Check if Twitter post succeeds (may need to debug Post button selector)
4. Verify Instagram post generates image and posts successfully
5. Confirm both files move to Done folder after success

## Notes

- The Twitter failure might be due to UI changes on Twitter/X platform
- May need to update the Post button selector if it continues to fail
- Instagram now has proper image generation fallback

## Additional Fix: Twitter Post Button Click Issue

### Problem
- Twitter Post button was found but click was timing out
- Button might be disabled initially after typing
- Regular click had 30 second timeout which was too long
- Click order wasn't optimal (JavaScript click is most reliable)

### Fix 3: Improved Twitter Post Button Handling
**File:** `core/master_watcher.py` (lines 1998-2070)

**Changes:**
1. **Increased wait time after typing**: 2 seconds → 5 seconds
   - Twitter often disables the Post button initially
   - Needs time to process the tweet content

2. **Added button state check**:
   - Check if button has `aria-disabled="true"`
   - Wait additional 3 seconds if disabled

3. **Reordered click methods** (most reliable first):
   - JavaScript click (direct DOM manipulation)
   - Force click (bypasses actionability checks)
   - Regular click (standard Playwright click)

4. **Added timeout to clicks**: 5 seconds instead of default 30 seconds
   - Faster failure and retry
   - Moves to next method quicker

**Code Changes:**
```python
# Before
time.sleep(2)
click_methods = [
    ("regular click", lambda: post_button.click()),
    ("force click", lambda: post_button.click(force=True)),
    ("JavaScript click", ...)
]

# After
time.sleep(5)  # Wait longer for button to enable
# Check if button is disabled
is_disabled = post_button.get_attribute('aria-disabled')
if is_disabled == 'true':
    time.sleep(3)  # Wait more

click_methods = [
    ("JavaScript click", ...),  # Most reliable first
    ("force click", lambda: post_button.click(force=True, timeout=5000)),
    ("regular click", lambda: post_button.click(timeout=5000)),
]
```

### Expected Result
- Twitter posts should now succeed within 1-2 retry cycles
- Faster failure and retry (5s timeout vs 30s)
- More reliable click with JavaScript method first

