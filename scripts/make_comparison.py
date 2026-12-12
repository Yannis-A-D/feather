"""Pillow vs Feather edge quality: the same shapes drawn by both, then a crop zoomed 6x.

Writes assets/comparison_feather_vs_pillow.png. Run: python scripts/make_comparison.py
"""

import math
import os

from PIL import Image, ImageDraw

from feather import Canvas

S = 220            # size of each drawing
ZOOM = 6           # crop magnification (nearest neighbour, so pixels stay visible)
CROP = (118, 20, 178, 80)  # 60x60 area over the circle edge and the lines
BG, FILL, LINE = (24, 25, 38), (243, 139, 168), (137, 180, 250)
OUT = os.path.join(os.path.dirname(__file__), "..", "assets", "comparison_feather_vs_pillow.png")


def spokes():
    for i in range(7):
        a = math.radians(-80 + i * 12)
        yield 150, 110, 150 + 90 * math.cos(a), 110 + 90 * math.sin(a)


def pillow():
    img = Image.new("RGB", (S, S), BG)
    d = ImageDraw.Draw(img)
    d.ellipse([20, 20, 140, 140], fill=FILL)
    for x1, y1, x2, y2 in spokes():
        d.line([(x1, y1), (x2, y2)], fill=LINE, width=2)
    return img


def feather():
    c = Canvas(S, S, background="#%02x%02x%02x" % BG)
    c.draw_circle(80, 80, 60, fill="#%02x%02x%02x" % FILL)
    for x1, y1, x2, y2 in spokes():
        c.draw_line(x1, y1, x2, y2, stroke="#%02x%02x%02x" % LINE, stroke_width=2.0)
    return c.to_pillow().convert("RGB")


def panel(img, title):
    zoomed = img.crop(CROP).resize(((CROP[2] - CROP[0]) * ZOOM, (CROP[3] - CROP[1]) * ZOOM), Image.NEAREST)
    pad, head = 24, 64
    w = S + pad + zoomed.width
    out = Canvas(w + 2 * pad, max(S, zoomed.height) + head + pad, background="#111220")
    out.draw_text(title, pad, 40, size=26.0, color="#e6e8f2")
    img_out = out.to_pillow()
    img_out.paste(img, (pad, head))
    img_out.paste(zoomed, (pad + S + pad, head))
    d = ImageDraw.Draw(img_out)
    x0, y0 = pad + CROP[0], head + CROP[1]
    d.rectangle([x0, y0, x0 + CROP[2] - CROP[0], y0 + CROP[3] - CROP[1]], outline=(255, 255, 255))
    return img_out


def main():
    left, right = panel(pillow(), "Pillow ImageDraw"), panel(feather(), "Feather")
    gap = 16
    out = Image.new("RGB", (left.width + gap + right.width, left.height), (8, 9, 16))
    out.paste(left, (0, 0))
    out.paste(right, (left.width + gap, 0))
    out.save(OUT)
    print("wrote", os.path.normpath(OUT), out.size)


if __name__ == "__main__":
    main()
