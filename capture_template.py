#!/usr/bin/env python3
"""
Template Capture Tool for YouTube Ad Skipper
Captures "Skip Ad" button images to use as templates
"""

import cv2
import numpy as np
import mss
from PIL import Image
from pathlib import Path
import time
import sys

TEMPLATE_DIR = Path(__file__).parent / 'templates'

def capture_full_screen():
    """Capture full screen"""
    with mss.mss() as sct:
        monitor = sct.monitors[1]
        screenshot = sct.grab(monitor)
        img = np.array(screenshot)
        return cv2.cvtColor(img, cv2.COLOR_BGRA2BGR)

def select_region(image, window_name="Select Skip Button - Press ENTER when done"):
    """
    Let user select a region using mouse
    Returns: (x, y, width, height) or None
    """
    roi = None
    selecting = False
    start_point = None
    end_point = None
    
    def mouse_callback(event, x, y, flags, param):
        nonlocal selecting, start_point, end_point, roi
        
        if event == cv2.EVENT_LBUTTONDOWN:
            selecting = True
            start_point = (x, y)
            end_point = (x, y)
            
        elif event == cv2.EVENT_MOUSEMOVE:
            if selecting:
                end_point = (x, y)
                
        elif event == cv2.EVENT_LBUTTONUP:
            selecting = False
            end_point = (x, y)
            
            # Calculate ROI
            x1 = min(start_point[0], end_point[0])
            y1 = min(start_point[1], end_point[1])
            x2 = max(start_point[0], end_point[0])
            y2 = max(start_point[1], end_point[1])
            
            if x2 - x1 > 10 and y2 - y1 > 10:  # Minimum size
                roi = (x1, y1, x2 - x1, y2 - y1)
    
    # Create window with smaller display (scaled if needed)
    display_img = image.copy()
    scale = 1.0
    h, w = image.shape[:2]
    
    # Scale down if image is too large
    max_display = 1200
    if w > max_display or h > max_display:
        scale = max_display / max(w, h)
        display_img = cv2.resize(image, None, fx=scale, fy=scale)
    
    cv2.namedWindow(window_name, cv2.WINDOW_NORMAL)
    cv2.setMouseCallback(window_name, mouse_callback)
    
    print("\n📌 Instructions:")
    print("   1. Click and drag to select the 'Skip Ad' button")
    print("   2. Press ENTER to save the template")
    print("   3. Press 'r' to reset selection")
    print("   4. Press ESC to cancel\n")
    
    while True:
        temp_img = display_img.copy()
        
        # Draw selection rectangle
        if start_point and end_point:
            cv2.rectangle(temp_img, 
                         (int(start_point[0]), int(start_point[1])),
                         (int(end_point[0]), int(end_point[1])),
                         (0, 255, 0), 2)
        
        cv2.imshow(window_name, temp_img)
        key = cv2.waitKey(1) & 0xFF
        
        if key == 27:  # ESC
            cv2.destroyAllWindows()
            return None
        elif key == 13 or key == 10:  # ENTER
            cv2.destroyAllWindows()
            if roi:
                # Adjust for scale
                return (int(roi[0]/scale), int(roi[1]/scale), 
                       int(roi[2]/scale), int(roi[3]/scale))
            return None
        elif key == ord('r'):  # Reset
            start_point = None
            end_point = None
            roi = None
    
    return None

def save_template(image, roi, name):
    """Save the selected region as template"""
    x, y, w, h = roi
    template = image[y:y+h, x:x+w]
    
    TEMPLATE_DIR.mkdir(exist_ok=True)
    filepath = TEMPLATE_DIR / f'{name}.png'
    
    cv2.imwrite(str(filepath), template)
    print(f"✓ Template saved: {filepath}")
    print(f"  Size: {w}x{h} pixels")
    
    return filepath

def capture_from_screen():
    """Capture template from current screen"""
    print("\n🎯 Template Capture Mode")
    print("="*50)
    print("Make sure the YouTube 'Skip Ad' button is visible on screen!")
    print("="*50)
    
    input("\nPress ENTER when ready to capture screen...")
    
    print("📸 Capturing screen...")
    screen = capture_full_screen()
    
    # Let user select region
    roi = select_region(screen)
    
    if roi:
        # Get template name
        default_name = f"skip_button_{int(time.time())}"
        name = input(f"\nEnter template name [{default_name}]: ").strip()
        if not name:
            name = default_name
        
        save_template(screen, roi, name)
        return True
    else:
        print("❌ No region selected")
        return False

def capture_from_file(filepath):
    """Capture template from an existing screenshot file"""
    print(f"\n📂 Loading image: {filepath}")
    
    image = cv2.imread(filepath)
    if image is None:
        print(f"❌ Could not load image: {filepath}")
        return False
    
    roi = select_region(image)
    
    if roi:
        default_name = f"skip_button_{int(time.time())}"
        name = input(f"\nEnter template name [{default_name}]: ").strip()
        if not name:
            name = default_name
        
        save_template(image, roi, name)
        return True
    else:
        print("❌ No region selected")
        return False

def list_templates():
    """List existing templates"""
    print(f"\n📁 Templates in {TEMPLATE_DIR}:")
    print("-"*40)
    
    if not TEMPLATE_DIR.exists():
        print("  (no templates yet)")
        return
    
    templates = list(TEMPLATE_DIR.glob('*.png'))
    if not templates:
        print("  (no templates yet)")
        return
    
    for t in templates:
        img = cv2.imread(str(t))
        if img is not None:
            h, w = img.shape[:2]
            print(f"  • {t.name} ({w}x{h})")

def main():
    print("\n" + "="*50)
    print("🖼  YouTube Ad Skipper - Template Capture Tool")
    print("="*50)
    
    while True:
        print("\nOptions:")
        print("  1. Capture from screen (live)")
        print("  2. Capture from image file")
        print("  3. List existing templates")
        print("  4. Exit")
        
        choice = input("\nSelect option [1-4]: ").strip()
        
        if choice == '1':
            capture_from_screen()
        elif choice == '2':
            filepath = input("Enter image file path: ").strip()
            capture_from_file(filepath)
        elif choice == '3':
            list_templates()
        elif choice == '4':
            print("\n👋 Goodbye!")
            break
        else:
            print("Invalid option")

if __name__ == '__main__':
    main()
