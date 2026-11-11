from playwright.sync_api import sync_playwright

with sync_playwright() as p:
    browser = p.chromium.launch()
    page = browser.new_page(viewport={'width': 1366, 'height': 950})
    page.goto('http://localhost:8501')
    page.wait_for_selector('.st-key-tema_gelap', timeout=20000)
    page.wait_for_timeout(3000)
    
    # 1. Scroll down to heatmap in Light mode
    page.locator('text=Jam Operasional Tersibuk').scroll_into_view_if_needed()
    page.wait_for_timeout(2000)
    page.screenshot(path='tests/screenshots/overview_bottom_light.png')
    print('Saved tests/screenshots/overview_bottom_light.png!')
    
    # 2. Toggle Dark mode
    page.locator('.st-key-tema_gelap').click()
    page.wait_for_timeout(3000)
    page.locator('text=Jam Operasional Tersibuk').scroll_into_view_if_needed()
    page.wait_for_timeout(2000)
    page.screenshot(path='tests/screenshots/overview_bottom_dark.png')
    print('Saved tests/screenshots/overview_bottom_dark.png!')
    
    browser.close()
