/**
 * YouTube Ad Skipper - Browser Extension
 * Automatically detects and clicks "Skip Ad" buttons on YouTube
 * Supports English and Turkish languages
 */

(function() {
  'use strict';

  // ========== CONFIGURATION ==========
  const CONFIG = {
    // Selectors for skip button (from working Python implementation)
    SKIP_SELECTORS: [
      'button.ytp-ad-skip-button',              // Primary YouTube skip button
      'button.ytp-ad-skip-button-modern',       // Modern UI variant
      '.ytp-ad-skip-button-text',               // Text-only variant
      'button.ytp-skip-ad-button',              // Alternative class name
    ],

    CLICK_DELAY: 100,           // Delay before clicking (ms) - mimics human reaction
    COOLDOWN: 3000,             // Cooldown between skips (ms) - 3 seconds between clicks
    POLL_INTERVAL: 1000,        // Fallback polling interval (ms)
    DEBOUNCE_DELAY: 250,        // MutationObserver debounce delay (ms)
    DEBUG: false                // Enable console logging for debugging
  };

  // ========== STATE ==========
  let lastSkipTime = 0;
  let observerTimeout = null;
  let skipCount = 0;

  // ========== UTILITY FUNCTIONS ==========

  /**
   * Debug logging (only when DEBUG enabled)
   */
  function log(message, ...args) {
    if (CONFIG.DEBUG) {
      console.log(`[YT Ad Skipper] ${message}`, ...args);
    }
  }

  /**
   * Check if enough time has passed since last skip (cooldown)
   */
  function shouldSkip() {
    const timeSinceLastSkip = Date.now() - lastSkipTime;
    const canSkip = timeSinceLastSkip > CONFIG.COOLDOWN;

    if (!canSkip) {
      log(`Cooldown active (${Math.ceil((CONFIG.COOLDOWN - timeSinceLastSkip) / 1000)}s remaining)`);
    }

    return canSkip;
  }

  // ========== DETECTION FUNCTIONS ==========

  /**
   * Check if element is actually visible on screen
   */
  function isButtonVisible(element) {
    if (!element) return false;

    // Check if element has dimensions
    const rect = element.getBoundingClientRect();
    if (rect.width === 0 || rect.height === 0) {
      return false;
    }

    // Check computed styles
    const styles = getComputedStyle(element);
    if (styles.visibility === 'hidden' || styles.display === 'none') {
      return false;
    }

    // Check if element is in DOM tree
    if (element.offsetParent === null && element.tagName !== 'BODY') {
      return false;
    }

    return true;
  }

  /**
   * Check if button is clickable (not disabled)
   */
  function isButtonClickable(element) {
    if (!element) return false;

    // Check disabled attribute
    if (element.disabled || element.hasAttribute('disabled')) {
      return false;
    }

    // Check aria-disabled
    if (element.getAttribute('aria-disabled') === 'true') {
      return false;
    }

    return true;
  }

  /**
   * Find skip button using configured selectors
   * Returns the first visible and clickable button found
   */
  function findSkipButton() {
    // Try CSS selectors first (fastest)
    for (const selector of CONFIG.SKIP_SELECTORS) {
      try {
        const button = document.querySelector(selector);

        if (button && isButtonVisible(button) && isButtonClickable(button)) {
          log(`Skip button found with selector: ${selector}`, button);
          return button;
        }
      } catch (error) {
        log(`Error with selector "${selector}":`, error);
      }
    }

    // Fallback: Search all buttons for text content (like Playwright :has-text())
    const allButtons = document.querySelectorAll('button');
    for (const button of allButtons) {
      const text = button.textContent.toLowerCase().trim();
      const ariaLabel = (button.getAttribute('aria-label') || '').toLowerCase();

      // Check if button contains skip-related text
      const hasSkipText = text.includes('skip') || text.includes('atla') ||
                          ariaLabel.includes('skip') || ariaLabel.includes('atla');

      // Must be in video player area (not navigation)
      const inVideoPlayer = button.closest('.html5-video-player, .ytp-chrome-bottom');

      if (hasSkipText && inVideoPlayer && isButtonVisible(button) && isButtonClickable(button)) {
        log(`Skip button found via text search: "${text || ariaLabel}"`, button);
        return button;
      }
    }

    return null;
  }

  // ========== ACTION FUNCTIONS ==========

  /**
   * Click the skip button with safety checks
   */
  function skipAd(button) {
    if (!button) return;

    // Update state IMMEDIATELY to prevent multiple clicks
    lastSkipTime = Date.now();
    skipCount++;

    try {
      // Small delay to appear more natural (anti-detection)
      setTimeout(() => {
        // Double-check button is still valid
        if (isButtonVisible(button) && isButtonClickable(button)) {
          // Use real mouse event instead of .click() to bypass YouTube detection
          const mouseEvent = new MouseEvent('click', {
            view: window,
            bubbles: true,
            cancelable: true
          });
          button.dispatchEvent(mouseEvent);

          console.log(`[YT Ad Skipper] ✓ Ad skipped successfully! (Total: ${skipCount})`);
        } else {
          log('Button became invalid before click');
        }
      }, CONFIG.CLICK_DELAY);

    } catch (error) {
      console.error('[YT Ad Skipper] Click failed:', error);
    }
  }

  /**
   * Main detection logic - check for skip button and click if found
   */
  function checkAndSkip() {
    const button = findSkipButton();

    if (button && shouldSkip()) {
      log('Skip button detected, attempting to skip...');
      skipAd(button);
    }
  }

  // ========== MUTATION OBSERVER ==========

  /**
   * Watch for DOM changes to detect skip button appearance
   * This provides instant detection when ads load
   */
  const observer = new MutationObserver((mutations) => {
    // Debounce: Only check after mutations settle
    clearTimeout(observerTimeout);

    observerTimeout = setTimeout(() => {
      checkAndSkip();
    }, CONFIG.DEBOUNCE_DELAY);
  });

  // Start observing when DOM is ready
  if (document.body) {
    observer.observe(document.body, {
      childList: true,        // Watch for new elements added
      subtree: true,          // Watch entire YouTube player tree
      attributes: true,       // Watch for attribute changes (e.g., hidden → visible)
      attributeFilter: ['class', 'style', 'aria-label']  // Only watch relevant attributes
    });

    log('MutationObserver started');
  }

  // ========== FALLBACK POLLING ==========

  /**
   * Fallback polling in case MutationObserver misses something
   * Catches ads loaded before extension initialized or via XHR
   */
  setInterval(() => {
    checkAndSkip();
  }, CONFIG.POLL_INTERVAL);

  log('Fallback polling started');

  // ========== INITIALIZATION ==========

  // Initial check (in case ad is already showing)
  setTimeout(() => {
    checkAndSkip();
  }, 1000);

  console.log('[YT Ad Skipper] Extension loaded and ready!');

})();
