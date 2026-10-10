import pptx
from pptx import Presentation
from pptx.enum.shapes import MSO_SHAPE_TYPE

prs = Presentation(r'C:\Users\ASUS\Downloads\Template PPT Skripsi.pptx')
print(f'Slide dimensions: {prs.slide_width/914400:.2f} x {prs.slide_height/914400:.2f} inches (16:9 widescreen)')

for s_idx, slide in enumerate(prs.slides):
    print(f'\n=== SLIDE {s_idx+1} (Layout: {slide.slide_layout.name}) ===')
    for sh_idx, shape in enumerate(slide.shapes):
        print(f'  Shape {sh_idx+1}: name="{shape.name}", type={shape.shape_type}, left={shape.left/914400:.2f}, top={shape.top/914400:.2f}, width={shape.width/914400:.2f}, height={shape.height/914400:.2f}')
        if shape.has_text_frame:
            for p_idx, p in enumerate(shape.text_frame.paragraphs):
                fonts = [r.font.name for r in p.runs if r.font.name]
                sizes = [r.font.size.pt for r in p.runs if r.font.size]
                colors = []
                for r in p.runs:
                    try:
                        if r.font.color and r.font.color.type == 1:
                            colors.append(str(r.font.color.rgb))
                        else:
                            colors.append('none')
                    except:
                        colors.append('err')
                print(f'    P{p_idx+1}: text="{p.text.strip()}", font={fonts}, size={sizes}, color={colors}')
        if shape.has_table:
            print(f'    TABLE: rows={len(shape.table.rows)}, cols={len(shape.table.columns)}')
