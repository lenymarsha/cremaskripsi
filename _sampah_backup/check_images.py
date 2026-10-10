import os
from PIL import Image

for fn in sorted(os.listdir('template_assets')):
    fp = os.path.join('template_assets', fn)
    if os.path.isfile(fp):
        try:
            im = Image.open(fp)
            print(f"{fn}: size={im.size}, format={im.format}, mode={im.mode}")
        except Exception as e:
            print(f"{fn}: {e}")
