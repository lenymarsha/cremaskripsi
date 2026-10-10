import pptx
from pptx import Presentation

prs = Presentation(r'C:\Users\ASUS\Downloads\Template PPT Skripsi.pptx')

print("Slide Master Layouts:")
for idx, layout in enumerate(prs.slide_layouts):
    print(f"  Layout {idx}: {layout.name}")

print("\nInspecting Slide 2 and 3 images/backgrounds:")
for s_idx in [1, 2]:
    slide = prs.slides[s_idx]
    print(f"\nSlide {s_idx+1}:")
    for shape in slide.shapes:
        print(f"  Shape: {shape.name}, type: {shape.shape_type}")
        if shape.shape_type == pptx.enum.shapes.MSO_SHAPE_TYPE.PICTURE:
            print(f"    Picture format: {shape.image.content_type}, size: {len(shape.image.blob)} bytes")

# Also check slide master shapes
print("\nSlide Master shapes:")
for sm in prs.slide_masters:
    print(f"Master: {sm}")
    for sh in sm.shapes:
        print(f"  Master shape: {sh.name}, type: {sh.shape_type}")

