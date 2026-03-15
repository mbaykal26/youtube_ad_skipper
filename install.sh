#!/bin/bash
# YouTube Ad Skipper - Installation Script for Raspberry Pi

echo "========================================"
echo "YouTube Ad Skipper - Installer"
echo "========================================"
echo ""

# Check if running on Raspberry Pi
if [[ ! -f /proc/device-tree/model ]] || ! grep -q "Raspberry Pi" /proc/device-tree/model 2>/dev/null; then
    echo "⚠ Warning: This doesn't appear to be a Raspberry Pi"
    read -p "Continue anyway? [y/N]: " confirm
    if [[ "$confirm" != "y" && "$confirm" != "Y" ]]; then
        exit 1
    fi
fi

echo "📦 Installing system dependencies..."
sudo apt update
sudo apt install -y \
    python3-pip \
    python3-opencv \
    tesseract-ocr \
    tesseract-ocr-tur \
    tesseract-ocr-eng \
    python3-tk \
    scrot \
    xdotool \
    libatlas-base-dev

echo ""
echo "🐍 Installing Python dependencies..."
pip3 install --break-system-packages \
    opencv-python \
    numpy \
    pyautogui \
    pytesseract \
    Pillow \
    mss

echo ""
echo "📁 Creating templates directory..."
mkdir -p templates

echo ""
echo "✅ Installation complete!"
echo ""
echo "========================================"
echo "Next Steps:"
echo "========================================"
echo ""
echo "1. Capture a template of the 'Skip Ad' button:"
echo "   python3 capture_template.py"
echo ""
echo "2. Run the ad skipper:"
echo "   python3 ad_skipper.py"
echo ""
echo "3. For debug mode (saves screenshots):"
echo "   python3 ad_skipper.py --debug"
echo ""
echo "========================================"
