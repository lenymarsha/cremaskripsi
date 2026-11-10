import re
from pypdf import PdfReader

PDF_PATH = r"C:\Users\ASUS\Downloads\825230127_Leny Marshalina (2).pdf"

def search_pdf():
    reader = PdfReader(PDF_PATH)
    print(f"Total pages: {len(reader.pages)}")
    
    keywords = [
        "menu engineering", "kasavana", "menu mix", "hurdle rate",
        "margin kontribusi", "apriori", "support", "confidence", "lift"
    ]
    
    results = {}
    for idx, page in enumerate(reader.pages):
        text = page.extract_text() or ""
        text_lower = text.lower()
        for kw in keywords:
            if kw in text_lower:
                results.setdefault(kw, []).append(idx + 1)
                
    for kw, pages in results.items():
        print(f"Keyword '{kw}': pages {pages[:15]}")

if __name__ == "__main__":
    search_pdf()

