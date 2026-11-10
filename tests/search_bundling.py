from pypdf import PdfReader

PDF_PATH = r"C:\Users\ASUS\Downloads\825230127_Leny Marshalina (2).pdf"

def search_text():
    reader = PdfReader(PDF_PATH)
    matches = []
    for idx, page in enumerate(reader.pages):
        text = page.extract_text() or ""
        text_lower = text.lower()
        if any(w in text_lower for w in ["mie", "paket", "bundling", "pisang", "kacang"]):
            lines = [l.strip() for l in text.splitlines() if any(w in l.lower() for w in ["mie", "bundling", "paket", "kombinasi", "lift", "aturan", "promo"])]
            if lines:
                matches.append(f"--- Page {idx+1} ---")
                matches.extend(lines[:10])
                
    with open("tests/scratch/thesis_bundling_search.txt", "w", encoding="utf-8") as f:
        f.write("\n".join(matches))
    print("Done writing to tests/scratch/thesis_bundling_search.txt")

if __name__ == "__main__":
    search_text()

