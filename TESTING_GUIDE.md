# Browser Extension Testing Guide

> Complete testing checklist before publishing to Chrome Web Store

## Phase 1: Local Installation & Basic Testing (15 minutes)

### Step 1: Install Extension Locally

**Chrome/Edge:**
```
1. Open chrome://extensions/
2. Enable "Developer mode" (top-right toggle)
3. Click "Load unpacked"
4. Select: /home/baykal/youtube_ad_skipper/extension
5. Verify: Extension appears in list with no errors
```

**Expected Result:**
- ✅ Extension loads without errors
- ✅ Icon appears in extensions list
- ✅ Status shows "Enabled"
- ✅ No error messages in console

**Check Console Immediately:**
```
1. Right-click extension in list
2. Click "Inspect views: service worker" or "background page"
3. Check for errors (should be none)
```

### Step 2: Verify Extension Is Active on YouTube

```
1. Go to: https://www.youtube.com
2. Press F12 (open Developer Console)
3. Look for: "[YT Ad Skipper] Extension loaded and ready!"
4. If you see it → Extension is working ✅
5. If not → Reload page and check again
```

**What You Should See in Console:**
```
[YT Ad Skipper] Extension loaded and ready!
[YT Ad Skipper] MutationObserver started
[YT Ad Skipper] Fallback polling started
```

### Step 3: Test Basic Ad Skipping

**Option A: Wait for Real Ads (Recommended)**
```
1. Browse YouTube normally
2. Play videos until an ad appears
3. Watch the skip button area
4. When "Skip Ad" button appears:
   - It should be clicked automatically
   - Console shows: "✓ Ad skipped successfully! (Total: 1)"
```

**Option B: Simulate Skip Button (Quick Test)**
```
1. Open YouTube
2. Press F12 (console)
3. Paste this code to create fake skip button:

const fakeButton = document.createElement('button');
fakeButton.className = 'ytp-ad-skip-button';
fakeButton.textContent = 'Skip Ad';
fakeButton.style.cssText = 'position:fixed; top:50%; left:50%; z-index:9999; padding:20px; background:red; color:white; font-size:20px;';
document.body.appendChild(fakeButton);

4. Button should be clicked within 1 second
5. Check console for: "✓ Ad skipped successfully!"
```

---

## Phase 2: Functional Testing (30 minutes)

### Test 1: Multiple Languages

**Test English:**
```
1. Go to YouTube (English interface)
2. Wait for ad with "Skip Ad" button
3. Verify: Button is clicked automatically ✅
```

**Test Turkish:**
```
1. Change YouTube language to Turkish:
   - Click profile icon → Language → Türkçe
2. Wait for ad with "Atla" button
3. Verify: Button is clicked automatically ✅
```

**Manual Selector Test:**
```javascript
// In console, check which selector works:
document.querySelector('button.ytp-ad-skip-button');           // Should find button
document.querySelector('button[aria-label*="Skip"]');         // Should find button
document.querySelector('button[aria-label*="Atla"]');         // Should find button (Turkish)
```

### Test 2: Non-Skippable Ads

**Expected Behavior:**
```
1. Play video with 5-15 second non-skippable ad
2. Extension should NOT click anything
3. Ad plays to completion
4. Console shows: No "Ad skipped" messages ✅
```

**Why:** Non-skippable ads don't have skip buttons. Extension correctly does nothing.

### Test 3: Multiple Sequential Ads

**Test Case:**
```
1. Find video with multiple ads in sequence
2. First ad → Skip button clicked ✅
3. Wait 3 seconds (cooldown)
4. Second ad → Skip button clicked ✅
5. Verify each ad is skipped
```

**Check Console:**
```
✓ Ad skipped successfully! (Total: 1)
✓ Ad skipped successfully! (Total: 2)
✓ Ad skipped successfully! (Total: 3)
```

### Test 4: Cooldown Mechanism

