import pptx
from pptx import Presentation
from pptx.util import Inches, Pt
from pptx.dml.color import RGBColor

prs = Presentation(r'C:\Users\ASUS\Downloads\Template PPT Skripsi.pptx')
print(f"Initial slides: {len(prs.slides)}")

# In python-pptx, slide layouts available in prs.slide_layouts:
# Layout 0: Title Slide
# Layout 1: Title and Content
# Layout 6: Blank

# Let's see how prs.slides[1] is constructed
s2 = prs.slides[1]
print("Slide 2 layout name:", s2.slide_layout.name)

# Adding a slide with layout 1:
new_s = prs.slides.add_slide(s2.slide_layout)
print(f"New slide added, total slides: {len(prs.slides)}")

# Check if new_s has the background and footer
print("New slide shapes:", len(new_s.shapes))
for sh in new_s.shapes:
    print(f"  Shape: {sh.name}, type={sh.shape_type}")

