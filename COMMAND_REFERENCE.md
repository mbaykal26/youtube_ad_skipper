# YouTube Ad Skipper - Complete Command Reference

This document contains all commands used during setup, debugging, testing, and monitoring the YouTube ad skipper.

## Table of Contents
1. [System Installation](#system-installation)
2. [VNC Configuration](#vnc-configuration)
3. [Display & Resolution](#display--resolution)
4. [Testing Setup](#testing-setup)
5. [Running Ad Skipper](#running-ad-skipper)
6. [Monitoring & Debugging](#monitoring--debugging)
7. [Process Management](#process-management)
8. [Screen Capture & Analysis](#screen-capture--analysis)
9. [OCR Testing](#ocr-testing)
10. [File Management](#file-management)
11. [Troubleshooting](#troubleshooting)

---

## System Installation

### Install Tesseract OCR and Dependencies
```bash
# Update package list
sudo apt update

# Install Tesseract OCR with language packs
sudo apt install -y tesseract-ocr tesseract-ocr-eng tesseract-ocr-tur python3-tk scrot xdotool

# Verify Tesseract installation
tesseract --version

# List installed language packs
tesseract --list-langs
```

### Install Python Dependencies
```bash
# Install from requirements file
pip install -r requirements.txt --break-system-packages

# Or install individually
pip install opencv-python numpy pyautogui pytesseract Pillow mss --break-system-packages

# Test Python packages
export DISPLAY=:0
python3 -c "import cv2, numpy, pyautogui, pytesseract, PIL, mss; print('All packages installed')"
```

---

## VNC Configuration

### Fix VNC Grey Screen Issue
```bash
# Stop WayVNC (Wayland VNC - incompatible with X11)
sudo systemctl stop wayvnc.service wayvnc-control.service

# Disable WayVNC from auto-start
sudo systemctl disable wayvnc.service wayvnc-control.service

# Enable RealVNC Server (X11 compatible)
sudo systemctl enable vncserver-x11-serviced.service

# Start RealVNC Server
sudo systemctl start vncserver-x11-serviced.service

# Check RealVNC status
sudo systemctl status vncserver-x11-serviced.service

# Check VNC listening ports
sudo ss -tlnp | grep vnc
```

### VNC Connection Info
```bash
# Get Raspberry Pi IP address
hostname -I

# Connection address: 192.168.0.20:5900 or just 192.168.0.20
```

---

## Display & Resolution

### Check Display Configuration
```bash
# Set display environment variable
export DISPLAY=:0

# Check connected displays
xrandr --query

# Check detailed display info
xrandr --verbose | grep -A5 "HDMI-1"

# Check active sessions
who

# Check display servers running
ps aux | grep -E "X|vnc" | grep -v grep
```

### Force HDMI Output (if TV shows no signal)
```bash
# Use the provided script
cd ~/youtube_ad_skipper
./force_hdmi.sh

# Or manually edit config
sudo nano /boot/firmware/config.txt
# Add these lines:
# hdmi_force_hotplug=1
# hdmi_drive=2
# hdmi_group=1
# hdmi_mode=16

# Then reboot
sudo reboot
```

---

## Testing Setup

### Test Complete Setup
```bash
# Run comprehensive setup test
export DISPLAY=:0
python3 test_setup.py
```

### Check Each Component
```bash
# Test screen capture
export DISPLAY=:0
python3 -c "
import mss
with mss.mss() as sct:
    monitor = sct.monitors[1]
    print(f'Monitor: {monitor}')
"

# Test PyAutoGUI
export DISPLAY=:0
python3 -c "
import pyautogui
size = pyautogui.size()
print(f'Screen: {size.width}x{size.height}')
"

# Test Tesseract OCR
tesseract --version
```

---

## Running Ad Skipper

### Basic Operations
```bash
# Navigate to project directory
cd ~/youtube_ad_skipper

# Run with helper script (sets DISPLAY automatically)
./run.sh

# Run with debug mode (saves screenshots)
./run.sh --debug

# Run with custom settings
./run.sh --debug --interval 0.3 --threshold 0.75

# Run directly with Python
export DISPLAY=:0
python3 ad_skipper.py --debug --interval 0.5
```

### Background Operation
```bash
# Run in background with output logging
export DISPLAY=:0
nohup python3 ad_skipper.py --debug --interval 0.3 > test_output.log 2>&1 &

# Get the process ID
echo $!

# Or use screen session
screen -S adskipper
python3 ad_skipper.py --debug
# Press Ctrl+A then D to detach
# Reconnect with: screen -r adskipper
```

### Capture Template Images
```bash
# Use helper script
./capture.sh

# Or run directly
export DISPLAY=:0
python3 capture_template.py
```

---

## Monitoring & Debugging

### Check Ad Skipper Status
```bash
# Check if running
ps aux | grep "python3 ad_skipper" | grep -v grep

# View live output
tail -f ~/youtube_ad_skipper/test_output.log

# View last N lines of output
tail -20 ~/youtube_ad_skipper/test_output.log
tail -50 ~/youtube_ad_skipper/test_output.log

# Check debug screenshots
ls -lt ~/youtube_ad_skipper/debug/ | head -10

# Count debug screenshots
ls ~/youtube_ad_skipper/debug/*.png | wc -l

# View file sizes
ls -lh ~/youtube_ad_skipper/debug/
```

### Monitor System Resources
```bash
# Check CPU/memory usage
top -p $(pgrep -f "python3 ad_skipper")

# Or use htop
htop -p $(pgrep -f "python3 ad_skipper")

# Check process details
ps aux | grep python3 | grep ad_skipper
```

---

## Process Management

### Stop Ad Skipper
```bash
# Stop by name
pkill -f "python3 ad_skipper"

# Kill specific PID
kill <PID>

# Force kill if needed
kill -9 <PID>

# Kill all Python processes (use with caution!)
pkill python3
```

### Restart Ad Skipper
```bash
# Stop and restart
pkill -f "python3 ad_skipper" && sleep 1
cd ~/youtube_ad_skipper
./run.sh --debug
```

---

## Screen Capture & Analysis

### Manual Screen Capture
```bash
# Capture current screen
export DISPLAY=:0
python3 << 'EOF'
import mss
import cv2
import numpy as np
import time

timestamp = time.strftime('%Y%m%d_%H%M%S')
output = f'/home/baykal/youtube_ad_skipper/capture_{timestamp}.png'

with mss.mss() as sct:
    monitor = sct.monitors[1]
    screenshot = sct.grab(monitor)
    img = np.array(screenshot)
    img_bgr = cv2.cvtColor(img, cv2.COLOR_BGRA2BGR)
    cv2.imwrite(output, img_bgr)
    print(f"Screenshot saved: {output}")
EOF
```

### Analyze Yellow Detection
```bash
# Check for yellow progress bar
export DISPLAY=:0
python3 << 'EOF'
import mss
import cv2
import numpy as np

with mss.mss() as sct:
    monitor = sct.monitors[1]
    screenshot = sct.grab(monitor)
    img = np.array(screenshot)
    img_bgr = cv2.cvtColor(img, cv2.COLOR_BGRA2BGR)

    height, width = img_bgr.shape[:2]
    bottom_strip = img_bgr[height-30:, :]
    hsv = cv2.cvtColor(bottom_strip, cv2.COLOR_BGR2HSV)

    lower_yellow = np.array([20, 120, 120])
    upper_yellow = np.array([35, 255, 255])
    mask = cv2.inRange(hsv, lower_yellow, upper_yellow)
    yellow_pixels = cv2.countNonZero(mask)

    print(f"Yellow pixels at bottom: {yellow_pixels}")

    if yellow_pixels > 100:
        yellow_rows = np.sum(mask > 0, axis=1)
        max_yellow_in_row = np.max(yellow_rows)
        percent = (max_yellow_in_row / width) * 100
        print(f"Yellow span: {percent:.1f}% of width")
        if percent > 30:
            print("✓ Ad detected!")
        else:
            print("✗ Not an ad (yellow not spanning)")
    else:
        print("✗ No ad detected")
EOF
```

---

## OCR Testing

### Live OCR Test
```bash
# Run live OCR detection test
export DISPLAY=:0
python3 test_ocr_live.py

# Press Ctrl+C to stop
```

### Manual OCR on Current Screen
```bash
# Test OCR on bottom-right area
export DISPLAY=:0
python3 << 'EOF'
import mss
import cv2
import numpy as np
import pytesseract

with mss.mss() as sct:
    monitor = sct.monitors[1]
    screenshot = sct.grab(monitor)
    img = np.array(screenshot)
    img_bgr = cv2.cvtColor(img, cv2.COLOR_BGRA2BGR)

    height, width = img_bgr.shape[:2]
    roi = img_bgr[int(height*0.6):, int(width*0.6):]
    rgb = cv2.cvtColor(roi, cv2.COLOR_BGR2RGB)

    data = pytesseract.image_to_data(rgb, output_type=pytesseract.Output.DICT)

    print("Detected text in bottom-right:")
    for i, text in enumerate(data['text']):
        if text and len(text.strip()) > 0:
            conf = int(data['conf'][i]) if data['conf'][i] != '-1' else 0
            print(f"  '{text.strip()}' (confidence: {conf}%)")
EOF
```

### Test OCR on Saved Screenshot
```bash
# Analyze specific screenshot
export DISPLAY=:0
python3 << 'EOF'
import cv2
import pytesseract

img = cv2.imread('/home/baykal/youtube_ad_skipper/debug/screen_20260128_200112.png')
height, width = img.shape[:2]
roi = img[int(height*0.6):, int(width*0.6):]
rgb = cv2.cvtColor(roi, cv2.COLOR_BGR2RGB)

data = pytesseract.image_to_data(rgb, output_type=pytesseract.Output.DICT)

print("All detected text:")
for i, text in enumerate(data['text']):
    if text:
        conf = int(data['conf'][i]) if data['conf'][i] != '-1' else 0
        print(f"  '{text}' (conf: {conf}%)")
EOF
```

---

## File Management

### Directory Structure
```bash
# List all files
ls -lah ~/youtube_ad_skipper/

# Show main scripts
ls -lh ~/youtube_ad_skipper/*.py

# Show helper scripts
ls -lh ~/youtube_ad_skipper/*.sh

# Show documentation
ls -lh ~/youtube_ad_skipper/*.md
```

### Check Templates
```bash
# List template images
ls -la ~/youtube_ad_skipper/templates/

# Count templates
ls ~/youtube_ad_skipper/templates/*.png 2>/dev/null | wc -l
```

### Clean Debug Screenshots
```bash
# Remove old debug screenshots
rm ~/youtube_ad_skipper/debug/*.png

# Keep only recent 10 screenshots
cd ~/youtube_ad_skipper/debug/
ls -t *.png | tail -n +11 | xargs rm -f
```

### Backup Configuration
```bash
# Backup ad_skipper.py
cp ~/youtube_ad_skipper/ad_skipper.py ~/youtube_ad_skipper/ad_skipper.py.backup

# Create full backup
tar -czf ~/youtube_ad_skipper_backup_$(date +%Y%m%d).tar.gz ~/youtube_ad_skipper/
```

---

## Troubleshooting

### Restart Display Manager
```bash
# If display issues occur
sudo systemctl restart lightdm
```

### Check Display Permissions
```bash
# Check DISPLAY variable
echo $DISPLAY

# Set DISPLAY if needed
export DISPLAY=:0

# Check X authority
echo $XAUTHORITY
```

### Video Control
```bash
# Unpause/play video
export DISPLAY=:0
python3 -c "import pyautogui; pyautogui.press('space')"

# Fullscreen toggle
export DISPLAY=:0
python3 -c "import pyautogui; pyautogui.press('f')"
```

### Check Logs
```bash
# Check system logs for errors
journalctl -xe | grep -i vnc
journalctl -xe | grep -i display

# Check Python errors
tail -100 ~/youtube_ad_skipper/test_output.log | grep -i error
tail -100 ~/youtube_ad_skipper/test_output.log | grep -i traceback
```

### Network Connectivity
```bash
# Check IP address
hostname -I
ip addr show

# Test VNC port
nc -zv localhost 5900

# Check listening ports
sudo netstat -tlnp | grep :5900
```

### Permissions Issues
```bash
# Make scripts executable
chmod +x ~/youtube_ad_skipper/*.sh
chmod +x ~/youtube_ad_skipper/*.py

# Fix ownership if needed
sudo chown -R baykal:baykal ~/youtube_ad_skipper/
```

---

## Quick Reference Commands

### Most Common Commands
```bash
# Start ad skipper
cd ~/youtube_ad_skipper && ./run.sh --debug

# Stop ad skipper
pkill -f "python3 ad_skipper"

# Monitor output
tail -f test_output.log

# Check if running
ps aux | grep "python3 ad_skipper" | grep -v grep

# Capture template
./capture.sh

# Test setup
python3 test_setup.py

# Get IP address
hostname -I

# Check debug screenshots
ls -lt debug/ | head -5
```

### Emergency Commands
```bash
# Kill all Python processes (CAUTION!)
pkill python3

# Restart VNC
sudo systemctl restart vncserver-x11-serviced

# Restart display manager
sudo systemctl restart lightdm

# Force kill hanging process
kill -9 $(pgrep -f "python3 ad_skipper")

# Clear all debug screenshots
rm -f ~/youtube_ad_skipper/debug/*.png
```

---

## Command Aliases (Optional)

Add these to `~/.bashrc` for convenience:

```bash
# Ad skipper aliases
alias adskip-start='cd ~/youtube_ad_skipper && ./run.sh --debug'
alias adskip-stop='pkill -f "python3 ad_skipper"'
alias adskip-status='ps aux | grep "python3 ad_skipper" | grep -v grep'
alias adskip-log='tail -f ~/youtube_ad_skipper/test_output.log'
alias adskip-debug='ls -lt ~/youtube_ad_skipper/debug/ | head -5'
alias adskip-capture='cd ~/youtube_ad_skipper && ./capture.sh'
alias adskip-test='cd ~/youtube_ad_skipper && python3 test_setup.py'

# Display shortcut
alias setdisplay='export DISPLAY=:0'

# VNC shortcuts
alias vnc-status='sudo systemctl status vncserver-x11-serviced'
alias vnc-restart='sudo systemctl restart vncserver-x11-serviced'
alias vnc-ip='hostname -I'
```

After adding, reload bashrc:
```bash
source ~/.bashrc
```

---

## Environment Variables

### Required Environment Variables
```bash
# Display (required for GUI applications)
export DISPLAY=:0

# Optional: X authority (usually auto-set)
export XAUTHORITY=/var/run/lightdm/root/:0
```

### Make Permanent (Optional)
Add to `~/.bashrc`:
```bash
echo 'export DISPLAY=:0' >> ~/.bashrc
source ~/.bashrc
```

---

## Testing Checklist

### Pre-flight Check
```bash
# 1. Verify Tesseract
tesseract --version

# 2. Check Python packages
export DISPLAY=:0
python3 test_setup.py

# 3. Check VNC connection
sudo systemctl status vncserver-x11-serviced

# 4. Check templates exist
ls ~/youtube_ad_skipper/templates/*.png

# 5. Test screen capture
export DISPLAY=:0
python3 -c "import mss; print('Screen capture OK')"

# 6. Test PyAutoGUI
export DISPLAY=:0
python3 -c "import pyautogui; print(f'Screen: {pyautogui.size()}')"
```

### Post-start Verification
```bash
# 1. Verify process running
ps aux | grep "python3 ad_skipper" | grep -v grep

# 2. Check output log exists
ls -lh test_output.log

# 3. Monitor for 30 seconds
timeout 30 tail -f test_output.log

# 4. Check debug folder
ls debug/ | wc -l
```

---

## Advanced Debugging

### Enable Verbose Logging
Edit `ad_skipper.py` and add more print statements, or run with Python verbose mode:
```bash
python3 -v ad_skipper.py --debug 2>&1 | tee verbose_output.log
```

### Profile Performance
```bash
# Check CPU usage
watch -n 1 'ps aux | grep python3 | grep ad_skipper'

# Memory usage over time
while true; do
    ps aux | grep "python3 ad_skipper" | grep -v grep | awk '{print $6}'
    sleep 5
done
```

### Network Debugging
```bash
# If using remote connections
tcpdump -i any port 5900 -w vnc_capture.pcap

# Check firewall
sudo iptables -L -n | grep 5900
```

---

## Maintenance

### Regular Maintenance
```bash
# Clean old debug screenshots (keep last 50)
cd ~/youtube_ad_skipper/debug/
ls -t *.png | tail -n +51 | xargs rm -f

# Check disk usage
du -sh ~/youtube_ad_skipper/debug/

# Update system packages
sudo apt update && sudo apt upgrade

# Update Python packages
pip list --outdated
pip install --upgrade opencv-python numpy pyautogui pytesseract Pillow mss --break-system-packages
```

### Backup Strategy
```bash
# Daily backup (add to cron)
tar -czf ~/backups/adskipper_$(date +%Y%m%d).tar.gz \
    ~/youtube_ad_skipper/*.py \
    ~/youtube_ad_skipper/*.sh \
    ~/youtube_ad_skipper/templates/ \
    ~/youtube_ad_skipper/*.md

# Keep only last 7 days
find ~/backups/ -name "adskipper_*.tar.gz" -mtime +7 -delete
```

---

## Performance Tuning

### Optimize Check Interval
```bash
# Faster detection (more CPU)
./run.sh --interval 0.2

# Balanced (recommended)
./run.sh --interval 0.3

# Battery saving (slower detection)
./run.sh --interval 1.0
```

### Adjust Detection Thresholds
```bash
# Stricter matching (fewer false positives)
./run.sh --threshold 0.8

# More lenient (catches more, may have false positives)
./run.sh --threshold 0.6
```

---

## Integration Scripts

### Autostart on Boot
```bash
# Create systemd service
sudo tee /etc/systemd/system/youtube-adskipper.service << 'EOF'
[Unit]
Description=YouTube Ad Skipper
After=network.target lightdm.service

[Service]
Type=simple
User=baykal
Environment="DISPLAY=:0"
WorkingDirectory=/home/baykal/youtube_ad_skipper
ExecStart=/usr/bin/python3 /home/baykal/youtube_ad_skipper/ad_skipper.py --interval 0.5
Restart=always
RestartSec=10

[Install]
WantedBy=multi-user.target
EOF

# Enable and start
sudo systemctl enable youtube-adskipper.service
sudo systemctl start youtube-adskipper.service

# Check status
sudo systemctl status youtube-adskipper.service
```

### Cron Job (Alternative)
```bash
# Add to crontab
crontab -e

# Add this line:
@reboot sleep 30 && DISPLAY=:0 /home/baykal/youtube_ad_skipper/run.sh > /tmp/adskipper.log 2>&1
```

---

## Documentation Files

All documentation files in the project:

```bash
# View all documentation
ls ~/youtube_ad_skipper/*.md

# Main documentation files:
# - README.md                 - Original project documentation
# - QUICK_START.md           - Quick start guide
# - COMPLETE_SUMMARY.md      - Complete setup summary
# - IMPROVEMENTS.md          - List of improvements made
# - VNC_FIXED.md            - VNC configuration details
# - FIX_VNC_GREY_SCREEN.md  - VNC troubleshooting
# - FINAL_STATUS.md         - Technical status details
# - test_instructions.md    - Testing instructions
# - COMMAND_REFERENCE.md    - This file
```

---

## Support & Resources

### Get Help
```bash
# Check documentation
cat ~/youtube_ad_skipper/QUICK_START.md
cat ~/youtube_ad_skipper/COMPLETE_SUMMARY.md

# Test setup
python3 ~/youtube_ad_skipper/test_setup.py

# Run OCR test
python3 ~/youtube_ad_skipper/test_ocr_live.py
```

### Useful Links
- RealVNC Viewer: https://www.realvnc.com/en/connect/download/viewer/
- Tesseract OCR: https://github.com/tesseract-ocr/tesseract
- PyAutoGUI Docs: https://pyautogui.readthedocs.io/

---

## Version History

- **v1.0** - Initial setup with basic OCR detection
- **v1.1** - Fixed VNC grey screen issue (WayVNC → RealVNC)
- **v1.2** - Enhanced OCR detection (3 search regions, preprocessing)
- **v1.3** - Fixed false positive detection from yellow video content
- **v1.4** - Fixed false clicks on subtitles (only search when ad detected)
- **v1.5** - Added crash protection and edge detection

---

*Last Updated: January 28, 2026*
*Location: /home/baykal/youtube_ad_skipper/COMMAND_REFERENCE.md*
