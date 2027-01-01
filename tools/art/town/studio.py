# studio.py: readies painted tiles from an image model for the town.
#
#   python tools/art/town/studio.py FOLDER_OF_PNGS [OUT_FOLDER]
#
# The game tints every surface itself and takes what is dark in a floor to be the gaps, where water
# and silt lie. So each painting is brought to the same middle grey with a little of its own colour
# left, its gaps are made dark whatever colour they were painted, and its contrast is set. Broad
# light and dark patches are evened out, since those are what the eye catches repeating. The results
# go in tools/art/town/painted, and textures.py uses whatever is there in place of its own tiles.
#
# Ten were tried. The brick and the silt were not kept: seen from behind the hero, the brick's courses
# blurred into each other on the Bonded Store's floor, and the silt's ripples made stripes across the
# yards. Their settings are still here, for a better painting of either.
import os
import sys

import numpy as np
from PIL import Image

OUT = 512
HERE = os.path.dirname(os.path.abspath(__file__))

# colour: how much of its own is left. contrast: the spread of light and dark to end with.
# gaps: which pixels are between the stones, and how dark they go. turn: laid the other way in the game.
# courses: laid in rows from left to right.
WANT = {
    "cobble": {"colour": 0.30, "contrast": 0.125, "gaps": ("yellow", 0.30)},
    "flags": {"colour": 0.45, "contrast": 0.105, "gaps": ("green", 0.45), "courses": True},
    "ashlar": {"colour": 0.30, "contrast": 0.115, "courses": True},
    "brick": {"colour": 0.35, "contrast": 0.130, "gaps": ("grey", 0.42)},
    "deck": {"colour": 0.30, "contrast": 0.165, "courses": True},
    "boards": {"colour": 0.35, "contrast": 0.125, "courses": True},
    "planks": {"colour": 0.40, "contrast": 0.145, "turn": True},
    "plaster": {"colour": 0.50, "contrast": 0.075},
    "shingle": {"colour": 0.45, "contrast": 0.145},
    "silt": {"colour": 0.35, "contrast": 0.060},
}

LEFT_OUT = ["brick", "silt"]


def soft(a, r):
    """Blurred, going round the edges so that the tile still repeats."""
    f = [np.fft.fftfreq(n)[:, None] if k == 0 else np.fft.fftfreq(n)[None] for k, n in enumerate(a.shape)]
    return np.fft.ifft2(np.fft.fft2(a) * np.exp(-2 * (np.pi * r) ** 2 * (f[0] ** 2 + f[1] ** 2))).real


def step(lo, hi, v):
    t = np.clip((v - lo) / (hi - lo), 0, 1)
    return t * t * (3 - 2 * t)


def ready(img, colour, contrast, gaps=None, turn=False, courses=False):
    a = np.asarray(img.convert("RGB")).astype(float) / 255
    grey = a @ np.array([0.30, 0.59, 0.11])
    mask = np.zeros(grey.shape)
    if gaps:
        kind, dark = gaps
        r, g, b = a[..., 0], a[..., 1], a[..., 2]
        if kind == "yellow":
            mask = step(-0.02, 0.10, r - b)
        elif kind == "grey":
            mask = step(0.24, 0.10, r - b) * step(0.35, 0.5, grey)
        elif kind == "green":
            mask = step(0.01, 0.08, g - r)
        mask = soft(mask, 2)
    # even out the broad patches, among the stones alone
    here = 1 - mask * 0.9
    broad = soft(grey * here, 110) / np.maximum(soft(here, 110), 0.05)
    a = a * (1 - 0.75 + 0.75 * (grey * here).sum() / here.sum() / broad)[..., None]
    grey = a @ np.array([0.30, 0.59, 0.11])
    # its colour against its own average, not against grey
    own = a / np.maximum(grey, 0.02)[..., None]
    own = own / (own * here[..., None]).sum((0, 1)) * here.sum()
    v = grey
    mean = (v * here).sum() / here.sum()
    spread = np.sqrt(((v - mean) ** 2 * here).sum() / here.sum())
    v = (v - mean) * min(contrast / spread, 2.0) + 0.5
    if gaps:
        v = v * (1 - mask) + mask * (v * 0.45 * gaps[1] + gaps[1] * 0.28)
    out = np.clip(v, 0.02, 1)[..., None] * (1 + (np.clip(own, 0.4, 1.8) - 1) * colour * (1 - mask[..., None] * 0.6))
    im = Image.fromarray((np.clip(out, 0, 1) * 255).astype(np.uint8))
    if turn:
        im = im.transpose(Image.ROTATE_90)
    if courses:
        # the edge goes along a gap between two courses, so that the floor can slide one tile past the next
        b = np.asarray(im).astype(float)
        rows = b.mean((1, 2))
        rows = rows + np.roll(rows, 1) + np.roll(rows, -1)
        im = Image.fromarray(np.roll(np.asarray(im), -int(rows.argmin()), 0))
    return im.resize((OUT, OUT), Image.LANCZOS)


if __name__ == "__main__":
    out = sys.argv[2] if len(sys.argv) > 2 else os.path.join(HERE, "painted")
    os.makedirs(out, exist_ok=True)
    for name, how in WANT.items():
        if name in LEFT_OUT and len(sys.argv) < 3:
            continue
        src = os.path.join(sys.argv[1], name + ".png")
        if os.path.exists(src):
            ready(Image.open(src), **how).save(os.path.join(out, name + ".png"))
            print(name)
