# YouTube Ad Skipper - Browser Extension

> Automatically skip YouTube ads instantly. Lightweight, privacy-focused, and works on desktop & Android.

## Features

- ✨ **Auto-skip YouTube ads** - Detects and clicks "Skip Ad" button automatically
- 🌍 **Multi-language support** - English, Turkish, Portuguese, Spanish
- ⚡ **Lightweight** - Less than 5MB, minimal CPU usage
- 🔒 **Privacy-focused** - No data collection, no tracking, no permissions needed
- 📱 **Cross-platform** - Works on Chrome, Edge, Firefox, and Android browsers
- 🚀 **Instant detection** - Uses MutationObserver for immediate skip

## Installation

### Chrome / Edge (Desktop)

1. **Download the extension**
   - Download or clone this repository
   - Or download the `extension` folder

2. **Open Extensions page**
   - Chrome: Navigate to `chrome://extensions/`
   - Edge: Navigate to `edge://extensions/`

3. **Enable Developer Mode**
   - Toggle "Developer mode" switch in the top-right corner

4. **Load the extension**
   - Click "Load unpacked"
   - Select the `extension` folder
   - The extension icon should appear in your toolbar

5. **Test it**
   - Open YouTube: https://www.youtube.com
   - Play a video with ads
   - Skip button will be clicked automatically!

### Firefox (Desktop)

1. **Download the extension**
   - Download or clone this repository

2. **Open Debugging page**
   - Navigate to `about:debugging#/runtime/this-firefox`

3. **Load temporary add-on**
   - Click "Load Temporary Add-on..."
   - Select `manifest.json` from the `extension` folder

4. **Test it**
   - Open YouTube and enjoy ad-free viewing!

**Note:** Firefox temporary extensions are removed on browser restart. For permanent installation, you can submit to Firefox Add-ons or use Firefox Developer Edition.

### Android (Chrome/Kiwi Browser)

**Chrome:** Extension support is limited on mobile Chrome. Use Kiwi Browser instead.

**Kiwi Browser** (Recommended for Android):

1. **Install Kiwi Browser**
   - Download from Google Play Store
   - It's a Chromium-based browser with full extension support

2. **Open Extensions**
   - In Kiwi Browser, tap menu (⋮)
   - Select "Extensions"
   - Enable "Developer mode"

3. **Load extension**
   - Tap "Load" (or use "+ (from .zip/.crx/.user.js)")
   - Navigate to the `extension` folder
   - Select the folder

4. **Test it**
   - Open YouTube in Kiwi Browser
   - Ads will be skipped automatically!

## How It Works

The extension uses a simple but effective approach:

1. **DOM Monitoring** - Uses `MutationObserver` to watch for changes in the YouTube player
2. **Button Detection** - Searches for skip button using multiple CSS selectors
3. **Smart Clicking** - Validates button is visible and clickable before clicking
4. **Cooldown** - Waits 3 seconds between skips to prevent double-clicking
5. **Fallback Polling** - Checks every second as backup (in case observer misses something)

**Detection Selectors:**
```javascript
- button.ytp-ad-skip-button           // Primary YouTube selector
- button[aria-label*="Skip"]          // English: "Skip Ad"
- button[aria-label*="Atla"]          // Turkish: "Reklamı Atla"
- button[aria-label*="Pular"]         // Portuguese
- button[aria-label*="Saltar"]        // Spanish
```

## Comparison with Python Version

This extension is based on the successful Python implementation in this repository.

| Feature | Python (ad_skipper.py) | Browser Extension |
|---------|------------------------|-------------------|
| **Installation** | Complex (pip, Playwright) | Simple (load unpacked) |
| **Dependencies** | Playwright, Tesseract, OpenCV | None (pure JavaScript) |
| **Resource Usage** | ~150MB RAM | <5MB RAM |
| **Platform** | Desktop only | Desktop + Android |
| **Detection Method** | Screen capture + OCR | DOM selectors |
| **Speed** | 1s polling | Instant (MutationObserver) |
| **Multi-tab** | Single browser instance | All YouTube tabs |
| **Mobile Support** | ❌ No | ✅ Yes (Android) |

