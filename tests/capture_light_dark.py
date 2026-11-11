from playwright.sync_api import sync_playwright

def run():
    with sync_playwright() as p:
        browser = p.chromium.launch()
        page = browser.new_page(viewport={"width": 1366, "height": 950})
        page.goto("http://localhost:8501")
        page.wait_for_selector('h1', timeout=15000)
        page.wait_for_timeout(3000)
        
        # 1. Scroll and take full page Light Mode
        page.screenshot(path="tests/screenshots/overview_light_full.png", full_page=True)
        print("Captured full Light Mode screenshot!")
        
        # 2. Toggle Dark Mode with force=True
        toggle_label = page.locator('[data-testid="stToggle"] label').first
        toggle_label.click(force=True)
        print("Clicked Dark Mode toggle!")
        page.wait_for_timeout(4000)
        
        # 3. Capture Dark Mode full page
        page.screenshot(path="tests/screenshots/overview_dark_full.png", full_page=True)
        print("Captured full Dark Mode screenshot!")
        
        # 4. Open Kategori popover in dark mode to verify dark popover styling
        popovers = page.locator('[data-testid="stPopover"] button')
        if popovers.count() > 1:
            popovers.nth(1).click()
            page.wait_for_timeout(1500)
            page.screenshot(path="tests/screenshots/popover_kategori_dark.png")
            print("Captured Kategori Popover Dark screenshot!")
            
        browser.close()

if __name__ == "__main__":
    run()
