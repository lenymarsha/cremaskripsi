with open('thesis_extracted.txt', 'r', encoding='utf-8') as f:
    lines = f.readlines()

def show_lines(start_pat, end_pat, max_lines=60):
    recording = False
    count = 0
    print(f"\n>>> SECTION SEARCH: {start_pat} to {end_pat} <<<")
    for line in lines:
        if start_pat.lower() in line.lower():
            recording = True
        if recording:
            print(line, end='')
            count += 1
            if count >= max_lines:
                print("... [TRUNCATED] ...")
                break
            if end_pat and end_pat.lower() in line.lower() and count > 2:
                break

show_lines("1.1 Latar Belakang", "1.2 Rumusan Masalah")
show_lines("1.2 Rumusan Masalah", "1.3 Batasan Masalah")
show_lines("1.3 Batasan Masalah", "1.4 Tujuan")
show_lines("1.4 Tujuan", "1.5 Manfaat")
show_lines("Profil Mitra", "Kondisi Bisnis")
show_lines("Tabel 2.3", "Persamaan (2.10)")
show_lines("Gambar 2.8", "2.4")
show_lines("BAB 3", "DAFTAR PUSTAKA")