**Test:**
```
1. Create fake button (see code above)
2. Extension clicks it → Console shows "Total: 1"
3. Immediately create another fake button
4. Extension should NOT click (cooldown active)
5. Wait 3+ seconds
6. Create third fake button
7. Extension clicks it → Console shows "Total: 2" ✅
```

### Test 5: Multiple Tabs

**Test:**
```
1. Open 3 YouTube tabs
2. Play videos in all tabs
3. Wait for ads in each tab
4. Verify: Extension works in ALL tabs ✅
```

**Expected:** Each tab independently skips ads.

### Test 6: Page Navigation (YouTube SPA)

**Test:**
```
1. Start on YouTube home: youtube.com
2. Extension loads ✅
3. Click a video → Navigate to watch page
4. Extension still works ✅
5. Click another video
6. Extension still works ✅
```

**Check:** Extension survives YouTube's single-page app navigation.

---

## Phase 3: Edge Case Testing (20 minutes)

### Edge Case 1: Extension Installed Mid-Ad

**Test:**
```
1. Disable extension
2. Play YouTube video
3. Wait for ad to start playing
4. Enable extension while ad is running
5. Skip button should be clicked when it appears ✅
```

### Edge Case 2: Very Slow Network

**Test:**
```
1. Open Chrome DevTools (F12)
2. Go to Network tab
3. Set throttling to "Slow 3G"
4. Play video with ads
5. Extension should still detect and click skip button ✅
```

### Edge Case 3: Ad Loaded Before Extension

**Test:**
```
1. Clear browser cache
2. Go to YouTube video URL directly (bypass home page)
3. Ad might load before extension initializes
4. Fallback polling should catch it within 1 second ✅
```

### Edge Case 4: YouTube in Iframe

**Test:**
```
1. Find website with embedded YouTube video
2. Or create test HTML:

<!DOCTYPE html>
<html>
<body>
  <iframe width="560" height="315"
    src="https://www.youtube.com/embed/VIDEO_ID"
    frameborder="0" allowfullscreen>
  </iframe>
</body>
</html>

3. Play video in iframe
4. Extension should work (if iframe is youtube.com) ✅
```

### Edge Case 5: YouTube Music

**Test:**
```
1. Go to: https://music.youtube.com
2. Play songs with ads
3. Extension should skip ads (uses same selectors) ✅
```

**Note:** If doesn't work, add to manifest.json:
```json
"host_permissions": [
  "https://www.youtube.com/*",
  "https://m.youtube.com/*",
  "https://music.youtube.com/*"
]
```

---

## Phase 4: Performance Testing (15 minutes)

### Performance Test 1: CPU Usage

**Test:**
```
1. Open Chrome Task Manager (Shift + Esc)
2. Find "YouTube Ad Skipper" extension process
3. CPU usage should be: 0-1% when idle ✅
4. CPU usage during ad skip: <5% briefly ✅
```

**If CPU is high:**
- Increase DEBOUNCE_DELAY in content.js
- Increase POLL_INTERVAL
- Check for infinite loops in console

### Performance Test 2: Memory Usage

**Test:**
```
1. Open Chrome Task Manager
2. Memory usage should be: <5MB per tab ✅
3. Leave extension running for 1 hour
4. Memory should not grow significantly ✅
```

**If memory grows:**
- Check for memory leaks (unremoved event listeners)
- Check console for recurring errors

### Performance Test 3: YouTube Performance

**Test:**
```
1. Open YouTube without extension
2. Note video load time, page responsiveness
3. Enable extension
4. Reload YouTube
5. Performance should be identical ✅
```

**Tools:**
- Chrome DevTools → Performance tab
- Lighthouse audit (should score 90+ with extension)

---

## Phase 5: Cross-Browser Testing (30 minutes)

### Browser 1: Chrome (Latest)

**Test:**
```
1. Install in Chrome
2. Run all Phase 2 tests
3. All should pass ✅
```

