from playwright.sync_api import sync_playwright

with sync_playwright() as p:
    browser = p.chromium.launch()
    page = browser.new_page(viewport={'width': 1366, 'height': 950})
    page.goto('http://localhost:8501')
    page.wait_for_selector('[data-testid="stSidebar"]', timeout=15000)
    page.locator('a:has-text("Performa Menu")').first.click()
    page.wait_for_selector('[data-testid="stDataFrame"]', timeout=15000)
    page.wait_for_timeout(2000)
    
    parent_info = page.evaluate('''() => {
        const btn = document.querySelector('[data-testid="stBaseButton-elementToolbar"]');
        if (!btn) return null;
        let cur = btn;
        const chain = [];
        while (cur && cur.getAttribute('data-testid') !== 'stDataFrame') {
            chain.push({
                tag: cur.tagName,
                testid: cur.getAttribute('data-testid'),
                className: cur.className
            });
            cur = cur.parentElement;
        }
        return chain;
    }''')
    print('Parent chain:', parent_info)
    browser.close()
