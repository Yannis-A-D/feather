"""Isometric voxel scene: a small house, a tree, grass, a pond and a path.

Run: python examples/isometric_demo.py  ->  assets/isometric_demo.png
"""

import os
import random

from feather import Canvas
from feather.iso import render

random.seed(7)


def texture(base, jitter=18, size=16, rows=None):
    """16x16 noisy texture; rows(j) can override the base colour per row."""
    t = Canvas(size, size)
    for j in range(size):
        r0, g0, b0 = rows(j) if rows else base
        for i in range(size):
            d = random.randint(-jitter, jitter)
            t.draw_rect(i, j, 1, 1, fill=tuple(max(0, min(255, c + d)) for c in (r0, g0, b0)))
    return t


def planks():
    t = Canvas(16, 16)
    for j in range(16):
        for i in range(16):
            seam = j % 4 == 3 or (i == (0 if (j // 4) % 2 else 8))
            base = (120, 84, 48) if seam else (176, 132, 82)
            d = random.randint(-8, 8)
            t.draw_rect(i, j, 1, 1, fill=tuple(c + d for c in base))
    return t


GRASS = texture((96, 160, 66), 16)
PATH = texture((150, 128, 96), 14)
STONE = texture((128, 128, 132), 20)
PLANKS = planks()
LOG = texture((98, 70, 42), 14, rows=lambda j: (110, 78, 46) if j % 3 else (84, 60, 36))
LEAVES = texture((58, 122, 46), 26)
WATER = "#3b7dd8"
ROOF = texture((168, 60, 44), 10, rows=lambda j: (120, 40, 30) if j % 4 == 3 else (168, 60, 44))
GLASS = "#9fd3e6"
DOOR = "#5a3a1e"

N = 18
blocks = {}

# Ground: grass with a dirt path and a pond.
for x in range(N):
    for z in range(N):
        blocks[(x, -1, z)] = (112, 82, 54)  # dirt layer under everything
        if (x - 13) ** 2 + (z - 4) ** 2 <= 8:
            blocks[(x, 0, z)] = WATER
        elif z == 12 and x >= 6 or x == 9 and z > 12:
            blocks[(x, 0, z)] = PATH
        else:
            blocks[(x, 0, z)] = GRASS

# House: stone base, plank walls, log corners, door and windows, stepped roof.
hx0, hx1, hz0, hz1 = 3, 9, 4, 10
for x in range(hx0, hx1 + 1):
    for z in range(hz0, hz1 + 1):
        blocks[(x, 1, z)] = STONE
        edge = x in (hx0, hx1) or z in (hz0, hz1)
        if not edge:
            continue
        for y in (2, 3, 4):
            corner = x in (hx0, hx1) and z in (hz0, hz1)
            blocks[(x, y, z)] = LOG if corner else PLANKS
for y in (2, 3):
    blocks[(6, y, hz1)] = DOOR
for x in (4, 8):
    blocks[(x, 3, hz1)] = GLASS
for z in (6, 8):
    blocks[(hx1, 3, z)] = GLASS
for step in range(4):
    y = 5 + step
    for x in range(hx0 - 1 + step, hx1 + 2 - step):
        for z in range(hz0 - 1, hz1 + 2):
            blocks[(x, y, z)] = ROOF
# Chimney.
for y in range(5, 10):
    blocks[(hx0 + 1, y, hz0 + 1)] = STONE

# Tree.
tx, tz = 14, 12
for y in range(1, 6):
    blocks[(tx, y, tz)] = LOG
for x in range(tx - 2, tx + 3):
    for z in range(tz - 2, tz + 3):
        for y in range(4, 8):
            r = abs(x - tx) + abs(z - tz) + max(0, y - 6) * 2
            if r <= (3 if y < 6 else 1) and (x, y, z) not in blocks:
                blocks[(x, y, z)] = LEAVES

# A few flowers.
for x, z, c in [(2, 14, "#e8c547"), (4, 15, "#e05a7a"), (11, 15, "#e8c547"), (16, 8, "#e05a7a")]:
    blocks[(x, 1, z)] = c

canvas = render(blocks, block_size=84, padding=60)
out = os.path.join(os.path.dirname(__file__), "..", "assets", "isometric_demo.png")
canvas.save(out)
print(f"saved {out} ({canvas.width}x{canvas.height}, {len(blocks)} blocks)")
