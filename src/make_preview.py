#!/usr/bin/env python3
"""Contact sheet: original sample photo + each Fuji look applied."""
import os
import sys

import numpy as np
from PIL import Image, ImageDraw

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from make_fuji_cubes import LOOKS, apply_look

SRC = os.path.expanduser("~/workspace/zve10-plugin-src/tools/DSC09999.JPG")
img = Image.open(SRC).convert("RGB")
img.thumbnail((480, 480))
base = np.asarray(img, dtype=float) / 255.0
h, w = base.shape[:2]
names = ["Original"] + list(LOOKS.keys())
cols = 4
rows = (len(names) + cols - 1) // cols
label_h = 22
sheet = Image.new("RGB", (cols * w, rows * (h + label_h)), (24, 24, 24))
draw = ImageDraw.Draw(sheet)
for i, name in enumerate(names):
    pixels = base if name == "Original" else apply_look(base.reshape(-1, 3), LOOKS[name]).reshape(h, w, 3)
    tile = Image.fromarray((np.clip(pixels, 0, 1) * 255).astype(np.uint8))
    x, y = (i % cols) * w, (i // cols) * (h + label_h)
    sheet.paste(tile, (x, y + label_h))
    draw.text((x + 8, y + 5), name.replace("Fuji_", ""), fill=(240, 240, 240))
out = os.path.join(os.path.dirname(os.path.abspath(__file__)), "preview_contact_sheet.jpg")
sheet.save(out, quality=88)
print("wrote", out, sheet.size)
