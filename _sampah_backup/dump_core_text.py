import docx

doc = docx.Document(r"C:\Users\ASUS\OneDrive\Documents\SKRIPSHIT\FINAL SKRIPSI\825230127_Leny Marshalina.docx")

def print_range(start, end, label):
    print(f"\n=================== {label} (P{start} - P{end}) ===================")
    for i in range(start, min(end, len(doc.paragraphs))):
        txt = doc.paragraphs[i].text.strip()
        if txt:
            print(f"P{i}: {txt}")

print_range(115, 155, "BAB 1: Latar Belakang, Rumusan, Batasan, Tujuan")
print_range(320, 375, "BAB 2: Profil Mitra & KPI")
print_range(600, 660, "BAB 3: Rencana Implementasi / Timeline")

