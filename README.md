# YouTube Ad Skipper for Raspberry Pi 5

Automatically detects and clicks the "Skip Ad" button on YouTube using OpenCV template matching and OCR fallback.

## Features

- **Template Matching**: Fast detection using pre-captured button images
- **OCR Fallback**: Tesseract OCR detects "Skip Ad" / "Reklamı Atla" text
- **Ad Detection**: Identifies yellow progress bar indicating ad is playing
- **Low Resource**: Designed for Raspberry Pi 5, minimal CPU usage
- **Debug Mode**: Save screenshots for troubleshooting

## Requirements

- Raspberry Pi 5 (8GB recommended)
- Raspberry Pi OS with desktop
- Python 3.9+
- Display connected (HDMI to TV)

## Installation

### 1. Install system dependencies

```bash
sudo apt update
sudo apt install -y python3-pip python3-opencv tesseract-ocr tesseract-ocr-tur \
    python3-tk scrot xdotool
```

### 2. Clone or copy project

```bash
# If you have the files, copy to:
mkdir -p ~/youtube_ad_skipper
cd ~/youtube_ad_skipper
```

### 3. Install Python dependencies

```bash
pip install -r requirements.txt --break-system-packages
```

Or install individually:

```bash
pip install opencv-python numpy pyautogui pytesseract Pillow mss --break-system-packages
```

## Setup

### Step 1: Capture Template Images

Before using the ad skipper, you need to capture images of the "Skip Ad" button:

```bash
cd ~/youtube_ad_skipper
python3 capture_template.py
```

1. Open YouTube in Chromium
2. Wait for an ad with "Skip Ad" button visible
3. Run the capture tool
4. Select the button region with your mouse
5. Save with a descriptive name (e.g., `skip_ad_english`)

**Tip**: Capture multiple templates:
- English button: "Skip Ad"
- Turkish button: "Reklamı Atla"  
- Different button sizes/styles

### Step 2: Test Detection

Run with debug mode to verify detection:

```bash
python3 ad_skipper.py --debug
```

Check the `debug/` folder for screenshots showing detected buttons.

## Usage

### Basic Usage

```bash
cd ~/youtube_ad_skipper
python3 ad_skipper.py
```

### Command Line Options

```bash
# Enable debug mode (save screenshots)
python3 ad_skipper.py --debug

# Faster checking (0.3 second intervals)
python3 ad_skipper.py --interval 0.3

# Stricter matching (fewer false positives)
python3 ad_skipper.py --threshold 0.8

# Combined
python3 ad_skipper.py --debug --interval 0.3 --threshold 0.75
```

### Stop the Script

- Press `Ctrl+C` in terminal
- Or move mouse to top-left corner (PyAutoGUI failsafe)

## Running in Background

### Option 1: Screen Session

```bash
screen -S adskipper
python3 ad_skipper.py
# Press Ctrl+A then D to detach
# Reconnect with: screen -r adskipper
```

### Option 2: Desktop Autostart

Create autostart entry:

```bash
mkdir -p ~/.config/autostart
cat > ~/.config/autostart/youtube-adskipper.desktop << EOF
[Desktop Entry]
Type=Application
Name=YouTube Ad Skipper
Exec=/usr/bin/python3 /home/$USER/youtube_ad_skipper/ad_skipper.py
Hidden=false
NoDisplay=false
X-GNOME-Autostart-enabled=true
EOF
```

## Troubleshooting

### "No templates found"

Run `capture_template.py` first to create template images.

### Template not matching

- Lower threshold: `--threshold 0.6`
- Capture new template at current screen resolution
- Ensure YouTube is in same zoom level as when template was captured

### OCR not detecting text

```bash
# Verify Tesseract is installed
tesseract --version

# Install Turkish language pack
sudo apt install tesseract-ocr-tur
```

### PyAutoGUI errors

```bash
# Install required tools
sudo apt install scrot xdotool
```

### Display errors (from SSH)

Must run from desktop terminal or set display:

```bash
export DISPLAY=:0
python3 ad_skipper.py
```

## Configuration

Edit `ad_skipper.py` CONFIG section:

```python
CONFIG = {
    'check_interval': 0.5,          # Seconds between checks
    'confidence_threshold': 0.7,     # Template match threshold (0-1)
    'ocr_confidence': 60,            # OCR confidence (0-100)
    'click_delay': 0.3,              # Delay before clicking
    'cooldown_after_click': 3,       # Wait after skip
}
```

## File Structure

```
youtube_ad_skipper/
├── ad_skipper.py         # Main script
├── capture_template.py   # Template capture tool
├── requirements.txt      # Python dependencies
├── README.md            # This file
├── templates/           # Skip button templates
│   ├── skip_ad_english.png
│   └── skip_ad_turkish.png
└── debug/               # Debug screenshots (if enabled)
```

## How It Works

1. **Screen Capture**: Uses `mss` for fast screenshots
2. **Template Matching**: OpenCV compares screen with saved button images
3. **OCR Fallback**: If no template match, Tesseract searches for "Skip" text
4. **Ad Detection**: Looks for yellow progress bar (optional)
5. **Click**: PyAutoGUI moves mouse and clicks detected button

## License

MIT License - Feel free to modify and share!

## Credits

Created for Raspberry Pi 5 YouTube viewing on Smart TV.
