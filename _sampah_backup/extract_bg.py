import pptx
from pptx import Presentation
from pptx.oxml.ns import qn

prs = Presentation(r'C:\Users\ASUS\Downloads\Template PPT Skripsi.pptx')

for s_idx in [0, 3]:
    slide = prs.slides[s_idx]
    # check blip in slide background
    bgPr = slide._element.xpath('.//p:bg/p:bgPr')
    print(f"Slide {s_idx+1} bgPr: {len(bgPr)}")
    blips = slide._element.xpath('.//p:bg//a:blip')
    print(f"Slide {s_idx+1} blips: {len(blips)}")
    for b_idx, blip in enumerate(blips):
        rId = blip.get(qn('r:embed'))
        img_part = slide.part.related_part(rId)
        fn = f'template_assets/bg_slide_{s_idx+1}_{b_idx+1}.jpg'
        with open(fn, 'wb') as f:
            f.write(img_part.blob)
        print(f"Saved background image: {fn}, size: {len(img_part.blob)} bytes")

