with open('thesis_extracted.txt', 'r', encoding='utf-8') as f:
    text = f.read()

import re

def search_print(title, pattern, length=2000):
    print(f"\n=================== {title} ===================")
    m = re.search(pattern, text, re.DOTALL | re.IGNORECASE)
    if m:
        print(m.group(0)[:length])
    else:
        print("Not found")

search_print("KPI TABLE & FORMULAS", r"(Tabel 2\.3.*?)(Heading 3|Perancangan Skema|\Z)", 2500)
search_print("STAR SCHEMA & LDM", r"(Perancangan Skema Dimensional.*?)(Heading 3|Arsitektur Modul|\Z)", 2500)
search_print("MENU ENGINEERING & MBA", r"(Menu Engineering Matrix.*?)(Perancangan Key Performance|\Z)", 2500)
search_print("TIMELINE & JADWAL", r"(Rencana Waktu Pengembangan.*?)(DAFTAR PUSTAKA|\Z)", 2500)
