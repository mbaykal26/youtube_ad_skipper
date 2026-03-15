# Raspberry Pi 5 YouTube Streaming Optimization Notes
_Researched: 2026-02-23_

---

## Hardware Summary
- **Model:** Raspberry Pi 5 Model B Rev 1.0 (BCM2712, 8GB RAM)
- **GPU:** VideoCore VII (Mesa/Gallium3D via EGL)
- **HW Decoder:** rpi-hevc-dec on /dev/video19 — HEVC/H.265 only
- **No H.264 hardware decode** — physically removed from BCM2712 die
- **YouTube delivers VP9/AV1** — neither has HW decoder on Pi 5
- **Conclusion:** Software decode is unavoidable; CPU (quad Cortex-A76) handles 1080p60 fine
- **Compositor:** labwc (Wayland) — already the best choice (1.8% frame drops vs 49.9% on Wayfire)

---

## 1. Chromium Flags (~/.config/chromium-flags.conf)

### Current flags (already good):
```
--use-gl=egl
--enable-gpu-rasterization
--ignore-gpu-blocklist
--disable-dev-shm-usage
```

### Recommended final file:
```
--ozone-platform-hint=auto
--use-gl=egl
--enable-gpu-rasterization
--ignore-gpu-blocklist
--enable-zero-copy
--disable-dev-shm-usage
--enable-features=AcceleratedVideoDecodeLinuxGL,CanvasOopRasterization,VaapiIgnoreDriverChecks
```

### Key additions explained:
| Flag | Why |
|------|-----|
| --ozone-platform-hint=auto | MOST IMPORTANT - native Wayland client, eliminates Xwayland overhead |
| --enable-zero-copy | Zero-copy texture upload from decoded frames to GPU via DMA-BUF |
| AcceleratedVideoDecodeLinuxGL | Correct modern flag for Chromium 131+ |
| CanvasOopRasterization | Canvas 2D out-of-process, reduces YouTube player jank |
| VaapiIgnoreDriverChecks | Prevents VA-API check from disabling code paths |

### Flags to AVOID:
- --enable-features=Vulkan — breaks WebGL on Pi 5 Mesa driver
- --ozone-platform=wayland — use hint=auto instead (allows X11 fallback)
- V4L2StatelessVideoDecoder — not supported for YouTube codecs on Pi 5

---

## 2. /boot/firmware/config.txt Changes

### Add these lines:
```
core_freq_min=910
hevc_freq_min=910
arm_freq=2600
```

### Do NOT change:
- gpu_mem — irrelevant on Pi 5 (IOMMU-based, dynamic allocation)
- v3d_freq — default 960MHz is optimal
- force_turbo=1 — burns OTP warranty bit permanently

### Already correct (keep as-is):
- dtoverlay=vc4-kms-v3d
- max_framebuffers=2
- arm_boost=1

---

## 3. System-Level Optimizations

### CPU Governor:
```bash
echo performance | sudo tee /sys/devices/system/cpu/cpu*/cpufreq/scaling_governor
```
Note: With arm_freq_min=1500 already set, ondemand stays near max under video load anyway.

### VM/Kernel tuning (/etc/sysctl.d/99-raspi-perf.conf):
```
vm.swappiness=100
vm.vfs_cache_pressure=500
vm.dirty_background_ratio=1
vm.dirty_ratio=50
```
Apply with: sudo sysctl --system

### Zram swap (Trixie-native):
```bash
sudo apt install rpi-swap
```

---

## 4. Verify After Applying Chromium Changes

Visit chrome://gpu and confirm:
- Compositing: Hardware accelerated
- Canvas: Hardware accelerated
- Rasterization: Hardware accelerated (on all pages)
- WebGL: Hardware accelerated
- Video Decode: "Software only" — EXPECTED and NORMAL on Pi 5

Also: chrome://settings/system -> "Use graphics acceleration when available" = ON

---

## 5. Ad Skipper Fixes Applied

| Problem | Fix |
|---------|-----|
| No module cv2 | Installed all deps into venv at ~/projects/youtube_ad_skipper/venv/ |
| DISPLAY empty with sudo | Hardcoded :0 + XAUTHORITY in START_AD_SKIPPER.sh |
| XGetImage failed with mss | Replaced mss with grim (Wayland native screencap) |
| PrivateTmp blocking X socket | Set PrivateTmp=false in /etc/systemd/system/samba-server.service |
| Tesseract not found | pytesseract.pytesseract.tesseract_cmd = '/usr/bin/tesseract' |
| Wrong script path | Fixed to /home/baykal/projects/youtube_ad_skipper/ |

Status: Working -- confirmed "Ad skipped! Total: 1" with 93% OCR confidence

---

## 6. VSCode Remote SSH Fix

C:\Users\Murat\.ssh\config -- changed User pi -> User baykal for 192.168.0.23

