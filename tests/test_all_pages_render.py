from playwright.sync_api import sync_playwright

def test_all_pages():
    with sync_playwright() as p:
        browser = p.chromium.launch()
        page = browser.new_page(viewport={"width": 1366, "height": 900})
        page.goto("http://localhost:8501")
        page.wait_for_selector('h1', timeout=15000)
        
        pages_to_test = [
            ("Ringkasan", "Ringkasan Penjualan"),
            ("Performa Menu", "Performa Menu"),
            ("Menu Sering Dibeli Bareng", "Market Basket Analysis"),
            ("Data", "Data Management"),
        ]
        
        for nav_text, expected_title in pages_to_test:
            print(f"Testing navigation to: {nav_text}")
            # Click on nav link
            link = page.locator(f'[data-testid="stSidebarNavLink"]:has-text("{nav_text}")')
            if link.count() > 0:
                link.first.click()
            else:
                print(f"Nav link {nav_text} not found!")
                
            page.wait_for_timeout(3000)
            
            # Check for Streamlit errors/exceptions
            errors = page.locator('.stException, [data-testid="stNotification"]').all_text_contents()
            clean_errors = [e for e in errors if "Error" in e or "Exception" in e or "Traceback" in e]
            if clean_errors:
                print(f"FAILED on {nav_text}! Errors found: {clean_errors}")
            else:
                print(f"SUCCESS on {nav_text}! No errors.")
                
            h1s = page.locator("h1").all_text_contents()
            print(f"  Current H1s: {h1s}")
            
        browser.close()

if __name__ == "__main__":
    test_all_pages()

