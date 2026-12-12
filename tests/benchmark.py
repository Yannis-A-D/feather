"""Feather vs Pillow benchmark.

Each case runs once to warm up, then REPEAT times; the table shows the median.
Pillow's ImageDraw has no anti-aliasing, so for drawing there is also a
"Pillow 4x" row: drawn at 4x size and shrunk with LANCZOS, which is the usual
way to get smooth edges from Pillow. That row is the fair quality comparison.

Run: python tests/benchmark.py            (prints a Markdown table)
"""

import os
import platform
import statistics
import time

from PIL import Image, ImageDraw

from feather import Canvas, batch_resize

REPEAT = 7
W = H = 1000


def timed(fn):
    fn()  # warm-up
    runs = []
    for _ in range(REPEAT):
        start = time.perf_counter()
        fn()
        runs.append(time.perf_counter() - start)
    return statistics.median(runs)


def circles_pil(scale=1):
    img = Image.new("RGBA", (W * scale, H * scale), (20, 20, 30, 255))
    d = ImageDraw.Draw(img)
    r = 25 * scale
    for i in range(5000):
        cx, cy = ((i * 37) % 900 + 50) * scale, ((i * 47) % 900 + 50) * scale
        d.ellipse([cx - r, cy - r, cx + r, cy + r], fill=(243, 139, 168, 200),
                  outline=(205, 214, 244, 255), width=2 * scale)
    if scale > 1:
        img = img.resize((W, H), Image.Resampling.LANCZOS)
    return img


def circles_feather():
    c = Canvas(W, H, background="#14141e")
    for i in range(5000):
        c.draw_circle((i * 37) % 900 + 50, (i * 47) % 900 + 50, 25, fill="#f38ba8c8",
                      stroke="#cdd6f4", stroke_width=2.0)
    return c


def rects_pil(scale=1):
    img = Image.new("RGBA", (W * scale, H * scale), (20, 20, 30, 255))
    d = ImageDraw.Draw(img)
    for i in range(2500):
        x, y = ((i * 29) % 800 + 20) * scale, ((i * 31) % 800 + 20) * scale
        d.rounded_rectangle([x, y, x + 120 * scale, y + 80 * scale], radius=16 * scale,
                            fill=(137, 180, 250, 180), outline=(245, 224, 220, 255), width=2 * scale)
    if scale > 1:
        img = img.resize((W, H), Image.Resampling.LANCZOS)
    return img


def rects_feather():
    c = Canvas(W, H, background="#14141e")
    for i in range(2500):
        c.draw_rounded_rect((i * 29) % 800 + 20, (i * 31) % 800 + 20, 120, 80, rx=16,
                            fill="#89b4fab4", stroke="#f5e0dc", stroke_width=2.0)
    return c


def run():
    src_pil = Image.effect_noise((1920, 1080), 64).convert("RGBA")  # real detail, not a flat colour
    src_pf = Canvas.from_pillow(src_pil)
    batch_pil = [src_pil.copy() for _ in range(50)]
    batch_pf = [src_pf.clone_canvas() for _ in range(50)]

    rows = [
        ("5,000 circles, 1000x1000", [
            ("Pillow (no anti-aliasing)", lambda: circles_pil()),
            ("Pillow 4x + LANCZOS (smooth)", lambda: circles_pil(4)),
            ("Feather (smooth)", circles_feather)]),
        ("2,500 rounded rects, 1000x1000", [
            ("Pillow (no anti-aliasing)", lambda: rects_pil()),
            ("Pillow 4x + LANCZOS (smooth)", lambda: rects_pil(4)),
            ("Feather (smooth)", rects_feather)]),
        ("Resize 1920x1080 to 512x512, bilinear", [
            ("Pillow", lambda: src_pil.resize((512, 512), Image.Resampling.BILINEAR)),
            ("Feather", lambda: src_pf.resize(512, 512, filter="bilinear"))]),
        ("Resize 50 images to 256x256", [
            ("Pillow, one thread", lambda: [i.resize((256, 256), Image.Resampling.BILINEAR) for i in batch_pil]),
            ("Feather batch_resize, all cores", lambda: batch_resize(batch_pf, 256, 256, filter="bilinear"))]),
    ]

    print(f"Machine: {platform.machine()}, {os.cpu_count()} cores, {platform.system()} {platform.release()}, "
          f"Python {platform.python_version()}, Pillow {Image.__version__}. Median of {REPEAT} runs.\n")
    print("| Task | Library | Time |")
    print("|---|---|---|")
    for task, cases in rows:
        for name, fn in cases:
            print(f"| {task} | {name} | {timed(fn) * 1000:.1f} ms |")
            task = ""


if __name__ == "__main__":
    run()
