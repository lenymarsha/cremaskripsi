import docx

doc = docx.Document(r"C:\Users\ASUS\OneDrive\Documents\SKRIPSHIT\FINAL SKRIPSI\825230127_Leny Marshalina.docx")

def find_headings():
    print("Total paragraphs:", len(doc.paragraphs))
    print("Total tables:", len(doc.tables))
    for i, p in enumerate(doc.paragraphs):
        txt = p.text.strip()
        if any(txt.startswith(x) for x in ["BAB I", "BAB II", "BAB III", "1.1", "1.2", "1.3", "1.4", "1.5", "2.1", "2.2", "2.3", "3.1", "3.2", "3.3", "3.4", "3.5"]):
            print(f"P{i}: {txt[:80]}")

find_headings()
