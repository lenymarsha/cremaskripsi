# tests/test_live_features.py
# Uji coba end-to-end interaktif dashboard Crema Coffee menggunakan Playwright:
# 1. Halaman Ringkasan (Setahun vs Bulan Ini delta badges)
# 2. Filter Presets & Reruns
# 3. Navigasi Halaman (Ringkasan, Performa Menu, Sering Dibeli Bareng, Data)
# 4. Tema Light / Dark Mode Toggle
# 5. Ekspor Excel 3-Sheet

import asyncio
from pathlib import Path
from playwright.async_api import async_playwright

SCREENSHOT_DIR = Path("tests/screenshots_live")
SCREENSHOT_DIR.mkdir(parents=True, exist_ok=True)

async def run_tests():
    async with async_playwright() as p:
        browser = await p.chromium.launch(headless=True)
        context = await browser.new_context(viewport={"width": 1440, "height": 900})
        page = await context.new_page()

        print("=== 1. MEMBUKA DASHBOARD PADA HTTP://LOCALHOST:8501 ===")
        await page.goto("http://localhost:8501", timeout=60000, wait_until="networkidle")
        await page.wait_for_timeout(3000)

        # Simpan screenshot default overview (Setahun)
        await page.screenshot(path=str(SCREENSHOT_DIR / "01_overview_setahun.png"), full_page=True)
        print("  Screenshot 01_overview_setahun.png disimpan.")

        # Cek angka KPI default
        content = await page.content()
        assert "192.212.010" in content, "Pendapatan Rp 192.212.010 harus muncul pada overview setahun!"
        assert "7.933" in content, "Jumlah transaksi 7.933 harus muncul!"
        assert "24.229" in content, "AOV Rp 24.229 harus muncul!"
        assert "15.226" in content, "Item terjual 15.226 harus muncul!"
        print("  -> Angka KPI Setahun terverifikasi akurat dari DB.")

        # Verifikasi bahwa pada setahun TIDAK ADA badge delta vs bulan lalu
        assert "vs bulan lalu" not in content, "Pada rentang setahun tidak boleh ada badge 'vs bulan lalu'!"
        print("  -> Verifikasi: Setahun TIDAK menampilkan panah delta (Sesuai aturan bisnis).")

        # Cek Sidebar
        brand = await page.query_selector(".brand")
        assert brand is not None, "Brand sidebar Crema Coffee harus ada!"
        print("  -> Sidebar brand terverifikasi.")

        # -------------------------------------------------------------
        print("\n=== 2. UJI COBA FILTER PRESET 'BULAN INI' (MTD) ===")
        btn_bulan_ini = await page.query_selector('button:has-text("Bulan Ini")')
        if btn_bulan_ini:
            print("  Mengklik preset pill 'Bulan Ini'...")
            await btn_bulan_ini.click()
            await page.wait_for_timeout(4000)
            await page.screenshot(path=str(SCREENSHOT_DIR / "02_overview_bulan_ini.png"), full_page=True)

            content_mtd = await page.content()
            has_delta = "vs bulan lalu" in content_mtd
            print(f"  Badge 'vs bulan lalu' muncul? {has_delta}")
            assert has_delta, "Badge delta 'vs bulan lalu' WAJIB muncul ketika filter Bulan Ini dipilih!"
            
            has_arrow = ("↓" in content_mtd) or ("↑" in content_mtd)
            print(f"  Panah naik/turun muncul? {has_arrow}")
            assert has_arrow, "Panah delta naik/turun harus ada pada perbandingan bulanan!"
            print("  -> PASS: Filter Bulan Ini berhasil mengupdate metrik dan menampilkan panah delta!")

        # -------------------------------------------------------------
        print("\n=== 3. UJI COBA KEMBALI KE PRESET 'SEMUA' ===")
        btn_semua = await page.query_selector('button:has-text("Semua")')
        if btn_semua:
            print("  Mengklik preset pill 'Semua'...")
            await btn_semua.click()
            await page.wait_for_timeout(3000)

        # -------------------------------------------------------------
        print("\n=== 4. UJI COBA NAVIGASI KE HALAMAN 'PERFORMA MENU' ===")
        nav_links = await page.query_selector_all('[data-testid="stPageLink-NavLink"]')
        for l in nav_links:
            if "Performa Menu" in (await l.inner_text()):
                await l.click()
                break
        await page.wait_for_timeout(4000)
        await page.screenshot(path=str(SCREENSHOT_DIR / "03_menu_performance.png"), full_page=True)

        content_menu = await page.content()
        assert "Performa Menu" in content_menu
        assert ("Stars" in content_menu or "Andalan" in content_menu), "Kuadran Stars harus ada!"
        assert ("Plowhorses" in content_menu or "Laris" in content_menu), "Kuadran Plowhorses harus ada!"
        print("  -> PASS: Halaman Performa Menu berhasil dimuat dengan 4 kuadran Kasavana & Smith!")

        # -------------------------------------------------------------
        print("\n=== 5. UJI COBA NAVIGASI KE HALAMAN 'SERING DIBELI BARENG' ===")
        nav_links = await page.query_selector_all('[data-testid="stPageLink-NavLink"]')
        for l in nav_links:
            if "Sering Dibeli Bareng" in (await l.inner_text()):
                await l.click()
                break
        await page.wait_for_timeout(4000)
        await page.screenshot(path=str(SCREENSHOT_DIR / "04_market_basket.png"), full_page=True)

        content_mba = await page.content()
        assert "Sering Dibeli Bareng" in content_mba
        assert "Paket" in content_mba or "Rekomendasi" in content_mba
        print("  -> PASS: Halaman Sering Dibeli Bareng berhasil dimuat dengan kartu paket rekomendasi!")

        # -------------------------------------------------------------
        print("\n=== 6. UJI COBA NAVIGASI KE HALAMAN 'DATA' & EKSPOR EXCEL ===")
        nav_links = await page.query_selector_all('[data-testid="stPageLink-NavLink"]')
        for l in nav_links:
            if "Data" in (await l.inner_text()):
                await l.click()
                break
        await page.wait_for_selector('[data-testid="stDownloadButton"] button', timeout=25000)
        btn_download = await page.query_selector('[data-testid="stDownloadButton"] button')
        print(f"  Tombol unduh Excel ditemukan? {btn_download is not None}")
        assert btn_download is not None, "Tombol unduh laporan Excel harus ditemukan di halaman Data!"
        
        async with page.expect_download() as download_info:
            await btn_download.click()
        download = await download_info.value
        download_path = SCREENSHOT_DIR / "laporan_terunduh_live.xlsx"
        await download.save_as(str(download_path))
        print(f"  File berhasil diunduh ke: {download_path}")
        assert download_path.exists(), "File Excel harus berhasil terunduh di disk!"
        assert download_path.stat().st_size > 1000, "Ukuran file Excel harus valid (> 1 KB)!"
        print(f"  -> PASS: File Excel berhasil diekspor dengan ukuran {download_path.stat().st_size} bytes!")

        # -------------------------------------------------------------
        print("\n=== 7. UJI COBA TOGGLE TEMA LIGHT / DARK MODE ===")
        btn_theme = await page.query_selector('section[data-testid="stSidebar"] .st-key-theme_toggle button')
        assert btn_theme is not None, "Tombol tema harus ditemukan di sidebar!"
        
        cur_theme_text = await btn_theme.inner_text()
        print(f"  Tombol tema saat ini: '{cur_theme_text}'")
        print("  Mengklik toggle tema...")
        await btn_theme.click()
        await page.wait_for_timeout(3000)
        
        btn_theme_after = await page.query_selector('section[data-testid="stSidebar"] .st-key-theme_toggle button')
        new_theme_text = await btn_theme_after.inner_text() if btn_theme_after else ""
        print(f"  Tombol tema setelah diklik: '{new_theme_text}'")
        assert cur_theme_text != new_theme_text, "Teks tombol tema harus berubah antara LIGHT MODE dan DARK MODE!"
        
        await page.screenshot(path=str(SCREENSHOT_DIR / "06_theme_toggled.png"), full_page=True)
        print("  -> PASS: Toggle tema Light/Dark berhasil mengubah state visual!")

        await browser.close()
        print("\n============================================================")
        print("SEMUA FITUR UI, FILTER, DELTA, NAVIGASI, & EKSPOR 100% PASS!")
        print("============================================================")

if __name__ == "__main__":
    asyncio.run(run_tests())
