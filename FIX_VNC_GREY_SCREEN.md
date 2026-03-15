# Fix VNC Grey Screen Issue

## Problem
When connecting via VNC, you see a grey screen instead of the desktop.

## Cause
This is typically caused by Wayland VNC (wayvnc) not properly sharing the desktop session.

## Solutions

### Solution 1: Use RealVNC Server (Recommended for Raspberry Pi)

1. Enable RealVNC Server:
```bash
sudo raspi-config
# Navigate to: Interface Options -> VNC -> Enable
```

2. Or enable via systemctl:
```bash
sudo systemctl enable vncserver-x11-serviced.service
sudo systemctl start vncserver-x11-serviced.service
```

3. Stop Wayland VNC if it's interfering:
```bash
sudo systemctl stop wayvnc.service
sudo systemctl disable wayvnc.service
```

4. Restart display manager:
```bash
sudo systemctl restart lightdm
```

### Solution 2: Connect to the Existing Display via SSH with X11 Forwarding

If you just want to run the ad skipper without VNC:

1. SSH into your Pi
2. Set the display environment:
```bash
export DISPLAY=:0
```

3. Run the ad skipper:
```bash
cd ~/youtube_ad_skipper
./run.sh
```

### Solution 3: Use the Physical Display

Connect a monitor directly to the Raspberry Pi's HDMI port and use it from there. This is actually the most reliable way for running the ad skipper since it needs to interact with the actual YouTube playback.

## Testing VNC Connection

After applying a fix, test by connecting via VNC. You should see:
- Desktop wallpaper
- Taskbar at the top
- Application windows if any are open

## For Ad Skipper Usage

The ad skipper works best when:
1. YouTube is playing on the HDMI-connected display (TV or monitor)
2. The script runs on the same Pi via SSH with `DISPLAY=:0` set
3. You don't need VNC - just SSH access is enough

This is because the ad skipper needs to:
- Capture the screen where YouTube is playing
- Move the mouse and click on that display
- VNC adds an extra layer that isn't necessary
