from playwright.sync_api import sync_playwright

def inspect_full():
    with sync_playwright() as p:
        browser = p.chromium.launch()
        page = browser.new_page(viewport={"width": 1366, "height": 900})
        page.goto("http://localhost:8501")
        page.wait_for_timeout(3000)
        
        # Full page screenshot
        page.screenshot(path="tests/screenshots/full_overview_1366.png", full_page=True)
        print("Saved tests/screenshots/full_overview_1366.png")
        
        # Also check other pages
        page.click("text=Menu Performance")
        page.wait_for_timeout(2000)
        page.screenshot(path="tests/screenshots/full_menu_1366.png", full_page=True)
        print("Saved tests/screenshots/full_menu_1366.png")
        
        page.click("text=Market Basket Analysis")
        page.wait_for_timeout(2000)
        page.screenshot(path="tests/screenshots/full_mba_1366.png", full_page=True)
        print("Saved tests/screenshots/full_mba_1366.png")
        
        page.click("text=Data Management")
        page.wait_for_timeout(2000)
        page.screenshot(path="tests/screenshots/full_data_1366.png", full_page=True)
        print("Saved tests/screenshots/full_data_1366.png")
        
        browser.close()

if __name__ == "__main__":
    inspect_full()