**Check Version:**
```
chrome://version/
Should be: Chrome 120+ (or latest)
```

### Browser 2: Microsoft Edge (Latest)

**Test:**
```
1. Install in Edge (same process as Chrome)
2. Run all Phase 2 tests
3. All should pass ✅
```

**Note:** Edge is Chromium-based, should work identically.

### Browser 3: Firefox (Latest)

**Test:**
```
1. Open: about:debugging#/runtime/this-firefox
2. Load Temporary Add-on
3. Select: extension/manifest.json
4. Run all Phase 2 tests
5. All should pass ✅
```

**Known Differences:**
- Firefox removes temporary add-ons on browser restart (normal)
- For permanent install, need to submit to Firefox Add-ons

### Browser 4: Opera (Optional)

**Test:**
```
1. Opera uses Chromium engine
2. Should work identically to Chrome
3. Can install Chrome extensions directly
```

---

## Phase 6: Security & Privacy Review (15 minutes)

### Security Check 1: No Eval or Unsafe Code

**Check content.js for:**
```javascript
❌ eval()
❌ new Function()
❌ innerHTML (should use textContent)
❌ document.write()
❌ External script loading
```

**All should be absent** ✅

### Security Check 2: Permissions

**Check manifest.json:**
```json
"permissions": []  ✅ Should be empty!
"host_permissions": [
  "https://www.youtube.com/*",
  "https://m.youtube.com/*"
]  ✅ Only YouTube domains
```

**No Excessive Permissions:**
- ❌ No "tabs" permission
- ❌ No "storage" permission
- ❌ No "webRequest" permission
- ❌ No "<all_urls>" permission

### Security Check 3: Content Security Policy

**Verify CSP compliance:**
```
1. Open chrome://extensions/
2. Click extension details
3. Check "Errors" section
4. Should show: No CSP violations ✅
```

### Privacy Check 1: No Network Requests

**Test:**
```
1. Open DevTools Network tab
2. Enable extension
3. Browse YouTube for 5 minutes
4. Filter by extension name
5. Should show: 0 network requests ✅
```

### Privacy Check 2: No Data Storage

**Test:**
```
1. Open DevTools → Application tab
2. Check Local Storage
3. Check Session Storage
4. Check IndexedDB
5. Should show: No data from extension ✅
```

### Privacy Check 3: No Analytics/Tracking

**Code Review:**
```
1. Search content.js for:
   - "google-analytics"
   - "ga("
   - "gtag("
   - "fetch("
   - "XMLHttpRequest"
2. All should be absent ✅
```

---

## Phase 7: Code Quality Review (15 minutes)

### Code Quality Check 1: No Console Errors

**Test:**
```
1. Open DevTools Console
2. Browse YouTube for 5 minutes
3. Skip multiple ads
4. Should show: No errors (only info logs) ✅
```

**Acceptable Logs:**
```
✅ [YT Ad Skipper] Extension loaded
✅ [YT Ad Skipper] ✓ Ad skipped successfully!
```

**Unacceptable:**
```
❌ Uncaught TypeError: ...
❌ Uncaught ReferenceError: ...
❌ Failed to execute ...
```

### Code Quality Check 2: Manifest Validation

**Use Online Validator:**
```
1. Copy manifest.json content
2. Go to: https://jsonlint.com/
3. Paste and validate
4. Should show: Valid JSON ✅
```

**Chrome Extension Validator:**
```
1. Go to: chrome://extensions/
2. Enable Developer mode
3. Load extension
4. If manifest invalid, error appears immediately
5. Should show: No errors ✅
```

### Code Quality Check 3: Icon Validation

**Test:**
```
1. Check extension/icons/ folder
2. Verify files exist:
   - icon16.png  (16x16)
   - icon48.png  (48x48)
   - icon128.png (128x128)
3. Open each file to verify it's a valid PNG ✅
```

**Quick Test:**
```bash
file extension/icons/*.png
# Should output: PNG image data
```

