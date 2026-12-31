"""face.py out.png model.glb : close look at the head, front and three-quarter."""
import sys
from PIL import Image
here = sys.argv[0].rsplit("/", 1)[0]
exec(open(here + "/render.py").read().split("out, files")[0])
p = load(sys.argv[2])
s = Image.new("RGB", (1000, 500))
for i, yaw in enumerate([0, -0.7]):
    s.paste(view(p, yaw, 0, 1500).crop((500, 0, 1000, 500)), (i * 500, 0))
s.save(sys.argv[1])
