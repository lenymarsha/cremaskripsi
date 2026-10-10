import pptx
from pptx import Presentation
from pptx.util import Inches, Pt
from pptx.dml.color import RGBColor
import os

prs = Presentation(r'C:\Users\ASUS\Downloads\Template PPT Skripsi.pptx')
layout1 = prs.slides[1].slide_layout

test_s = prs.slides.add_slide(layout1)

# Add the curve image to the back (or add first)
img_path = 'template_assets/slide_2_img_3.png'
if os.path.exists(img_path):
    pic = test_s.shapes.add_picture(img_path, Inches(5.69), Inches(-5.47), Inches(11.73), Inches(11.73))

# Set Title
title = test_s.shapes.title
title.text = "2. Latar Belakang Masalah"
title.left = Inches(0.92)
title.top = Inches(0.40)
title.width = Inches(11.5)
title.height = Inches(0.8)

for p in title.text_frame.paragraphs:
    p.font.name = "Arial"
    p.font.size = Pt(22)
    p.font.bold = True
    p.font.color.rgb = RGBColor(158, 27, 50) # Untar red

prs.save("test_out.pptx")
print("Saved test_out.pptx")
