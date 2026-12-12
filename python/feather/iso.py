"""Isometric voxel renderer on top of the feather Canvas.

Coordinates: x points east (screen right-down), z points south (screen
left-down), y points up. Blocks are seen from the south-east, so the top,
south (left) and east (right) faces are the visible ones.

    import feather.iso as iso
    canvas = iso.render({(0, 0, 0): "#6aa84f", (0, 1, 0): (200, 50, 50)})
    canvas.save("block.png")

A block value is a colour ("#rrggbb" or (r, g, b)) or a small Canvas used as
a texture on all three faces (drawn with nearest-neighbour texels).
"""

from __future__ import annotations

import math
from typing import Dict, Iterable, Tuple, Union

from . import Canvas

Color = Union[str, Tuple[int, int, int]]
SHADES = {"top": 1.0, "left": 0.8, "right": 0.62}
_GROW = 0.5  # px each face polygon is grown outward to hide anti-aliasing seams


def _rgb(color: Color) -> Tuple[int, int, int]:
    if isinstance(color, str):
        h = color.lstrip("#")
        return int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16)
    return tuple(int(c) for c in color[:3])


def _shade(rgb, k):
    return tuple(min(255, round(c * k)) for c in rgb)


def _grow(pts):
    cx = sum(p[0] for p in pts) / len(pts)
    cy = sum(p[1] for p in pts) / len(pts)
    out = []
    for x, y in pts:
        dx, dy = x - cx, y - cy
        d = math.hypot(dx, dy) or 1.0
        out.append((x + dx / d * _GROW, y + dy / d * _GROW))
    return out


def visible_faces(blocks: Dict[Tuple[int, int, int], object]):
    """Yield (pos, face) for every face not hidden by a neighbouring block."""
    for (x, y, z) in blocks:
        if (x, y + 1, z) not in blocks:
            yield (x, y, z), "top"
        if (x, y, z + 1) not in blocks:
            yield (x, y, z), "left"
        if (x + 1, y, z) not in blocks:
            yield (x, y, z), "right"


def render(
    blocks: Union[Dict[Tuple[int, int, int], object], Iterable],
    block_size: int = 24,
    background: Color = "#1e1f22",
    padding: int = 16,
) -> Canvas:
    """Render blocks to a new Canvas sized to fit them.

    blocks: {(x, y, z): colour or texture Canvas} or a list of (pos, value).
    block_size: on-screen width of one block in pixels.
    """
    blocks = dict(blocks.items() if isinstance(blocks, dict) else blocks)
    a = block_size / 2.0  # half diamond width; vertical edge is also `a`
    b = a / 2.0           # 2:1 projection: (1, 1, 1) projects onto (0, 0)

    def proj(x, y, z):
        return a * (x - z), b * (x + z) - a * y

    if not blocks:
        return Canvas(2 * padding, 2 * padding, background)

    # Bounds from the outer hexagon corners of every block.
    xs, ys = [], []
    for (x, y, z) in blocks:
        xs += [a * (x - z - 1), a * (x - z + 1)]
        ys += [b * (x + z) - a * (y + 1), b * (x + z + 2) - a * y]
    ox, oy = padding - math.floor(min(xs)), padding - math.floor(min(ys))
    w = math.ceil(max(xs)) + ox + padding
    h = math.ceil(max(ys)) + oy + padding
    canvas = Canvas(int(w), int(h), background)

    textures = {}
    # Equal x+y+z blocks never overlap under this projection, so sorting by the
    # sum is a correct back-to-front order.
    for (x, y, z), face in sorted(visible_faces(blocks), key=lambda f: sum(f[0])):
        # face origin and the two edge vectors spanning it (u across, v down)
        if face == "top":
            o, du, dv = (x, y + 1, z), (1, 0, 0), (0, 0, 1)
        elif face == "left":
            o, du, dv = (x, y + 1, z + 1), (1, 0, 0), (0, -1, 0)
        else:
            o, du, dv = (x + 1, y + 1, z + 1), (0, 0, -1), (0, -1, 0)
        p0 = proj(*o)
        px, py = proj(*du)  # proj is linear, so it maps edge vectors too
        qx, qy = proj(*dv)
        x0, y0 = p0[0] + ox, p0[1] + oy
        k = SHADES[face]
        value = blocks[(x, y, z)]

        if isinstance(value, Canvas):
            tex = textures.get(id(value))
            if tex is None:
                tex = textures[id(value)] = value.to_numpy()
            th, tw = tex.shape[:2]
            # shortcut: one polygon per texel; an affine draw_image in Rust would be faster
            for j in range(th):
                for i in range(tw):
                    r, g, bl, al = tex[j, i]
                    if al == 0:
                        continue
                    u0, u1, v0, v1 = i / tw, (i + 1) / tw, j / th, (j + 1) / th
                    pts = [
                        (x0 + px * u + qx * v, y0 + py * u + qy * v)
                        for u, v in ((u0, v0), (u1, v0), (u1, v1), (u0, v1))
                    ]
                    canvas.draw_polygon(_grow(pts), fill=_shade((r, g, bl), k))
        else:
            pts = [(x0, y0), (x0 + px, y0 + py), (x0 + px + qx, y0 + py + qy), (x0 + qx, y0 + qy)]
            canvas.draw_polygon(_grow(pts), fill=_shade(_rgb(value), k))
    return canvas
