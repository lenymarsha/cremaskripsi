import re
import sys
from pypdf import PdfReader

PDF_PATH = r"C:\Users\ASUS\Downloads\825230127_Leny Marshalina (2).pdf"

def find_numbers():
    reader = PdfReader(PDF_PATH)
    matches = []
    for idx, page in enumerate(reader.pages):
        text = page.extract_text() or ""
        text_lower = text.lower()
        if "apriori" in text_lower or "support" in text_lower or "menu mix" in text_lower:
            lines = [line.strip() for line in text.splitlines() if any(w in line.lower() for w in ["support", "confidence", "lift", "tuning", "0,", "0.", "%"])]
            if lines:
                matches.append(f"--- Page {idx+1} ---")
                matches.extend(lines)
                
    with open("tests/scratch/apriori_tuning_matches.txt", "w", encoding="utf-8") as f:
        f.write("\n".join(matches))
    print("Done writing matches to tests/scratch/apriori_tuning_matches.txt")

if __name__ == "__main__":
    find_numbers()