---

## Phase 8: User Experience Testing (20 minutes)

### UX Test 1: First-Time User Experience

**Simulate new user:**
```
1. Remove extension completely
2. Load unpacked again (fresh start)
3. Go to YouTube
4. Play video with ad
5. Skip should work immediately with zero configuration ✅
```

### UX Test 2: Silent Operation

**Test:**
```
1. Browse YouTube normally
2. Extension should be completely silent:
   - No popups ✅
   - No notifications ✅
   - No UI changes ✅
   - No browser freezes ✅
```

**Only visible change:** Skip button gets clicked automatically.

### UX Test 3: Disable/Re-enable

**Test:**
```
1. Go to chrome://extensions/
2. Disable extension
3. Play YouTube ad → Skip button NOT clicked ✅
4. Enable extension
5. Refresh YouTube page
6. Play ad → Skip button IS clicked ✅
```

---

## Phase 9: Pre-Submission Checklist

### Before Submitting to Chrome Web Store:

**Files Ready:**
- [ ] manifest.json (valid JSON, no errors)
- [ ] content.js (no console errors, tested)
- [ ] README.md (installation instructions)
- [ ] icons/icon16.png (exists, valid PNG)
- [ ] icons/icon48.png (exists, valid PNG)
- [ ] icons/icon128.png (exists, valid PNG)

**Testing Completed:**
- [ ] Works in Chrome (latest version)
- [ ] Works in Edge (latest version)
- [ ] Works in Firefox (latest version)
- [ ] Skips English ads correctly
- [ ] Skips Turkish ads correctly
- [ ] Handles non-skippable ads (does nothing)
- [ ] Multiple tabs work independently
- [ ] No console errors
- [ ] CPU usage <1% when idle
- [ ] Memory usage <5MB
- [ ] No network requests
- [ ] No data storage
- [ ] No permissions beyond YouTube domain

**Documentation:**
- [ ] README.md is clear and complete
- [ ] Installation instructions tested
- [ ] Troubleshooting section included
- [ ] Privacy policy stated (no data collection)

**Store Listing Preparation:**
- [ ] Extension name: "YouTube Ad Skipper"
- [ ] Short description: <132 characters
- [ ] Detailed description: Explains functionality
- [ ] Screenshots prepared (see below)
- [ ] Privacy policy statement ready

---

## Phase 10: Chrome Web Store Submission Prep

### Required Screenshots

**Take 5 screenshots (1280x800 or 640x400):**

1. **Screenshot 1: Before Skip**
   - YouTube video with ad playing
   - Skip button visible but not yet clicked
   - Caption: "Ad playing with skip button"

2. **Screenshot 2: After Skip**
   - Console showing: "✓ Ad skipped successfully!"
   - Caption: "Extension automatically clicks skip button"

3. **Screenshot 3: Extension Page**
   - chrome://extensions/ showing extension loaded
   - Caption: "Easy installation - just load unpacked"

4. **Screenshot 4: Multi-language**
   - YouTube in Turkish showing "Atla" button
   - Caption: "Supports multiple languages"

5. **Screenshot 5: Privacy**
   - Screenshot showing zero permissions
   - Caption: "Privacy-focused - no permissions needed"

### Store Listing Text

**Name:**
```
YouTube Ad Skipper
```

**Short Description (132 chars max):**
```
Automatically skips YouTube ads. Lightweight, privacy-focused. Supports English, Turkish, and more. No permissions needed.
```

