"""Paints over the likenesses that game/tests/tools/portraits.gd takes, in the manner of the icons.

    python tools/art/ui/portraits.py build/portraits game/assets/ui/portraits
"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from icon_kit import finish

src, out = sys.argv[1], sys.argv[2]
for f in sorted(os.listdir(src)):
    if f.endswith('.png'):
        name = f[:-4]
        finish(os.path.join(src, f), os.path.join(out, f), open(os.path.join(src, name + '.txt')).read().strip(), sum(map(ord, name)))
