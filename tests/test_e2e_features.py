import asyncio
import os
from playwright.async_api import async_playwright

async def run_full_suite():
    os.makedirs("tests/screenshots", exist_ok=True)
    async with async_playwright() as p:
        browser = await p.chromium.launch(headless=True)
        context = await browser.new_context(viewport={"width": 1440, "height": 900})
        page = await context.new_page()

        print("--- 1. Testing Homepage / Ringkasan (Default State: Semua) ---")
        await page.goto("http://localhost:8501", wait_until="networkidle")
        await page.wait_for_timeout(2000)
        
        # Verify default numbers
        text_content = await page.content()
        assert "192.212.010" in text_content, "Total revenue Rp 192.212.010 should be present"
        assert "7.933" in text_content, "Transactions 7.933 should be present"
        assert "24.229" in text_content, "AOV Rp 24.229 should be present"
        assert "15.226" in text_content, "Items sold 15.226 should be present"
        print("  ✓ Full dataset default metrics verified successfully!")
        await page.screenshot(path="tests/screenshots/test_1_default_ringkasan.png")

        print("--- 2. Testing Filter: Preset 'Bulan Lalu' (Single Month Delta Comparison) ---")
        bulan_lalu_btn = page.locator('button:has-text("Bulan Lalu")').first
        await bulan_lalu_btn.click()
        await page.wait_for_timeout(3000)

        bl_content = await page.content()
        assert "192.212.010" not in bl_content, "Revenue should update away from full total"
        assert ("badge" in bl_content or "vs bulan lalu" in bl_content or "↑" in bl_content or "↓" in bl_content), "Delta badge should appear for single month comparison"
        print("  ✓ Filter 'Bulan Lalu' updated revenue & rendered delta comparison!")
        await page.screenshot(path="tests/screenshots/test_2_bulan_lalu.png")

        print("--- 3. Testing Reset to 'Semua' Preset ---")
        semua_btn = page.locator('button:has-text("Semua")').first
        await semua_btn.click()
        await page.wait_for_timeout(3000)
        reset_content = await page.content()
        assert "192.212.010" in reset_content, "Revenue should restore to Rp 192.212.010"
        print("  ✓ Reset to 'Semua' restored full dataset metrics!")

        print("--- 4. Testing Navigation: Performa Menu ---")
        await page.locator('section[data-testid="stSidebar"] a:has-text("Performa Menu")').first.click()
        await page.wait_for_timeout(3000)
        menu_content = await page.content()
        assert "Andalan" in menu_content
        assert "Menu Terlaris" in menu_content or "Peta Profitabilitas" in menu_content
        print("  ✓ Performa Menu loaded with quadrants & matrices!")
        await page.screenshot(path="tests/screenshots/test_4_performa_menu.png")

        print("--- 5. Testing Navigation: Sering Dibeli Bareng ---")
        await page.locator('section[data-testid="stSidebar"] a:has-text("Sering Dibeli Bareng")').first.click()
        await page.wait_for_timeout(3000)
        mba_content = await page.content()
        assert "Paket yang Bisa Ditawarkan" in mba_content
        assert "Tabel Pola Pembelian Menu" in mba_content
        print("  ✓ Sering Dibeli Bareng loaded with 3-pack recommendations & table!")
        await page.screenshot(path="tests/screenshots/test_5_sering_dibeli_bareng.png")

        print("--- 6. Testing Navigation: Data & Excel Export ---")
        await page.locator('section[data-testid="stSidebar"] a:has-text("Data")').first.click()
        await page.wait_for_timeout(4000)
        data_content = await page.content()
        assert "Unggah Data Transaksi Penjualan" in data_content
        assert "Ekspor Laporan Excel" in data_content
        print("  ✓ Data Management loaded!")
        
        # Verify download button
        download_btn = page.locator('button:has-text("Unduh Laporan Excel")').first
        await download_btn.wait_for(state="visible", timeout=15000)
        print("  ✓ Excel download button is ready and clickable!")
        await page.screenshot(path="tests/screenshots/test_6_data_page.png")

        # Test actual download trigger
        async with page.expect_download() as download_info:
            await download_btn.click()
        download = await download_info.value
        save_path = os.path.abspath("tests/downloaded_report.xlsx")
        await download.save_as(save_path)
        assert os.path.exists(save_path) and os.path.getsize(save_path) > 1000, "Downloaded Excel file should be non-empty"
        print(f"  ✓ Excel file successfully downloaded: {save_path} ({os.path.getsize(save_path)} bytes)")

        await browser.close()
        print("\n==============================================")
        print("ALL INTERACTION & BACKEND TESTS PASSED 100%!")
        print("==============================================")

if __name__ == "__main__":
    asyncio.run(run_full_suite())
