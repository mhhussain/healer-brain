"""sheet.py out.png img... : contact sheet with file names."""
import sys, os
from PIL import Image, ImageDraw
out, files = sys.argv[1], sys.argv[2:]
cols = 4 if len(files) > 2 else len(files)
rows = (len(files) + cols - 1) // cols
C = 512
s = Image.new("RGB", (cols * C, rows * C), (60, 60, 60))
for i, f in enumerate(files):
    im = Image.open(f).convert("RGB")
    im.thumbnail((C, C))
    s.paste(im, ((i % cols) * C, (i // cols) * C))
    ImageDraw.Draw(s).text(((i % cols) * C + 6, (i // cols) * C + 6), os.path.basename(os.path.dirname(f)) + "/" + os.path.basename(f), fill=(200, 0, 0))
s.save(out)
