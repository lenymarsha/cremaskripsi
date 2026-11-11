from playwright.sync_api import sync_playwright

def inspect():
    with sync_playwright() as p:
        browser = p.chromium.launch()
        page = browser.new_page(viewport={"width": 1366, "height": 900})
        page.goto("http://localhost:8501")
        try:
            page.wait_for_selector('h1', timeout=15000)
            print("H1 found!")
        except Exception as e:
            print("H1 wait error:", e)
            
        page.wait_for_timeout(3000)
        h1s = page.locator("h1").all_text_contents()
        print("H1s on page:", h1s)
        
        # Check text in main container
        main_text = page.locator('[data-testid="stMainBlockContainer"]').inner_text()
        print("Main container text preview:", main_text[:300])
        
        page.screenshot(path="tests/screenshots/debug_run2.png", full_page=True)
        browser.close()

if __name__ == "__main__":
    inspect()
