from playwright.sync_api import sync_playwright

def inspect_page_details():
    with sync_playwright() as p:
        browser = p.chromium.launch()
        page = browser.new_page(viewport={"width": 1366, "height": 768})
        page.goto("http://localhost:8501")
        page.wait_for_timeout(2000)

        # 1. Check body overflow
        scroll_width = page.evaluate("document.documentElement.scrollWidth")
        client_width = page.evaluate("document.documentElement.clientWidth")
        print(f"Overview scrollWidth={scroll_width}, clientWidth={client_width}")

        # 2. Check KPI card elements
        kpi_buttons = page.locator('button:has-text("?")').count()
        print(f"Number of '?' disabled buttons: {kpi_buttons}")

        # 3. Check icon fonts
        icons = page.locator('[data-testid="stIconMaterial"]').all()
        for idx, ic in enumerate(icons):
            computed_ff = ic.evaluate("el => window.getComputedStyle(el).fontFamily")
            print(f"Icon {idx} ('{ic.inner_text()}'): font-family = {computed_ff}")

        # 4. Check sidebar wordmark position vs nav
        nav_y = page.locator('[data-testid="stSidebarNav"]').bounding_box()
        wordmark = page.locator('.sidebar-wordmark')
        wm_y = wordmark.bounding_box() if wordmark.count() > 0 else None
        print(f"Sidebar Nav bbox: {nav_y}")
        print(f"Wordmark bbox: {wm_y}")

        browser.close()

if __name__ == "__main__":
    inspect_page_details()

