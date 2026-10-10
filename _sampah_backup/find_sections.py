import docx

doc = docx.Document(r"C:\Users\ASUS\OneDrive\Documents\SKRIPSHIT\FINAL SKRIPSI\825230127_Leny Marshalina.docx")

for i, p in enumerate(doc.paragraphs):
    txt = p.text.strip()
    if 0 < len(txt) < 100:
        if any(w in txt.lower() for w in ['bab ', 'latar belakang', 'rumusan', 'tujuan', 'batasan', 'profil', 'crema', 'metodologi', 'jadwal', 'timeline', 'kpi', 'star schema', 'arsitektur']):
            print(f"P{i} [{p.style.name}]: {txt}")
