from playwright.sync_api import sync_playwright, TimeoutError
import time
import sys

YOUTUBE_URL = "https://www.youtube.com"

CHECK_INTERVAL = 1.0      # saniye
SKIP_TIMEOUT = 2500       # ms
HEADLESS = False          # Show browser window

SELECTORS = [
    "button.ytp-ad-skip-button",
    "button[aria-label*='Skip']",
    "button[aria-label*='Atla']",
    "button:has-text('Skip')",
    "button:has-text('Atla')",
]

def log(msg):
    print(f"[YT-SKIP] {msg}", flush=True)

def run():
    log("Headless YouTube Ad Skipper başlatılıyor")

    with sync_playwright() as p:
        browser = p.chromium.launch(
            headless=HEADLESS,
            args=[
                "--no-sandbox",
                "--disable-dev-shm-usage",
                "--disable-gpu",
                "--disable-software-rasterizer",
                "--disable-background-networking",
                "--disable-extensions",
                "--mute-audio",
            ],
        )

        context = browser.new_context(
            viewport={"width": 1280, "height": 720},
            user_agent=(
                "Mozilla/5.0 (X11; Linux aarch64) "
                "AppleWebKit/537.36 (KHTML, like Gecko) "
                "Chrome/120 Safari/537.36"
            ),
        )

        page = context.new_page()
        page.goto(YOUTUBE_URL, timeout=60000)
        log("YouTube açıldı")

        log("Bir video başlat (manuel). Reklam çıkınca otomatik atlanacak.")

        while True:
            skipped = False

            for selector in SELECTORS:
                try:
                    btn = page.wait_for_selector(selector, timeout=SKIP_TIMEOUT)
                    if btn:
                        btn.click()
                        log("⏭ Reklam atlandı")
                        skipped = True
                        time.sleep(2)
                        break
                except TimeoutError:
                    pass

            if not skipped:
                time.sleep(CHECK_INTERVAL)

def main():
    try:
        run()
    except KeyboardInterrupt:
        log("Durduruldu (Ctrl+C)")
        sys.exit(0)

if __name__ == "__main__":
    main()
