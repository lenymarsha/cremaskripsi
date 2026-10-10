import docx
from docx.oxml import parse_xml
from docx.oxml.ns import nsdecls, qn

doc = docx.Document(r"C:\Users\ASUS\OneDrive\Documents\SKRIPSHIT\FINAL SKRIPSI\825230127_Leny Marshalina.docx")

# In docx, each inline picture has an r:embed attribute pointing to a relationship
for i, p in enumerate(doc.paragraphs):
    blips = p._element.xpath('.//a:blip')
    if blips:
        for b in blips:
            rId = b.get(qn('r:embed'))
            try:
                target = doc.part.related_part(rId).partname
                # also get text of paragraph or previous/next paragraph
                prev_text = doc.paragraphs[i-1].text.strip() if i > 0 else ""
                curr_text = p.text.strip()
                next_text = doc.paragraphs[i+1].text.strip() if i+1 < len(doc.paragraphs) else ""
                print(f"P{i}: target={target} | caption='{curr_text or next_text or prev_text}'")
            except Exception as e:
                print(f"P{i}: {e}")
