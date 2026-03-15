/**
 * YouTube Ad Skipper V2 - Video Manipulation Approach
 * Instead of clicking skip button, manipulates video player to skip ads
 */

(function() {
  'use strict';

  const CONFIG = {
    CHECK_INTERVAL: 500,  // Check every 500ms
    DEBUG: true
  };

  function log(msg) {
    if (CONFIG.DEBUG) console.log(`[YT Ad Skipper V2] ${msg}`);
  }

  function skipAd() {
    // Check if ad is playing by looking for ad indicators
    const adModule = document.querySelector('.ytp-ad-player-overlay, .video-ads, .ytp-ad-module');
    const adIndicator = document.querySelector('.ytp-ad-text, .ytp-ad-preview-text');
    const adShowing = document.querySelector('.ad-showing');

    if (adModule || adIndicator || adShowing) {
      log('Ad detected! Attempting to skip...');

      // Method 1: Click skip button if available (SAFEST - don't manipulate timeline)
      const skipButton = document.querySelector('button.ytp-ad-skip-button, button.ytp-skip-ad-button');
      if (skipButton && skipButton.offsetParent !== null) {
        // Try multiple click methods
        skipButton.click();

        // Also dispatch mouse events
        ['mousedown', 'mouseup', 'click'].forEach(eventType => {
          const event = new MouseEvent(eventType, {
            view: window,
            bubbles: true,
            cancelable: true,
            buttons: 1
          });
          skipButton.dispatchEvent(event);
        });

        log('Clicked skip button with multiple methods');
      }

      // Method 2: Try to call player's skipAd method
      const player = document.querySelector('.html5-video-player');
      if (player && typeof player.skipAd === 'function') {
        try {
          player.skipAd();
          log('Called player.skipAd()');
        } catch (e) {
          log('player.skipAd() failed: ' + e);
        }
      }
    }
  }

  // Check for ads periodically
  setInterval(skipAd, CONFIG.CHECK_INTERVAL);

  log('Extension loaded - using video manipulation method');
})();
