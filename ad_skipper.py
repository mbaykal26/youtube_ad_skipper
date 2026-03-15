#!/usr/bin/env python3
"""
YouTube Ad Skipper for Raspberry Pi
Uses OpenCV template matching + OCR fallback to detect and click "Skip Ad" button
"""

import cv2
import numpy as np
import pyautogui
import pytesseract
pytesseract.pytesseract.tesseract_cmd = "/usr/bin/tesseract"
from PIL import Image
import tempfile
import time
import os
import sys
import argparse
from pathlib import Path

# Configuration
CONFIG = {
    'check_interval': 2,             # Seconds between screen checks (faster detection)
    'confidence_threshold': 0.7,     # Template matching threshold (0-1)
    'ocr_confidence': 40,            # OCR confidence threshold (0-100) - lowered for better detection
    'click_delay': 0.2,              # Delay before clicking (seconds)
    'cooldown_after_click': 12,      # Wait after clicking skip (seconds) - reduced slightly
    'debug_mode': True,              # Save debug screenshots for troubleshooting
    'template_dir': Path(__file__).parent / 'templates',
    'green_detection': True,         # Use green button color detection (primary method)
}

# Skip button text patterns (English and Turkish)
# Ordered by specificity - exact matches first
SKIP_PATTERNS = [
    # Multi-word patterns (highest confidence)
    'skip ad', 'skip ads', 'skipads', 'skipad',
    'reklamı atla', 'reklami atla', 'reklamiatla',
    'reklam atla', 'reklamatla',
    'skip in', 'skipin',
    # Single word patterns (medium confidence)
    'skip', 'atla',
    # Common OCR misreads of "skip" (lower confidence)
    'sklp', 'skp', 'sxip', 'skio',
]