**Detailed Description (750+ words):**
```
YouTube Ad Skipper - Automatically Skip YouTube Ads

Never watch YouTube ads again! This lightweight extension automatically
detects and clicks the "Skip Ad" button for you.

FEATURES:
✓ Automatic ad skipping - Set it and forget it
✓ Multi-language support - English, Turkish, Portuguese, Spanish
✓ Lightweight - Less than 5MB, minimal CPU usage
✓ Privacy-focused - No tracking, no data collection
✓ Zero permissions - Only needs YouTube domain access
✓ Works on all devices - Desktop and Android (Kiwi Browser)

HOW IT WORKS:
The extension monitors YouTube pages for skip buttons and automatically
clicks them when they appear. It uses the same skip button that YouTube
provides, so it's completely safe and undetectable.

PRIVACY:
This extension respects your privacy:
- No data collection or tracking
- No analytics or telemetry
- No network requests
- No permissions required (beyond YouTube domain)
- Open source - code is transparent and auditable

SUPPORTED LANGUAGES:
- English: "Skip Ad", "Skip Ads"
- Turkish: "Reklamı Atla", "Atla"
- Portuguese: "Pular anúncio"
- Spanish: "Saltar anuncio"
- And more via ARIA labels

INSTALLATION:
1. Install the extension
2. Go to YouTube
3. Ads are skipped automatically!

No configuration needed. Works immediately.

SUPPORT:
For issues or questions, visit our GitHub repository.

NOTE: Some ads are non-skippable (5-15 seconds). The extension cannot
skip these as YouTube doesn't provide a skip button. This is normal
YouTube behavior.

If you want to support content creators, consider YouTube Premium or
disabling this extension on channels you want to support.
```

**Category:**
```
Productivity
```

**Language:**
```
English (or your primary language)
```

**Privacy Policy URL:**
```
Link to privacy policy page or GitHub README section
```

**Simple Privacy Policy:**
```
This extension does not collect, store, or transmit any user data.
All processing happens locally in your browser.
No analytics, tracking, or telemetry is used.
The extension only accesses YouTube pages to detect and click skip buttons.
```

---

## What Google Reviews

### Google's Review Process (1-3 days):

**They Check:**
1. ✅ Manifest is valid
2. ✅ No malicious code
3. ✅ Permissions are justified
4. ✅ Description matches functionality
5. ✅ Icons are appropriate
6. ✅ Privacy policy is present
7. ✅ No copyright violations
8. ✅ Works as described

**Common Rejection Reasons:**
- ❌ Excessive permissions
- ❌ Misleading description
- ❌ Missing privacy policy
- ❌ Copyright issues (icons, name)
- ❌ Broken functionality
- ❌ Malicious code

**Your Extension Should Pass Because:**
- ✅ Minimal permissions (YouTube only)
- ✅ Clear, honest description
- ✅ Privacy policy included
- ✅ No copyright issues
- ✅ Tested functionality
- ✅ Clean, simple code

---

## Testing Timeline

**Total Testing Time: ~3 hours**

| Phase | Time | Focus |
|-------|------|-------|
| Phase 1: Basic | 15 min | Install and verify |
| Phase 2: Functional | 30 min | Core features |
| Phase 3: Edge Cases | 20 min | Unusual scenarios |
| Phase 4: Performance | 15 min | CPU, memory |
| Phase 5: Cross-Browser | 30 min | Chrome, Edge, Firefox |
| Phase 6: Security | 15 min | Privacy, permissions |
| Phase 7: Code Quality | 15 min | No errors |
| Phase 8: UX | 20 min | User experience |
| Phase 9: Checklist | 10 min | Final review |
| Phase 10: Store Prep | 20 min | Screenshots, text |

**Recommended Approach:**
- Day 1: Phases 1-4 (basic testing)
- Day 2: Phases 5-7 (comprehensive testing)
- Day 3: Phases 8-10 (polish and submission prep)

---

## Debug Mode for Testing

### Enable Detailed Logging

Edit `extension/content.js`:
```javascript
const CONFIG = {
  DEBUG: true,  // Change from false
  // ... rest of config
};
```

### What You'll See in Console:

**Without DEBUG:**
```
[YT Ad Skipper] Extension loaded and ready!
[YT Ad Skipper] ✓ Ad skipped successfully! (Total: 1)
```

