# tests/run_responsive_and_benchmarks.py
# Pengujian responsif lintas viewport dan benchmark waktu render tiap halaman dengan Playwright.

import os
import subprocess
import sys
import time
from pathlib import Path
from playwright.sync_api import sync_playwright

SCREENSHOT_DIR = Path("tests/screenshots")
SCREENSHOT_DIR.mkdir(parents=True, exist_ok=True)

VIEWPORT_WIDTHS = [1920, 1440, 1024, 768, 390]
VIEWPORT_HEIGHT = 900
PORT = 8599
BASE_URL = f"http://localhost:{PORT}"


def start_streamlit_server():
    """Menjalankan server Streamlit lokal untuk pengujian headless."""
    cmd = [
        sys.executable, "-m", "streamlit", "run", "app.py",
        f"--server.port={PORT}",
        "--server.headless=true",
        "--browser.gatherUsageStats=false"
    ]
    proc = subprocess.Popen(cmd, stdout=subprocess.PIPE, stderr=subprocess.PIPE)
    return proc


def wait_for_server(url, timeout=30):
    """Menunggu server Streamlit aktif dan merespons permintaan HTTP."""
    import urllib.request
    start = time.time()
    while time.time() - start < timeout:
        try:
            with urllib.request.urlopen(f"{url}/_stcore/health") as resp:
                if resp.status == 200:
                    return True
        except Exception:
            time.sleep(1)
    return False


def run_tests():
    print("Memulai server Streamlit untuk pengujian Playwright...")
    server_proc = start_streamlit_server()
    try:
        is_ready = wait_for_server(BASE_URL)
        if not is_ready:
            print("Gagal memulai server Streamlit dalam batas waktu.")
            return False

        print("Server Streamlit aktif! Memulai pengujian responsif dan benchmark...")

        page_configs = [
            {"name": "Overview", "selector_text": "Overview"},
            {"name": "Menu_Performance", "selector_text": "Menu Performance"},
            {"name": "Market_Basket_Analysis", "selector_text": "Market Basket Analysis"},
            {"name": "Data_Management", "selector_text": "Data Management"}
        ]

        results = []

        with sync_playwright() as p:
            browser = p.chromium.launch(headless=True)
            page = browser.new_page(viewport={"width": 1920, "height": VIEWPORT_HEIGHT})

            # Buka halaman utama pertama kali untuk menghangatkan cache
            page.goto(BASE_URL, wait_until="networkidle")
            page.wait_for_timeout(2000)

            for cfg in page_configs:
                p_name = cfg["name"]
                link_text = cfg["selector_text"]
                print(f"\n--- Menguji Halaman: {link_text} ---")

                # Pastikan viewport kembali ke 1920px agar sidebar terbuka penuh
                page.set_viewport_size({"width": 1920, "height": VIEWPORT_HEIGHT})
                page.wait_for_timeout(500)

                # Klik navigasi halaman
                t0 = time.time()
                nav_link = page.locator(f'[data-testid="stSidebarNav"] >> text="{link_text}"')
                if nav_link.count() > 0:
                    nav_link.first.click()
                else:
                    # Fallback jika sudah berada di halaman tersebut
                    pass

                # Tunggu rendering selesai
                page.wait_for_load_state("networkidle")
                page.wait_for_timeout(1000)
                render_duration = time.time() - t0

                print(f"Waktu render ({p_name}): {render_duration:.2f} detik")

                # Pengujian lintas viewport
                viewport_overflows = {}
                for w in VIEWPORT_WIDTHS:
                    page.set_viewport_size({"width": w, "height": VIEWPORT_HEIGHT})
                    page.wait_for_timeout(800)

                    # Periksa apakah ada horizontal scroll overflow pada halaman utama
                    # Mengabaikan container internal tabel yang memang didesain scrollable
                    has_h_scroll = page.evaluate("""() => {
                        const root = document.querySelector('.stApp') || document.documentElement;
                        return (root.scrollWidth - window.innerWidth) > 2;
                    }""")

                    viewport_overflows[w] = has_h_scroll

                    # Ambil screenshot
                    shot_path = SCREENSHOT_DIR / f"{p_name}_{w}px.png"
                    page.screenshot(path=str(shot_path), full_page=True)
                    print(f"  Viewport {w}px -> Screenshot disimpan ({shot_path.name}), Horizontal Overflow: {has_h_scroll}")

                results.append({
                    "page": link_text,
                    "render_time": render_duration,
                    "overflows": viewport_overflows
                })

            browser.close()

        print("\n================ RINGKASAN BENCHMARK & RESPONSIF ================")
        print(f"{'Halaman':<25} | {'Render Time':<12} | {'390px Overflow':<15} | {'Status'}")
        print("-" * 70)
        for r in results:
            ov390 = "TIDAK ADA" if not r["overflows"][390] else "ADA OVERFLOW"
            status = "LULUS (< 3s)" if r["render_time"] < 3.0 and not r["overflows"][390] else "PERIKSA"
            print(f"{r['page']:<25} | {r['render_time']:.2f} detik    | {ov390:<15} | {status}")
        print("=================================================================\n")

        return True

    finally:
        print("Menghentikan server Streamlit...")
        server_proc.terminate()
        try:
            server_proc.wait(timeout=5)
        except Exception:
            server_proc.kill()


if __name__ == "__main__":
    run_tests()
