# Session Management - Multi-Platform Login

## How It Works

All platforms (Facebook, Twitter, Instagram) now use **persistent browser contexts** which automatically save your login session.

### First Time Login

When you run the system for the first time on each platform:

1. **Browser Opens** - Chromium browser opens automatically
2. **Login Prompt** - System detects you're not logged in
3. **Wait Time** - You have **120 seconds (2 minutes)** to log in manually
4. **Session Saved** - After successful login, session is automatically saved
5. **Continue** - System proceeds with posting

### Subsequent Runs

On all future runs:
- ✅ Browser opens with saved session
- ✅ Already logged in automatically
- ✅ No manual login needed
- ✅ Posts immediately

## Session Storage Location

Sessions are stored in:
```
browser_data/
├── facebook/     # Facebook session
├── instagram/    # Instagram session
├── twitter/      # Twitter session
└── linkedin/     # LinkedIn session
```

## Clear Sessions (If Needed)

To log out and start fresh:

```bash
# Clear all sessions
rm -rf browser_data/

# Clear specific platform
rm -rf browser_data/facebook
rm -rf browser_data/instagram
rm -rf browser_data/twitter
```

## Login Process Per Platform

### Facebook
- Opens: https://www.facebook.com/
- Login time: 120 seconds
- Session persists: Yes
- Next run: Auto-logged in

### Instagram
- Opens: https://www.instagram.com/
- Login time: 120 seconds
- Session persists: Yes
- Next run: Auto-logged in

### Twitter
- Opens: https://twitter.com/home
- Login time: 120 seconds
- Session persists: Yes
- Next run: Auto-logged in

### LinkedIn
- Opens: https://www.linkedin.com/feed/
- Login time: 60 seconds
- Session persists: Yes
- Next run: Auto-logged in

## Tips

1. **First Run**: Be ready to log in when browser opens
2. **2FA**: If you have 2-factor authentication, complete it within the 120 seconds
3. **Stay Logged In**: Check "Remember me" or "Stay logged in" options
4. **Session Expires**: If session expires, system will prompt for login again
5. **Multiple Accounts**: Each platform uses separate browser profile

## Security

- Sessions stored locally on your machine
- No passwords stored in code
- Uses browser's native session management
- Same security as using regular browser

## Troubleshooting

### Session Not Saving
- Make sure you complete login within 120 seconds
- Check browser_data/ folder has write permissions
- Don't close browser manually during login

### Session Expired
- Simply log in again when prompted
- System will save new session automatically

### Browser Crashes
- Clear browser data: `rm -rf browser_data/[platform]`
- Restart system and log in again
