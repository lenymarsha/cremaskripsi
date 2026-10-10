import pptx
from pptx import Presentation
import os

prs = Presentation(r'C:\Users\ASUS\Downloads\Template PPT Skripsi.pptx')
os.makedirs('template_assets', exist_ok=True)

img_idx = 0
for s_idx, slide in enumerate(prs.slides):
    for sh_idx, shape in enumerate(slide.shapes):
        if shape.shape_type == pptx.enum.shapes.MSO_SHAPE_TYPE.PICTURE:
            img_idx += 1
            ext = 'png' if 'png' in shape.image.content_type else 'jpg'
            fn = f'template_assets/slide_{s_idx+1}_img_{sh_idx+1}.{ext}'
            with open(fn, 'wb') as f:
                f.write(shape.image.blob)
            print(f"Saved {fn} (shape: {shape.name}, left={shape.left/914400:.2f}, top={shape.top/914400:.2f}, w={shape.width/914400:.2f}, h={shape.height/914400:.2f})")

# Also check slide background of each slide
for s_idx, slide in enumerate(prs.slides):
    bg = slide.background
    fill = bg.fill
    print(f"Slide {s_idx+1} fill type: {fill.type}")
