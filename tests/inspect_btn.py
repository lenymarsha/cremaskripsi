from playwright.sync_api import sync_playwright

with sync_playwright() as p:
    browser = p.chromium.launch()
    page = browser.new_page()
    page.goto('http://localhost:8501')
    page.wait_for_timeout(4000)
    page.locator('.st-key-tema_gelap').click()
    page.wait_for_timeout(2000)
    
    # Check if [data-testid="stPopoverButton"] is in document styles
    res = page.evaluate('''() => {
        let texts = [];
        for (let s of document.querySelectorAll("style")) {
            if (s.textContent.includes("stPopoverButton")) {
                texts.push(s.textContent.slice(0, 300));
            }
        }
        return texts;
    }''')
    print('Styles containing stPopoverButton count:', len(res))
    for t in res:
        print('--- STYLE CHUNK ---')
        print(t)
    browser.close()
