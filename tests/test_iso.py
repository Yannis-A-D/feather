import numpy as np

from feather import Canvas
from feather.iso import render, visible_faces

BG = (30, 31, 34)


def _bg_mask(c):
    return np.all(c.to_numpy()[:, :, :3] == BG, axis=2)


def test_culling_2x2x2_cube():
    cube = {(x, y, z): "#888888" for x in (0, 1) for y in (0, 1) for z in (0, 1)}
    faces = list(visible_faces(cube))
    assert len(faces) == 12  # 4 top + 4 south + 4 east
    assert sorted(f for _, f in faces).count("top") == 4


def test_nearer_block_wins():
    # (1,1,1) projects exactly over (0,0,0) and is nearer: no red may show,
    # whichever order the dict lists them in.
    for blocks in ({(0, 0, 0): "#ff0000", (1, 1, 1): "#0000ff"},
                   {(1, 1, 1): "#0000ff", (0, 0, 0): "#ff0000"}):
        px = render(blocks, block_size=40).to_numpy().astype(int)
        red = (px[:, :, 0] > 100) & (px[:, :, 2] < 50)
        assert red.sum() == 0
        assert ((px[:, :, 2] > 100) & (px[:, :, 0] < 50)).sum() > 500


def test_empty_input():
    c = render({}, padding=8)
    assert c.size == (16, 16)
    assert _bg_mask(c).all()


def test_single_block_shades():
    c = render({(0, 0, 0): (200, 100, 50)}, block_size=40, padding=10)
    px = c.to_numpy()
    w, h = c.size
    top = px[10 + 10, w // 2, :3]          # inside the top diamond
    left = px[h - 10 - 15, w // 2 - 8, :3]  # south face
    right = px[h - 10 - 15, w // 2 + 8, :3]  # east face
    assert tuple(top) == (200, 100, 50)
    assert tuple(left) == (160, 80, 40)
    assert tuple(right) == (124, 62, 31)


def test_bounds_fit():
    blocks = {(x, y, z): "#55aa55" for x, y, z in
              [(0, 0, 0), (5, 0, 0), (0, 0, 5), (0, 4, 0), (3, 2, -2), (-1, -3, 2)]}
    pad = 6
    c = render(blocks, block_size=20, padding=pad)
    bg = _bg_mask(c)
    # padding is empty on every side (1 px allowed for the anti-seam overlap),
    # and the picture touches it on every side
    m = pad - 1
    assert bg[:m].all() and bg[-m:].all() and bg[:, :m].all() and bg[:, -m:].all()
    inner = ~bg[pad:-pad, pad:-pad]
    assert inner[0].any() and inner[-1].any() and inner[:, 0].any() and inner[:, -1].any()


def test_texture_faces():
    tex = Canvas(2, 2, (255, 255, 255))
    tex.draw_rect(0, 0, 1, 1, fill=(0, 0, 0))
    px = render({(0, 0, 0): tex}, block_size=40).to_numpy()
    assert (px[:, :, :3] == 0).all(axis=2).any()        # black texel drawn
    assert (px[:, :, :3] == 255).all(axis=2).any()      # white top texel
