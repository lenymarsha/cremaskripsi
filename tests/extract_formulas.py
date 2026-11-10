from pypdf import PdfReader
from pathlib import Path

PDF_PATH = r"C:\Users\ASUS\Downloads\825230127_Leny Marshalina (2).pdf"

def extract_pages(pages, output_file):
    reader = PdfReader(PDF_PATH)
    out = []
    for p in pages:
        out.append(f"\n{'='*30} PAGE {p} {'='*30}\n")
        text = reader.pages[p - 1].extract_text() or ""
        out.append(text)
    
    Path("tests/scratch").mkdir(exist_ok=True, parents=True)
    with open(output_file, "w", encoding="utf-8") as f:
        f.write("\n".join(out))
    print(f"Written to {output_file}")

if __name__ == "__main__":
    extract_pages([22, 23, 24, 25, 26, 27, 28, 38, 39, 40, 51, 52, 58, 59, 63, 64], "tests/scratch/thesis_theory_and_results.txt")
