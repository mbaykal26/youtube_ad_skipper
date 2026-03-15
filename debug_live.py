#!/usr/bin/env python3
"""
Live diagnostic tool - shows exactly what's being detected
"""
import cv2
import numpy as np
import pytesseract
import mss
import os

os.environ['DISPLAY'] = ':0'

def check_current_screen():
    """Check what's on screen right now"""

    # Capture screen
    with mss.mss() as sct:
        monitor = sct.monitors[1]
        screenshot = sct.grab(monitor)
        img = np.array(screenshot)
        img = cv2.cvtColor(img, cv2.COLOR_BGRA2BGR)

    height, width = img.shape[:2]
    print(f"\n{'='*60}")
    print(f"LIVE DIAGNOSTIC - Screen: {width}x{height}")
    print(f"{'='*60}")

    # 1. Check for yellow bar (ad detection)
    print("\n[1] YELLOW BAR CHECK (Ad Detection):")
    bottom_strip = img[height-8:, :]
    hsv = cv2.cvtColor(bottom_strip, cv2.COLOR_BGR2HSV)
    lower_yellow = np.array([20, 140, 140])
    upper_yellow = np.array([32, 255, 255])
    mask = cv2.inRange(hsv, lower_yellow, upper_yellow)
    yellow_pixels = cv2.countNonZero(mask)

    if yellow_pixels > 10:
        yellow_rows = np.sum(mask > 0, axis=1)
        rows_with_yellow = np.where(yellow_rows > width * 0.1)[0]
        if len(rows_with_yellow) > 0:
            thickness = len(rows_with_yellow)
            max_width = np.max(yellow_rows)
            width_coverage = max_width / width

            is_ad = thickness <= 5 and width_coverage >= 0.2

            print(f"  Yellow pixels: {yellow_pixels}")
            print(f"  Thickness: {thickness} pixels")
            print(f"  Width coverage: {width_coverage*100:.1f}%")
            print(f"  → AD DETECTED: {'YES ✓' if is_ad else 'NO ✗'}")
            ad_detected = is_ad
    else:
        print(f"  Yellow pixels: {yellow_pixels}")
        print(f"  → AD DETECTED: NO ✗")
        ad_detected = False

    if not ad_detected:
        print("\n⚠ NO AD - Skipping skip button search")
        return

    # 2. Search for skip button with OCR
    print("\n[2] SKIP BUTTON SEARCH (OCR):")

    # Calculate search area (40% of screen)
    search_size = max(width * 4 // 10, height * 4 // 10)
    y1 = height - search_size
    y2 = height
    x1 = width - search_size
    x2 = width

    print(f"  Search area: ({x1},{y1}) to ({x2},{y2})")
    print(f"  Search size: {x2-x1}x{y2-y1} pixels")

    roi = img[y1:y2, x1:x2]
    rgb = cv2.cvtColor(roi, cv2.COLOR_BGR2RGB)

    # OCR
    data = pytesseract.image_to_data(rgb, output_type=pytesseract.Output.DICT, config='--psm 6')

    skip_patterns = ['skip ad', 'skip ads', 'reklamı atla', 'reklami atla', 'skip', 'atla']

    print(f"\n  All text found:")
    found_skip = False
    for i, text in enumerate(data['text']):
        if text.strip() and len(text.strip()) >= 2:
            conf = int(data['conf'][i]) if data['conf'][i] != '-1' else 0
            text_lower = text.lower().strip()

            # Check if matches skip pattern
            is_skip = any(pattern in text_lower or text_lower in pattern for pattern in skip_patterns)

            if is_skip or conf > 60:
                marker = "🎯 SKIP!" if is_skip else ""
                print(f"    '{text}' (conf: {conf}%) {marker}")

                if is_skip and conf >= 30:
                    x = data['left'][i] + data['width'][i] // 2 + x1
                    y = data['top'][i] + data['height'][i] // 2 + y1
                    print(f"\n  ✓ SKIP BUTTON FOUND!")
                    print(f"    Text: '{text}'")
                    print(f"    Position: ({x}, {y})")
                    print(f"    Confidence: {conf}%")
                    found_skip = True

    if not found_skip:
        print(f"\n  ✗ SKIP BUTTON NOT FOUND")
        print(f"  → Increase search area or lower confidence threshold")

if __name__ == '__main__':
    check_current_screen()
