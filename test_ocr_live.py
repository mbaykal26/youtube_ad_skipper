#!/usr/bin/env python3
"""
Live OCR test - Shows what text is detected on screen in real-time
Useful for debugging why skip button isn't found
"""
import cv2
import numpy as np
import pytesseract
import mss
import time
from pathlib import Path

def capture_screen():
    """Capture the screen"""
    with mss.mss() as sct:
        monitor = sct.monitors[1]
        screenshot = sct.grab(monitor)
        img = np.array(screenshot)
        return cv2.cvtColor(img, cv2.COLOR_BGRA2BGR)

def test_ocr_detection():
    """Test OCR on current screen"""
    print("="*60)
    print("Live OCR Test - Detecting text on screen")
    print("="*60)
    print("This will show what text is detected in the bottom-right")
    print("area where the Skip button usually appears.")
    print("\nPress Ctrl+C to stop\n")
    print("="*60)

    try:
        check_count = 0
        while True:
            check_count += 1
            print(f"\n[Check #{check_count}] {time.strftime('%H:%M:%S')}")
            print("-"*60)

            # Capture screen
            screen = capture_screen()
            height, width = screen.shape[:2]

            # Focus on bottom-right where skip button appears
            roi = screen[int(height*0.6):, int(width*0.6):]

            # Convert to RGB
            rgb = cv2.cvtColor(roi, cv2.COLOR_BGR2RGB)

            # Run OCR
            try:
                data = pytesseract.image_to_data(rgb, output_type=pytesseract.Output.DICT,
                                                config='--psm 6')

                found_text = False
                skip_patterns = ['skip', 'ad', 'ads', 'atla', 'reklam']

                print("Detected text in bottom-right area:")
                for i, text in enumerate(data['text']):
                    if text and len(text.strip()) > 0:
                        conf = int(data['conf'][i]) if data['conf'][i] != '-1' else 0
                        text_clean = text.strip()

                        # Check if might be skip button
                        is_skip = any(pattern in text_clean.lower() for pattern in skip_patterns)
                        marker = " ← POSSIBLE SKIP BUTTON!" if is_skip else ""

                        print(f"  '{text_clean}' (confidence: {conf}%){marker}")
                        found_text = True

                if not found_text:
                    print("  (no text detected)")

            except Exception as e:
                print(f"OCR Error: {e}")

            print("\nWaiting 2 seconds...")
            time.sleep(2)

    except KeyboardInterrupt:
        print("\n" + "="*60)
        print("Test stopped")
        print("="*60)

if __name__ == '__main__':
    test_ocr_detection()