class YouTubeAdSkipper:
    def __init__(self, debug=False):
        self.debug = debug
        self.templates = []
        self.running = False
        self.stats = {'checked': 0, 'skipped': 0, 'start_time': None}
        self.last_click_pos = None  # Track last click position to avoid duplicates
        self.last_click_time = 0    # Track last click time

        # Wayland env for grim
        self._wayland_env = dict(os.environ, WAYLAND_DISPLAY="wayland-0", XDG_RUNTIME_DIR="/run/user/1000", DISPLAY=":0", XAUTHORITY="/home/baykal/.Xauthority")

        # Load templates
        self.load_templates()

        # PyAutoGUI settings - optimized for corner clicks
        pyautogui.FAILSAFE = False  # Disable failsafe to allow corner clicks
        pyautogui.PAUSE = 0.05      # Faster mouse operations
        
    def load_templates(self):
        """Load all template images from templates directory"""
        template_dir = CONFIG['template_dir']
        
        if not template_dir.exists():
            print(f"⚠ Template directory not found: {template_dir}")
            print("  Run 'python capture_template.py' first to create templates")
            return
            
        for template_file in template_dir.glob('*.png'):
            template = cv2.imread(str(template_file), cv2.IMREAD_COLOR)
            if template is not None:
                self.templates.append({
                    'name': template_file.stem,
                    'image': template,
                    'shape': template.shape
                })
                print(f"✓ Loaded template: {template_file.name}")
        
        if not self.templates:
            print("⚠ No templates found. Run 'python capture_template.py' first")
    
    def capture_screen(self):
        with tempfile.NamedTemporaryFile(suffix=".png", delete=False) as tmp:
            tmp_path = tmp.name
        try:
            import subprocess as _sp
            _sp.run(["grim", tmp_path], env=self._wayland_env, stdout=_sp.DEVNULL, stderr=_sp.DEVNULL, check=True)
            return cv2.imread(tmp_path, cv2.IMREAD_COLOR)
        finally:
            try: os.unlink(tmp_path)
            except: pass
    
    def find_template(self, screen):
        """
        Find skip button using template matching
        Returns: (x, y, confidence) or None
        """
        for template_info in self.templates:
            template = template_info['image']
            
            # Template matching
            result = cv2.matchTemplate(screen, template, cv2.TM_CCOEFF_NORMED)
            min_val, max_val, min_loc, max_loc = cv2.minMaxLoc(result)
            
            if max_val >= CONFIG['confidence_threshold']:
                # Calculate center of matched region
                h, w = template.shape[:2]
                center_x = max_loc[0] + w // 2
                center_y = max_loc[1] + h // 2
                
                print(f"✓ Template match: {template_info['name']} (confidence: {max_val:.2f})")
                return (center_x, center_y, max_val)
        
        return None

    def detect_video_area(self, screen):
        """
        Detect the active video player area
        Returns: (x, y, width, height) or None for fullscreen
        """
        height, width = screen.shape[:2]

        # Convert to grayscale
        gray = cv2.cvtColor(screen, cv2.COLOR_BGR2GRAY)

        # Find dark areas (video players are typically dark)
        _, thresh = cv2.threshold(gray, 40, 255, cv2.THRESH_BINARY_INV)

        # Find contours
        contours, _ = cv2.findContours(thresh, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)

        # Find the largest dark rectangle (likely the video player)
        max_area = 0
        video_rect = None

        for contour in contours:
            x, y, w, h = cv2.boundingRect(contour)
            area = w * h

            # Video player should be reasonably large (at least 30% of screen)
            if area > (width * height * 0.3) and area > max_area:
                # Aspect ratio check (videos are typically 16:9 or similar)
                aspect_ratio = w / h if h > 0 else 0
                if 1.3 < aspect_ratio < 2.5:  # Reasonable video aspect ratios
                    max_area = area
                    video_rect = (x, y, w, h)

        return video_rect if video_rect else (0, 0, width, height)  # Default to fullscreen

    def find_green_button(self, screen):
        """
        Detect skip button by its distinctive green color with validation
        Returns: (x, y, confidence) or None
        """
        height, width = screen.shape[:2]

        # Minimum search area to handle small screens
        min_search_size = 200

        # Search in bottom-right 35% of screen (skip buttons are always here)
        search_h = max(int(height * 0.35), min_search_size)
        search_w = max(int(width * 0.35), min_search_size)

        # Ensure we don't exceed screen bounds
        search_h = min(search_h, height)
        search_w = min(search_w, width)

        y1 = max(0, height - search_h)
        x1 = max(0, width - search_w)
        roi = screen[y1:, x1:]

        # Convert to HSV for color detection
        hsv = cv2.cvtColor(roi, cv2.COLOR_BGR2HSV)

        # GREEN BUTTON: Tighter range for YouTube's specific green (#00FF00-ish, bright)
        # Hue: 40-75 (pure green), Sat: 180+ (highly saturated), Val: 180+ (bright)
        lower_green = np.array([40, 180, 180])
        upper_green = np.array([75, 255, 255])

        # Create mask for green pixels
        mask = cv2.inRange(hsv, lower_green, upper_green)

        # Morphological operations to clean up noise
        kernel = np.ones((3, 3), np.uint8)
        mask = cv2.morphologyEx(mask, cv2.MORPH_CLOSE, kernel)
        mask = cv2.morphologyEx(mask, cv2.MORPH_OPEN, kernel)

        # Find contours of green regions
        contours, _ = cv2.findContours(mask, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)

        # Sort by area (largest first) to prioritize actual buttons
        contours = sorted(contours, key=cv2.contourArea, reverse=True)

        # Look for button-sized green regions
        for contour in contours[:5]:  # Check only top 5 largest green regions
            area = cv2.contourArea(contour)

            # Skip button is typically 100-3000 pixels (more restrictive)
            if 100 < area < 3000:
                # Get bounding box
                bx, by, bw, bh = cv2.boundingRect(contour)

                # Button should be roughly square/circular (stricter check)
                aspect_ratio = bw / bh if bh > 0 else 0
                if 0.7 < aspect_ratio < 1.5:  # More circular/square shape

                    # Additional validation: check if button is in reasonable position
                    # Skip buttons are typically in the bottom-right quadrant
                    button_x_ratio = (bx + bw/2) / roi.shape[1]  # 0-1
                    button_y_ratio = (by + bh/2) / roi.shape[0]  # 0-1

                    # Should be in right half and bottom half of search area
                    if button_x_ratio > 0.3 and button_y_ratio > 0.3:
                        # Calculate center in absolute coordinates
                        center_x = x1 + bx + bw // 2
                        center_y = y1 + by + bh // 2

                        # Validate position is reasonable (not at screen edges)
                        if 10 < center_x < width - 10 and 10 < center_y < height - 10:
                            if self.debug:
                                print(f"✓ Green button: area={area:.0f}, aspect={aspect_ratio:.2f}, pos=({center_x},{center_y})")

                            return (center_x, center_y, 0.85)

        return None

    def find_with_ocr(self, screen):
        """
        Find skip button using OCR with improved preprocessing
        Returns: (x, y, confidence) or None
        """
        height, width = screen.shape[:2]

        # Simplified search area: always bottom-right 40% of screen
        # Skip buttons are ALWAYS in the bottom-right corner on YouTube
        search_h = int(height * 0.40)
        search_w = int(width * 0.40)

        y1 = height - search_h
        x1 = width - search_w
        roi = screen[y1:, x1:]

        # Multiple preprocessing techniques for better OCR
        preprocessed_images = []

        # 1. Original RGB
        rgb = cv2.cvtColor(roi, cv2.COLOR_BGR2RGB)
        preprocessed_images.append(('original', rgb))

        # 2. Grayscale with contrast enhancement
        gray = cv2.cvtColor(roi, cv2.COLOR_BGR2GRAY)
        gray_enhanced = cv2.convertScaleAbs(gray, alpha=1.8, beta=10)
        preprocessed_images.append(('gray_enhanced', gray_enhanced))

        # 3. Binary threshold (white text on dark background)
        _, binary = cv2.threshold(gray, 127, 255, cv2.THRESH_BINARY)
        preprocessed_images.append(('binary', binary))

        # 4. Adaptive threshold
        adaptive = cv2.adaptiveThreshold(gray, 255, cv2.ADAPTIVE_THRESH_GAUSSIAN_C,
                                         cv2.THRESH_BINARY, 11, 2)
        preprocessed_images.append(('adaptive', adaptive))

        # 5. Inverted (dark text on white background)
        inverted = cv2.bitwise_not(gray_enhanced)
        preprocessed_images.append(('inverted', inverted))

        # Try OCR on all preprocessed versions
        for method_name, img in preprocessed_images:
            try:
                # Use PSM 11 for sparse text (buttons)
                data = pytesseract.image_to_data(img, output_type=pytesseract.Output.DICT,
                                                config='--psm 11 --oem 3')

                for i, text in enumerate(data['text']):
                    if not text or len(text) < 2:
                        continue

                    text_lower = text.lower().strip()
                    # Remove special chars but keep spaces for multi-word matching
                    text_clean = ''.join(c for c in text_lower if c.isalnum() or c.isspace()).strip()
                    # Also create version without spaces for comparison
                    text_nospace = text_clean.replace(' ', '')

                    confidence = int(data['conf'][i]) if data['conf'][i] != '-1' else 0

                    # Skip very low confidence text
                    if confidence < 25:
                        continue

                    # Check against skip patterns
                    for pattern in SKIP_PATTERNS:
                        matched = False
                        required_conf = 40
                        pattern_nospace = pattern.replace(' ', '')

                        # EXACT MATCH (best case)
                        if text_clean == pattern or text_nospace == pattern_nospace:
                            matched = True
                            # Multi-word patterns get lower threshold
                            required_conf = 30 if ' ' in pattern else 35

                        # SKIP/ATLA word present (common case)
                        elif text_nospace in ['skip', 'atla']:
                            matched = True
                            required_conf = 50  # Higher confidence for single words

                        # CONTAINS pattern (e.g., "skip" in "skipad")
                        elif len(pattern_nospace) >= 4 and pattern_nospace in text_nospace:
                            matched = True
                            required_conf = 45

                        # PATTERN contains text (e.g., "skip" in "skip ad")
                        elif len(text_nospace) >= 4 and text_nospace in pattern_nospace:
                            matched = True
                            required_conf = 45

                        # OCR misread patterns (sklp, skp, etc.)
                        elif pattern in ['sklp', 'skp', 'sxip', 'skio'] and text_nospace == pattern:
                            matched = True
                            required_conf = 55  # Higher threshold for misreads

                        if matched and confidence >= required_conf:
                            # Calculate absolute position (center of text box)
                            x = x1 + data['left'][i] + data['width'][i] // 2
                            y = y1 + data['top'][i] + data['height'][i] // 2

                            # Validate position is in reasonable area (not at extreme edges)
                            if 5 < x < width - 5 and 5 < y < height - 5:
                                print(f"✓ OCR match [{method_name}]: '{text}' → '{pattern}' (conf: {confidence}%)")
                                return (x, y, confidence / 100)

            except Exception as e:
                if self.debug:
                    print(f"OCR error [{method_name}]: {e}")
                continue

        return None
    
    def detect_ad_playing(self, screen):
        """
        Detect if an ad is currently playing by looking for yellow progress bar
        Returns: True if ad detected
        """
        # YouTube ad progress bar is yellow (#FFCC00 approximately)
        # It's a VERY THIN LINE (1-5 pixels) at the ABSOLUTE BOTTOM
        height, width = screen.shape[:2]

        # Check only bottom 8 pixels - progress bar is extremely thin
        bottom_strip = screen[height-8:, :]

        # Convert to HSV for better color detection
        hsv = cv2.cvtColor(bottom_strip, cv2.COLOR_BGR2HSV)

        # Yellow color range for YouTube ad bar (more strict)
        lower_yellow = np.array([20, 140, 140])  # More restrictive
        upper_yellow = np.array([32, 255, 255])

        mask = cv2.inRange(hsv, lower_yellow, upper_yellow)
        yellow_pixels = cv2.countNonZero(mask)

        # Progress bar must be:
        # 1. Thin (concentrated in 1-3 rows max)
        # 2. Wide (spanning 50%+ of screen width)
        # 3. At the very bottom

        if yellow_pixels > 10:  # Some yellow detected (lowered threshold)
            yellow_rows = np.sum(mask > 0, axis=1)

            # Find which rows have yellow
            rows_with_yellow = np.where(yellow_rows > width * 0.1)[0]  # More lenient

            if len(rows_with_yellow) > 0:
                # Check if yellow is thin (1-5 rows)
                yellow_thickness = len(rows_with_yellow)

                # Check if yellow spans width (at least 20%)
                max_yellow_in_row = np.max(yellow_rows)
                width_coverage = (max_yellow_in_row / width)

                # Progress bar is thin (1-5 pixels) AND spans some width (20%+)
                if yellow_thickness <= 5 and width_coverage >= 0.2:
                    return True

        return False
    
    def click_skip(self, x, y):
        """Move mouse and click the skip button"""
        current_time = time.time()

        # Prevent duplicate clicks (same position within 8 seconds)
        if self.last_click_pos is not None:
            last_x, last_y = self.last_click_pos
            distance = ((x - last_x) ** 2 + (y - last_y) ** 2) ** 0.5
            time_since_last = current_time - self.last_click_time

            if distance < 50 and time_since_last < 8:
                if self.debug:
                    print(f"⏭️ Skipping duplicate click (distance: {distance:.0f}px, time: {time_since_last:.1f}s)")
                return

        # Minimal validation - YouTube skip buttons ARE in the corner!
        screen_width, screen_height = pyautogui.size()

        # Only prevent extreme edge positions (< 3px from edge)
        min_margin = 3
        max_x = screen_width - min_margin
        max_y = screen_height - min_margin

        if x < min_margin or x > max_x or y < min_margin or y > max_y:
            if self.debug:
                print(f"⚠️ Click position ({x}, {y}) at extreme edge, adjusting slightly...")
            x = max(min_margin, min(x, max_x))
            y = max(min_margin, min(y, max_y))
            if self.debug:
                print(f"   Adjusted to ({x}, {y})")

        print(f"🖱 Clicking at ({x}, {y})")

        try:
            # Small delay before clicking
            time.sleep(CONFIG['click_delay'])

            # CRITICAL: Temporarily disable failsafe to allow corner clicks
            original_failsafe = pyautogui.FAILSAFE
            pyautogui.FAILSAFE = False

            try:
                # Move and click - faster movement
                pyautogui.moveTo(x, y, duration=0.15)
                pyautogui.click()

                # Update last click tracking
                self.last_click_pos = (x, y)
                self.last_click_time = current_time

                self.stats['skipped'] += 1
                print(f"✅ Ad skipped! (Total: {self.stats['skipped']})")

            finally:
                # Always restore failsafe setting
                pyautogui.FAILSAFE = original_failsafe

        except Exception as e:
            print(f"⚠️ Click error: {e}")
            if self.debug:
                import traceback
                traceback.print_exc()
    
    def save_debug_screenshot(self, screen, found_pos=None):
        """Save screenshot for debugging"""
        if not self.debug:
            return
            
        debug_dir = Path(__file__).parent / 'debug'
        debug_dir.mkdir(exist_ok=True)
        
        timestamp = time.strftime('%Y%m%d_%H%M%S')
        
        if found_pos:
            # Draw circle at detected position
            cv2.circle(screen, (found_pos[0], found_pos[1]), 20, (0, 255, 0), 3)
        
        filename = debug_dir / f'screen_{timestamp}.png'
        cv2.imwrite(str(filename), screen)
        print(f"📸 Debug screenshot: {filename}")
    
    def run(self):
        """Main detection loop"""
        print("\n" + "="*50)
        print("🎬 YouTube Ad Skipper Started")
        print("="*50)
        print(f"• Check interval: {CONFIG['check_interval']}s")
        print(f"• Templates loaded: {len(self.templates)}")
        print(f"• Debug mode: {'ON' if self.debug else 'OFF'}")
        print("• Detection methods: Green button, Template, OCR")
        print("• Press Ctrl+C to stop")
        print("="*50 + "\n")

        self.running = True
        self.stats['start_time'] = time.time()

        try:
            while self.running:
                self.stats['checked'] += 1

                # Capture screen
                screen = self.capture_screen()

                # Check if ad is playing (yellow bar detection) - for logging only
                ad_detected = self.detect_ad_playing(screen)

                if self.debug and self.stats['checked'] % 20 == 0:
                    print(f"🔍 Check #{self.stats['checked']}: Yellow bar={ad_detected}")

                # IMPROVED: Try all detection methods regardless of yellow bar
                # This is more reliable as yellow bar detection can fail
                result = None

                # 1. Try green button detection first (fastest and most reliable)
                result = self.find_green_button(screen)

                # 2. If no green button, try template matching
                if result is None and len(self.templates) > 0:
                    result = self.find_template(screen)

                # 3. If still nothing, try OCR (slowest but catches edge cases)
                if result is None:
                    result = self.find_with_ocr(screen)

                # If skip button found, click it
                if result:
                    x, y, confidence = result
                    self.save_debug_screenshot(screen, (x, y))
                    self.click_skip(x, y)

                    # Cooldown after clicking
                    print(f"⏳ Cooldown for {CONFIG['cooldown_after_click']}s...")
                    time.sleep(CONFIG['cooldown_after_click'])

                # Wait before next check
                time.sleep(CONFIG['check_interval'])

        except KeyboardInterrupt:
            self.stop()
    
    def stop(self):
        """Stop the skipper and show stats"""
        self.running = False
        
        elapsed = time.time() - self.stats['start_time'] if self.stats['start_time'] else 0
        
        print("\n" + "="*50)
        print("🛑 YouTube Ad Skipper Stopped")
        print("="*50)
        print(f"• Runtime: {elapsed:.1f} seconds")
        print(f"• Screens checked: {self.stats['checked']}")
        print(f"• Ads skipped: {self.stats['skipped']}")
        print("="*50)


def main():
    parser = argparse.ArgumentParser(description='YouTube Ad Skipper')
    parser.add_argument('--debug', '-d', action='store_true', 
                        help='Enable debug mode (save screenshots)')
    parser.add_argument('--interval', '-i', type=float, default=0.5,
                        help='Check interval in seconds (default: 0.5)')
    parser.add_argument('--threshold', '-t', type=float, default=0.7,
                        help='Template matching threshold (default: 0.7)')
    
    args = parser.parse_args()
    
    # Update config from args
    CONFIG['check_interval'] = args.interval
    CONFIG['confidence_threshold'] = args.threshold
    CONFIG['debug_mode'] = args.debug
    
    # Create and run skipper
    skipper = YouTubeAdSkipper(debug=args.debug)
    skipper.run()


if __name__ == '__main__':
    main()
