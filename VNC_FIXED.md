# VNC Connection - FIXED! ✅

## What Was Fixed

**Problem:** Grey screen in VNC
**Cause:** Wrong VNC server running (WayVNC for Wayland, but system uses X11)

**Solution Applied:**
1. ✅ Stopped WayVNC (Wayland VNC server)
2. ✅ Disabled WayVNC from auto-starting
3. ✅ Enabled RealVNC Server (X11 compatible)
4. ✅ Started RealVNC Server

## RealVNC Server Status

- **Status:** Running ✅
- **Port:** 5900
- **IP Address:** 192.168.0.20
- **Display:** :0 (1920x1080)

## How to Connect

### Connect with RealVNC Viewer

1. **Download RealVNC Viewer** (if you don't have it):
   - https://www.realvnc.com/en/connect/download/viewer/

2. **Connect to your Pi:**
   - Address: `192.168.0.20:5900`
   - Or simply: `192.168.0.20`

3. **Authentication:**
   - Username: `baykal`
   - Password: Your Pi user password

### First Connection

When you first connect, you might see a warning about the connection not being encrypted. This is normal for local network connections. Click "Continue" or "Connect anyway".

## Testing VNC Now

Try connecting now with a VNC client to:
```
192.168.0.20
```

You should now see the actual desktop instead of a grey screen!

## About HDMI Output

**HDMI Status:**
- HDMI-1 is detected as "connected" by the system
- Resolution: 1920x1080 @ 60Hz
- **However:** If your TV shows no signal, this could be:
  1. TV is off or on wrong input
  2. HDMI cable not fully plugged in
  3. TV doesn't support auto-detect
  4. Need to force HDMI output in config

### To Force HDMI Output (if needed)

If your TV shows "No Signal", try this:

```bash
sudo nano /boot/firmware/config.txt
```

Add these lines at the end:
```
# Force HDMI output
hdmi_force_hotplug=1
hdmi_drive=2
hdmi_group=1
hdmi_mode=16
```

Save and reboot:
```bash
sudo reboot
```

**What these do:**
- `hdmi_force_hotplug=1` - Force HDMI signal even if TV not detected
- `hdmi_drive=2` - Use HDMI sound mode (with audio)
- `hdmi_group=1` - CEA (Consumer Electronics) mode
- `hdmi_mode=16` - 1080p @ 60Hz

## Using the Ad Skipper via VNC

Now that VNC works, you can:

1. **Connect via VNC** to `192.168.0.20`
2. **Open a terminal** in the VNC session
3. **Open Chromium browser** on the VNC desktop
4. **Go to YouTube**
5. **In your SSH session**, run:
   ```bash
   cd ~/youtube_ad_skipper
   ./capture.sh
   ```
6. The capture window will appear on your VNC screen
7. Select the "Skip Ad" button when an ad appears
8. Then run the ad skipper:
   ```bash
   ./run.sh
   ```

## Alternative: Use HDMI Output

If you get HDMI output working on your TV:
1. YouTube plays on the TV
2. You SSH into the Pi
3. Run `./run.sh` via SSH
4. The ad skipper monitors and clicks on the TV display

## Troubleshooting

### VNC Still Shows Grey Screen

Wait 30 seconds and reconnect. If still grey:
```bash
sudo systemctl restart lightdm
```

Then reconnect to VNC.

### Can't Connect to VNC

Check if RealVNC is running:
```bash
sudo systemctl status vncserver-x11-serviced
```

Check if port 5900 is open:
```bash
sudo netstat -tlnp | grep 5900
```

Restart RealVNC if needed:
```bash
sudo systemctl restart vncserver-x11-serviced
```

### Need to Set VNC Password

If VNC asks for authentication and you don't know the password:
```bash
sudo vncpasswd -service
```

Enter a password when prompted.

## Current System Status

- ✅ RealVNC Server running on port 5900
- ✅ X11 desktop on display :0 (1920x1080)
- ✅ WayVNC stopped and disabled
- ✅ All ad skipper dependencies installed
- ⚠️ Need to capture template images (use `./capture.sh`)

## Next Steps

1. **Test VNC connection** → Connect to 192.168.0.20
2. **Capture templates** → Run `./capture.sh` after opening YouTube
3. **Test ad skipper** → Run `./run.sh --debug`
4. **Use normally** → Run `./run.sh`

## Quick Commands Reference

Test VNC is running:
```bash
sudo systemctl status vncserver-x11-serviced
```

Restart VNC:
```bash
sudo systemctl restart vncserver-x11-serviced
```

Check IP address:
```bash
hostname -I
```

Your IP: **192.168.0.20**
Your VNC: **192.168.0.20:5900**