**With DEBUG:**
```
[YT Ad Skipper] Extension loaded and ready!
[YT Ad Skipper] MutationObserver started
[YT Ad Skipper] Fallback polling started
[YT Ad Skipper] Skip button found with selector: button.ytp-ad-skip-button
[YT Ad Skipper] Skip button detected, attempting to skip...
[YT Ad Skipper] ✓ Ad skipped successfully! (Total: 1)
[YT Ad Skipper] Cooldown active (2s remaining)
```

### Testing Specific Selectors

In console:
```javascript
// Test each selector individually
const selectors = [
  'button.ytp-ad-skip-button',
  'button[aria-label*="Skip"]',
  'button[aria-label*="Atla"]'
];

selectors.forEach(sel => {
  const btn = document.querySelector(sel);
  console.log(sel, '→', btn ? 'FOUND' : 'not found');
});
```

---

## Post-Testing Actions

### If All Tests Pass:

1. **Disable DEBUG mode**
   ```javascript
   DEBUG: false  // In content.js
   ```

2. **Create ZIP file for submission**
   ```bash
   cd /home/baykal/youtube_ad_skipper
   zip -r youtube-ad-skipper.zip extension/
   ```

3. **Prepare screenshots** (1280x800 recommended)

4. **Write privacy policy** (can be simple, see above)

5. **Submit to Chrome Web Store**
   - Developer Dashboard: https://chrome.google.com/webstore/devconsole
   - One-time $5 fee
   - Upload .zip file
   - Fill in store listing
   - Submit for review

### If Some Tests Fail:

1. **Document failures** in detail
2. **Enable DEBUG mode** to see what's happening
3. **Fix issues** in content.js
4. **Re-test** failed scenarios
5. **Repeat** until all tests pass

---

## Emergency Testing (Quick Version)

**If you're short on time, minimum tests:**

1. ✅ Install extension (no errors)
2. ✅ Load YouTube (console shows "Extension loaded")
3. ✅ Skip one ad successfully
4. ✅ No console errors
5. ✅ CPU <1%, Memory <5MB
6. ✅ Works in incognito mode
7. ✅ Works in multiple tabs
8. ✅ Disable/enable works

**Time: 20 minutes**

This covers 80% of potential issues.

---

## Final Checklist Before Submission

**Technical:**
- [ ] Extension loads without errors
- [ ] Skips ads successfully
- [ ] No console errors in normal use
- [ ] Works in Chrome, Edge, Firefox
- [ ] CPU usage acceptable (<1%)
- [ ] Memory usage acceptable (<5MB)
- [ ] No network requests made
- [ ] No data storage used

**Content:**
- [ ] manifest.json is valid
- [ ] All icons present and valid
- [ ] README.md is complete
- [ ] Privacy policy written
- [ ] Screenshots captured

**Store Listing:**
- [ ] Name chosen: "YouTube Ad Skipper"
- [ ] Description written (132 chars)
- [ ] Detailed description written
- [ ] Screenshots prepared (5 images)
- [ ] Privacy policy URL ready
- [ ] Category selected: Productivity

**Legal:**
- [ ] No copyright violations
- [ ] Privacy policy compliant
- [ ] Terms of service understood
- [ ] No misleading claims

**Ready to Submit:**
- [ ] All tests passed
- [ ] ZIP file created
- [ ] Developer account created ($5)
- [ ] All materials prepared

---

## Summary

Your extension is **production-ready** if:

✅ All Phase 1-8 tests pass
✅ No console errors during normal use
✅ Works in Chrome, Edge, and Firefox
✅ Privacy checks pass (no tracking, no permissions)
✅ Performance is good (CPU <1%, Memory <5MB)

**Estimated review time:** 1-3 days for Chrome Web Store

**Success rate:** High (extension is simple, clean, non-intrusive)

**Next step:** Submit to https://chrome.google.com/webstore/devconsole

Good luck! 🚀