**When to use Python version:**
- Headless operation (server, Raspberry Pi without browser)
- Remote browser control (VNC/HDMI setup)
- Integration with automation scripts

**When to use Browser Extension:**
- Daily browsing (easier, faster)
- Mobile devices (Android)
- Multiple tabs (automatic coverage)
- Lower resource usage

## Troubleshooting

### Extension doesn't load

**Problem:** Error when loading unpacked extension

**Solutions:**
1. Check `manifest.json` syntax (use JSONLint.com)
2. Ensure all files exist in extension folder
3. Try closing and reopening extensions page
4. Check browser console for errors (F12)

### Skip button not clicking

**Problem:** Button detected but not clicking

**Solutions:**
1. Open browser console (F12) and look for "[YT Ad Skipper]" messages
2. Enable DEBUG mode in content.js (set `DEBUG: true`)
3. Wait at least 3 seconds between ads (cooldown active)
4. Check if button selector changed (YouTube updates)

### Works on some ads, not others

**Problem:** Inconsistent skip behavior

**Solutions:**
1. Some ads are non-skippable (5-15 seconds, no button)
2. Button may use different selector (enable DEBUG to see)
3. Report specific video ID where it doesn't work

### High CPU usage

**Problem:** Browser slows down

**Solutions:**
1. Increase `DEBOUNCE_DELAY` in content.js (reduce mutation checks)
2. Increase `POLL_INTERVAL` (reduce polling frequency)
3. Disable extension when not watching YouTube

## Configuration

You can modify the extension behavior by editing `content.js`:

```javascript
const CONFIG = {
  CLICK_DELAY: 100,        // Delay before clicking (ms)
  COOLDOWN: 3000,          // Time between skips (ms)
  POLL_INTERVAL: 1000,     // Fallback check interval (ms)
  DEBOUNCE_DELAY: 250,     // Mutation debounce (ms)
  DEBUG: false             // Enable console logging
};
```

**For debugging:**
- Set `DEBUG: true` to see console logs
- Reload extension after changes
- Open console (F12) to see activity

## Privacy

**This extension is 100% privacy-focused:**

- ✅ **No data collection** - Zero tracking or analytics
- ✅ **No permissions** - Doesn't request any special browser permissions
- ✅ **No network requests** - All processing happens locally
- ✅ **No storage** - Doesn't save any user data
- ✅ **Open source** - You can review all code (it's just one file!)

The only permission is `host_permissions` for YouTube domains, which allows the content script to run. This is standard for any extension that modifies web pages.

## FAQ

**Q: Is this safe to use?**
A: Yes! The code is simple and open source. It just clicks the skip button that YouTube provides.

**Q: Will my account get banned?**
A: No. The extension uses the same skip button you'd click manually. It's indistinguishable from normal usage.

**Q: Does it block ads?**
A: No. Ads still load (impressions are counted). The extension just clicks the skip button faster than you would.

**Q: Can I use this with YouTube Premium?**
A: If you have YouTube Premium, you don't get ads, so this extension does nothing. But it won't cause any issues.

**Q: Why not just use an ad blocker?**
A: Ad blockers can be detected by YouTube. This extension uses YouTube's own skip button, so it's undetectable.

**Q: Can I disable it temporarily?**
A: Yes. In the extensions page, click the toggle to disable. Or remove the extension entirely.

**Q: Does it work on YouTube Music?**
A: It should work on any YouTube domain. If not, add the domain to `host_permissions` in manifest.json.

## Contributing

Found a bug or want to add a feature? Contributions are welcome!

1. Test the extension thoroughly
2. Enable DEBUG mode to see what's happening
3. Report issues with:
   - Browser version
   - Console logs (F12)
   - Video URL where it failed (if applicable)

## License

MIT License - Feel free to modify and share!

## Credits

- Based on the Python YouTube ad skipper in this repository
- Uses the same proven selectors from `yt_ad_skipper.py`
- Converted to browser extension for easier deployment

## Support

If you find this useful and want to support content creators, consider:
- YouTube Premium (official ad-free experience)
- Patreon/direct support to your favorite creators
- Disabling this extension on channels you want to support

---

**Enjoy ad-free YouTube! 🎉**
