import docx
from docx.oxml.ns import qn

doc = docx.Document(r"C:\Users\ASUS\OneDrive\Documents\SKRIPSHIT\FINAL SKRIPSI\825230127_Leny Marshalina.docx")

p_indices = [234, 330, 337, 340, 357, 428, 431, 451, 516, 523, 529, 534, 562, 604, 772, 775, 788]

for p_idx in p_indices:
    p = doc.paragraphs[p_idx]
    blips = p._element.xpath('.//a:blip')
    caption = doc.paragraphs[p_idx+1].text.strip() if p_idx+1 < len(doc.paragraphs) else ""
    for b in blips:
        rId = b.get(qn('r:embed'))
        rel = doc.part.rels[rId]
        target = rel.target_ref
        print(f"P{p_idx}: {target} -> '{caption}'")
