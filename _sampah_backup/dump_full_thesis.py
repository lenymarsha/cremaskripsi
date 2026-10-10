import docx

doc = docx.Document(r"C:\Users\ASUS\OneDrive\Documents\SKRIPSHIT\FINAL SKRIPSI\825230127_Leny Marshalina.docx")

with open('thesis_extracted.txt', 'w', encoding='utf-8') as f:
    for i, p in enumerate(doc.paragraphs):
        txt = p.text.strip()
        if txt:
            f.write(f"P{i} [{p.style.name}]: {txt}\n")
    
    f.write("\n\n================ TABLES ================\n")
    for t_idx, t in enumerate(doc.tables):
        f.write(f"\n--- TABLE {t_idx+1} ({len(t.rows)} rows x {len(t.columns)} cols) ---\n")
        for r_idx, row in enumerate(t.rows):
            row_txt = [c.text.strip().replace('\n', ' ') for c in row.cells]
            f.write(f"  R{r_idx+1}: {' | '.join(row_txt)}\n")

print("Dumped full thesis to thesis_extracted.txt")
