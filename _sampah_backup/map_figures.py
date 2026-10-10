import docx

doc = docx.Document(r"C:\Users\ASUS\OneDrive\Documents\SKRIPSHIT\FINAL SKRIPSI\825230127_Leny Marshalina.docx")

img_map = []
for i, p in enumerate(doc.paragraphs):
    txt = p.text.strip()
    if 'Gambar ' in txt or 'Lampiran ' in txt:
        img_map.append((i, txt))

for item in img_map:
    print(f"P{item[0]}: {item[1]}")
