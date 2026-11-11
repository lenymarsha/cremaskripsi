# tests/capture_all_pages.py
from playwright.sync_api import sync_playwright
from pathlib import Path

out_dir = Path("tests/screenshots")
out_dir.mkdir(parents=True, exist_ok=True)

PAGES_MAP = [
    ("Ringkasan", "overview"),
    ("Performa Menu", "menu_performance"),
    ("Sering Dibeli Bareng", "market_basket"),
    ("Data", "data_management"),
]

def capture_all():
    with sync_playwright() as p:
        browser = p.chromium.launch()
        page = browser.new_page(viewport={"width": 1366, "height": 950})

        # --- A. LIGHT MODE ---
        print("=== CAPTURING LIGHT MODE ===")
        page.goto("http://localhost:8501")
        page.wait_for_selector('h1', timeout=25000)
        page.wait_for_timeout(3000)

        for menu_name, slug in PAGES_MAP:
            print(f"Navigating to {menu_name} in Light mode...")
            nav_item = page.locator(f'[data-testid="stSidebar"] a:has-text("{menu_name}")').first
            if nav_item.count() > 0:
                nav_item.click()
                if slug == "data_management":
                    page.wait_for_selector('text=Unduh Laporan Excel', timeout=30000)
                    page.wait_for_timeout(2000)
                elif slug == "market_basket":
                    page.wait_for_selector('text=Tabel Pola Pembelian Menu', timeout=20000)
                    page.wait_for_timeout(2000)
                else:
                    page.wait_for_timeout(3500)
            page.screenshot(path=str(out_dir / f"{slug}_light.png"), full_page=True)
            print(f"Captured {slug}_light.png")

        # --- B. TOGGLE TO DARK MODE ---
        print("=== SWITCHING TO DARK MODE ===")
        dark_toggle = page.locator('.st-key-tema_gelap').first
        if dark_toggle.count() > 0:
            dark_toggle.click()
            page.wait_for_timeout(4000)

        for menu_name, slug in PAGES_MAP:
            print(f"Navigating to {menu_name} in Dark mode...")
            nav_item = page.locator(f'[data-testid="stSidebar"] a:has-text("{menu_name}")').first
            if nav_item.count() > 0:
                nav_item.click()
                if slug == "data_management":
                    page.wait_for_selector('text=Unduh Laporan Excel', timeout=30000)
                    page.wait_for_timeout(2000)
                elif slug == "market_basket":
                    page.wait_for_selector('text=Tabel Pola Pembelian Menu', timeout=20000)
                    page.wait_for_timeout(2000)
                else:
                    page.wait_for_timeout(3500)
            page.screenshot(path=str(out_dir / f"{slug}_dark.png"), full_page=True)
            print(f"Captured {slug}_dark.png")

        browser.close()
        print("=== ALL SCREENSHOTS CAPTURED SUCCESSFULLY ===")

if __name__ == "__main__":
    capture_all()
