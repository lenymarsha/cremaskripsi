import pptx
from pptx import Presentation

prs = Presentation(r'C:\Users\ASUS\Downloads\Template PPT Skripsi.pptx')

for s_idx, slide in enumerate(prs.slides):
    print(f"\n================ SLIDE {s_idx+1} ================")
    for sh_idx, shape in enumerate(slide.shapes):
        print(f"Shape {sh_idx+1}: name='{shape.name}', type={shape.shape_type}")
        if shape.is_placeholder:
            ph = shape.placeholder_format
            print(f"  Placeholder: type={ph.type}, idx={ph.idx}")
        if shape.has_text_frame:
            tf = shape.text_frame
            print(f"  TextFrame margins: L={tf.margin_left/914400:.2f}, R={tf.margin_right/914400:.2f}, T={tf.margin_top/914400:.2f}, B={tf.margin_bottom/914400:.2f}")
            for p_idx, p in enumerate(tf.paragraphs):
                p_info = f"    P{p_idx+1}: '{p.text}' | align={p.alignment} | lvl={p.level}"
                for r in p.runs:
                    fn = r.font.name
                    fs = r.font.size.pt if r.font.size else 'None'
                    b = r.font.bold
                    c = r.font.color.rgb if r.font.color and r.font.color.type == 1 else 'None'
                    p_info += f" [run: '{r.text}' font={fn} sz={fs} b={b} c={c}]"
                print(p_info)
