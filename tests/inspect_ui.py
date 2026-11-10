from playwright.sync_api import sync_playwright

def inspect():
    with sync_playwright() as p:
        browser = p.chromium.launch()
        page = browser.new_page(viewport={"width": 1366, "height": 768})
        page.goto("http://localhost:8501")
        page.wait_for_timeout(3000)
        
        # Check sidebar HTML
        sidebar = page.locator('[data-testid="stSidebarNav"]')
        if sidebar.count() > 0:
            print("SIDEBAR NAV HTML:")
            print(sidebar.first.inner_html()[:800])
        else:
            print("stSidebarNav not found!")
            
        page.screenshot(path="tests/screenshots/current_run_1366.png")
        print("Screenshot saved to tests/screenshots/current_run_1366.png")
        browser.close()

if __name__ == "__main__":
    inspect()

