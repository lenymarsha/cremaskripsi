from playwright.sync_api import sync_playwright

with sync_playwright() as p:
    browser = p.chromium.launch()
    page = browser.new_page(viewport={'width': 1366, 'height': 950})
    page.goto('http://localhost:8501')
    page.wait_for_selector('[data-testid="stSidebar"]', timeout=15000)
    page.wait_for_timeout(2000)
    
    brand = page.locator('.sidebar-brand-block').first
    if brand.count() > 0:
        print('Brand box:', brand.bounding_box())
    
    children = page.evaluate('''() => {
        const el = document.querySelector('[data-testid="stSidebarContent"]');
        if (!el) return [];
        return Array.from(el.children).map(c => ({
            tag: c.tagName,
            testid: c.getAttribute('data-testid'),
            className: c.className,
            box: c.getBoundingClientRect()
        }));
    }''')
    for ch in children:
        print(ch)
        
    page.screenshot(path='tests/screenshots/sidebar_new_check.png')
    print('Screenshot saved: tests/screenshots/sidebar_new_check.png')
    browser.close()
