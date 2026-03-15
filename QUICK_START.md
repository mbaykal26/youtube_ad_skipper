# YouTube Ad Skipper - Quick Start Guide

## ✅ Installation Complete!

All dependencies are now installed and tested:
- ✓ Tesseract OCR 5.5.0 (English + Turkish)
- ✓ Python packages (OpenCV, PyAutoGUI, MSS, etc.)
- ✓ Screen capture working (1920x1080 detected)
- ✓ Display environment configured

## 🎯 Next Steps

### Step 1: Capture Template Images (REQUIRED)

You need at least one template image of the "Skip Ad" button. Here's how:

**Option A: Using the provided script (easier)**
```bash
cd ~/youtube_ad_skipper
./capture.sh
```

**Option B: Manual method**
```bash
cd ~/youtube_ad_skipper
export DISPLAY=:0
python3 capture_template.py
```

**Instructions:**
1. Open YouTube in a web browser (Chromium recommended)
2. Wait for an ad to appear with a visible "Skip Ad" or "Reklamı Atla" button
3. Run the capture script
4. Click and drag to select just the button area
5. Press ENTER to save
6. Name it something like "skip_ad_english" or "skip_ad_turkish"

**Pro Tip:** Capture multiple templates:
- Different languages (English, Turkish)
- Different times of day (button appearance might vary)
- After any YouTube UI changes

### Step 2: Test the Ad Skipper

**Option A: Using the helper script (easier)**
```bash
cd ~/youtube_ad_skipper
./run.sh --debug
```

**Option B: Manual method**
```bash
cd ~/youtube_ad_skipper
export DISPLAY=:0
python3 ad_skipper.py --debug
```

The `--debug` flag saves screenshots so you can verify detection is working.

### Step 3: Normal Operation

Once you've verified it works, run it normally:

```bash
cd ~/youtube_ad_skipper
./run.sh
```

Or with custom settings:
```bash
./run.sh --interval 0.3 --threshold 0.75
```

## 🔧 Command Options

```bash
./run.sh --help                    # Show all options
./run.sh --debug                   # Save debug screenshots
./run.sh --interval 0.3            # Check every 0.3 seconds (faster)
./run.sh --threshold 0.8           # Stricter matching (fewer false positives)
```

## 📁 Useful Scripts Created

| Script | Purpose |
|--------|---------|
| `run.sh` | Run ad skipper (sets DISPLAY automatically) |
| `capture.sh` | Capture template images (sets DISPLAY automatically) |
| `test_setup.py` | Verify installation and configuration |

## 🐛 Troubleshooting

### Test Your Setup
```bash
export DISPLAY=:0
python3 test_setup.py
```

This will verify:
- Display environment
- Python packages
- Tesseract OCR
- Templates
- Screen capture

### VNC Grey Screen Issue

If you're seeing a grey screen in VNC, see [FIX_VNC_GREY_SCREEN.md](FIX_VNC_GREY_SCREEN.md)

**However:** You don't actually need VNC to work! The ad skipper runs best when:
1. YouTube plays on the physical display (HDMI to TV/monitor)
2. You SSH into the Pi and run `./run.sh`
3. The script captures from display :0 and clicks there

### "No templates found" Error

This means you haven't captured any template images yet. Run `./capture.sh` first.

### Template Not Matching

Try:
1. Lower the threshold: `./run.sh --threshold 0.6`
2. Capture a new template at the same screen resolution/zoom level
3. Enable debug mode to see what's being detected: `./run.sh --debug`

### Check Debug Screenshots

When running with `--debug`, screenshots are saved to:
```bash
ls -la debug/
```

Look at these to see what the script is seeing.

## 🚀 Running Automatically on Startup

To run the ad skipper automatically when your Pi boots:

```bash
mkdir -p ~/.config/autostart
cat > ~/.config/autostart/youtube-adskipper.desktop << 'EOF'
[Desktop Entry]
Type=Application
Name=YouTube Ad Skipper
Exec=/home/baykal/youtube_ad_skipper/run.sh
Hidden=false
NoDisplay=false
X-GNOME-Autostart-enabled=true
EOF
```

## 📊 Current Status

Run this anytime to check status:
```bash
export DISPLAY=:0
python3 test_setup.py
```

## 🎬 Typical Usage Flow

1. **Morning:** Turn on TV/monitor connected to Pi
2. **SSH in:** `ssh baykal@raspberrypi.local`
3. **Start skipper:** `cd ~/youtube_ad_skipper && ./run.sh`
4. **Open YouTube:** Play videos
5. **Ads skip automatically!** 🎉
6. **Stop when done:** Press Ctrl+C

## 📝 Notes

- The script checks for ads every 0.5 seconds by default
- Uses template matching first (fast), falls back to OCR (slower but more flexible)
- When a skip button is found, it waits 3 seconds after clicking (cooldown)
- Press Ctrl+C to stop anytime
- Move mouse to top-left corner for emergency stop (PyAutoGUI failsafe)

## 🎯 What's Missing Right Now

⚠️ **You need to capture at least one template image before the ad skipper will work!**

Run: `./capture.sh` as your next step.
