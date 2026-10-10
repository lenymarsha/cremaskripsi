import win32com.client
import os

ppt_app = win32com.client.Dispatch("PowerPoint.Application")
# ppt_app.Visible = True
abs_path = os.path.abspath(r'C:\Users\ASUS\Downloads\Template PPT Skripsi.pptx')
presentation = ppt_app.Presentations.Open(abs_path, WithWindow=False)

os.makedirs('template_slides_png', exist_ok=True)
for i, slide in enumerate(presentation.Slides):
    out_path = os.path.abspath(f'template_slides_png/slide_{i+1}.png')
    slide.Export(out_path, "PNG", 1920, 1080)
    print(f"Exported slide {i+1} to {out_path}")

presentation.Close()
ppt_app.Quit()
