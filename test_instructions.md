# How to Test the Ad Skipper

## The Problem
The ad skipper was detecting ads but not finding skip buttons because:
1. No skippable ads with "Skip Ad" button were showing
2. Non-skippable ads don't have skip buttons
3. Countdown wasn't finished (button not appeared yet)

## How to Test Properly

### Step 1: Start the Ad Skipper
```bash
cd ~/youtube_ad_skipper
export DISPLAY=:0
python3 ad_skipper.py --debug --interval 0.3 2>&1 | tee test_output.log &
```

### Step 2: Find a Skippable Ad
Via VNC (192.168.0.20):
1. Open YouTube
2. Search for long videos (10+ minutes)
3. Play videos - watch for ads
4. Wait for countdown: "Skip Ads in 5... 4... 3..."
5. When "Skip Ad" button appears, watch the console

### Step 3: What You Should See

When skip button appears:
```
⏳ Ad detected, searching for skip button with OCR...
✓ OCR match: 'Skip Ad' pattern:'skip ad' (confidence: 47%)
🖱 Clicking at (1650, 950)
✓ Ad skipped! (Total: 1)
📸 Debug screenshot: debug/screen_20260128_xxxxx.png
```

### Step 4: Check Debug Screenshots
```bash
ls -lt ~/youtube_ad_skipper/debug/ | head -5
```

Look for screenshots with a GREEN CIRCLE - that shows where it clicked.

## If Still Not Working

### Option 1: Manual OCR Test
While "Skip Ad" button is visible on screen:
```bash
export DISPLAY=:0
python3 test_ocr_live.py
```

This will show what text OCR detects. You should see "Skip" or "Ad" in the output.

### Option 2: Capture Template
The most reliable method:
```bash
./capture.sh
```

Wait for skip button to appear, then select it with mouse.
Template matching is more reliable than OCR.

### Option 3: Test with Known Ad
Some videos have more ads:
- Long videos (30+ min)
- Popular music videos
- Movie trailers

## Debugging Commands

Check if ad skipper is running:
```bash
ps aux | grep "python3 ad_skipper"
```

Stop ad skipper:
```bash
pkill -f "python3 ad_skipper"
```

View recent output:
```bash
tail -20 test_output.log
```

Count debug screenshots:
```bash
ls debug/ | wc -l
```

Find screenshots with skip buttons (have green circles):
```bash
# These would be the successful detections
ls -lh debug/*.png
```

## What Makes a Good Test

✅ DO:
- Use videos that show skippable ads (usually longer videos)
- Wait for countdown to finish
- Give it a few seconds after "Skip Ad" appears
- Check console output in real-time

❌ DON'T:
- Test with ad-free videos
- Expect it to skip non-skippable ads
- Stop before countdown finishes
- Run without debug mode first time

## Expected Behavior

**Non-skippable ad (5-15 seconds):**
- Yellow bar detected
- NO skip button will ever appear
- Ad plays to completion
- This is NORMAL

**Skippable ad:**
- Yellow bar detected
- Countdown: "Video will play after ad (5...)"
- Skip button appears
- Ad skipper should click it within 1-2 seconds
- Ad is skipped

## Current Status

The ad skipper IS working, but it needs:
✅ Ads are being detected
✅ Screenshots are being saved
❌ No "Skip Ad" button has appeared yet

Try playing videos that are known to have skippable ads!
