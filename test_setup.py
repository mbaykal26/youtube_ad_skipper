#!/usr/bin/env python3
"""
Test script to verify YouTube Ad Skipper setup
"""
import sys
import os

print("\n" + "="*50)
print("YouTube Ad Skipper - Setup Test")
print("="*50 + "\n")

# Test 1: Display environment
print("1. Testing Display Environment...")
display = os.environ.get('DISPLAY', None)
if display:
    print(f"   ✓ DISPLAY is set: {display}")
else:
    print("   ✗ DISPLAY not set")
    print("   → Run: export DISPLAY=:0")
    sys.exit(1)

# Test 2: Python packages
print("\n2. Testing Python Packages...")
try:
    import cv2
    print(f"   ✓ OpenCV: {cv2.__version__}")
except ImportError as e:
    print(f"   ✗ OpenCV: {e}")
    sys.exit(1)

try:
    import numpy as np
    print(f"   ✓ NumPy: {np.__version__}")
except ImportError as e:
    print(f"   ✗ NumPy: {e}")
    sys.exit(1)

try:
    import pyautogui
    size = pyautogui.size()
    print(f"   ✓ PyAutoGUI: Screen {size.width}x{size.height}")
except Exception as e:
    print(f"   ✗ PyAutoGUI: {e}")
    sys.exit(1)

try:
    import pytesseract
    print(f"   ✓ Pytesseract installed")
except ImportError as e:
    print(f"   ✗ Pytesseract: {e}")
    sys.exit(1)

try:
    import mss
    print(f"   ✓ MSS: {mss.__version__}")
except ImportError as e:
    print(f"   ✗ MSS: {e}")
    sys.exit(1)

# Test 3: Tesseract OCR
print("\n3. Testing Tesseract OCR...")
import subprocess
try:
    result = subprocess.run(['tesseract', '--version'],
                          capture_output=True, text=True)
    version = result.stdout.split('\n')[0]
    print(f"   ✓ {version}")

    result = subprocess.run(['tesseract', '--list-langs'],
                          capture_output=True, text=True)
    langs = [l for l in result.stdout.split('\n') if l and not l.startswith('List')]
    print(f"   ✓ Languages: {', '.join(langs)}")
except Exception as e:
    print(f"   ✗ Tesseract: {e}")

# Test 4: Templates
print("\n4. Testing Templates...")
from pathlib import Path
template_dir = Path(__file__).parent / 'templates'
if template_dir.exists():
    templates = list(template_dir.glob('*.png'))
    if templates:
        print(f"   ✓ Found {len(templates)} template(s):")
        for t in templates:
            print(f"      • {t.name}")
    else:
        print("   ⚠ Templates directory is empty")
        print("   → Run: python3 capture_template.py")
else:
    print("   ⚠ Templates directory doesn't exist")
    print("   → Run: python3 capture_template.py")

# Test 5: Screen capture
print("\n5. Testing Screen Capture...")
try:
    with mss.mss() as sct:
        monitor = sct.monitors[1]
        screenshot = sct.grab(monitor)
        print(f"   ✓ Captured {monitor['width']}x{monitor['height']} screenshot")
except Exception as e:
    print(f"   ✗ Screen capture failed: {e}")
    sys.exit(1)

print("\n" + "="*50)
print("Setup Status:")
print("="*50)
if templates:
    print("✓ All systems ready!")
    print("\nRun: python3 ad_skipper.py")
else:
    print("⚠ Templates needed")
    print("\nNext step: python3 capture_template.py")
print("="*50 + "\n")
