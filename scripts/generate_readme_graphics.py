"""
Generates the graphics for the Feather GitHub README, rendered by Feather itself.
Everything is drawn at 2x so it stays sharp on high-density (phone) screens.
"""

import math
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "examples"))

from feather import Font, LinearGradient, save_gif
from _hidpi import HiDPICanvas


def generate_all_assets():
    assets_dir = os.path.join(os.path.dirname(__file__), "..", "assets")
    os.makedirs(assets_dir, exist_ok=True)
    font = Font.default_font()

    # =========================================================================
    # 1. HERO BANNER (1200 x 460)
    # =========================================================================
    print("[1/4] Generating hero_banner.png...")
    bw, bh = 1200, 460
    banner = HiDPICanvas(bw, bh, background="#0a0c14")

    banner.draw_glow(250, 100, radius=180, blur=90.0, color="rgba(99, 102, 241, 0.18)")
    banner.draw_glow(950, 320, radius=200, blur=100.0, color="rgba(236, 72, 153, 0.12)")

    for gx in range(0, bw, 30):
        for gy in range(0, bh, 30):
            banner.draw_circle(gx, gy, 0.8, fill="#1a2030")

    top_bar_grad = LinearGradient(60, 40, 1140, 40, stops=[
        (0.0, "#6366f1"),
        (0.35, "#38bdf8"),
        (0.7, "#ec4899"),
        (1.0, "#f59e0b"),
    ])
    banner.draw_rounded_rect(60, 40, 1080, 4, rx=2, fill=top_bar_grad)

    banner.draw_text("FEATHER", 60, 64, size=60, color="#f8fafc", font=font)
    banner.draw_text("2D vector graphics and image library for Python, with a Rust core",
                     60, 140, size=22, color="#cbd5e1", font=font)
    banner.draw_text("Anti-aliased paths, text, gradients, SVG, charts and animation export",
                     60, 172, size=18, color="#94a3b8", font=font)

    badges = [
        ("tiny-skia raster", "#6366f1", "#1e1b4b"),
        ("fontdue text", "#a855f7", "#3b0764"),
        ("resvg SVG", "#38bdf8", "#082f49"),
        ("WebP · APNG · GIF", "#ec4899", "#500724"),
        ("Live viewer", "#10b981", "#022c22"),
    ]
    bx = 60.0
    for label, border_col, bg_col in badges:
        tw, _ = banner.measure_text(label, size=16, font=font)
        pw = tw + 36
        banner.draw_rounded_rect(bx, 212, pw, 36, rx=18, fill=bg_col, stroke=border_col, stroke_width=1.5)
        banner.draw_text(label, bx + 18, 220, size=16, color="#f1f5f9", font=font)
        bx += pw + 12

    cards = [
        (60, "RUST CORE", "#38bdf8", ["• tiny-skia rasterizer", "• fontdue glyph rendering", "• resvg SVG documents"],),
        (425, "PYTHON API", "#ec4899", ["canvas = Canvas(1000, 700)", "canvas.draw_rounded_rect(...)", "canvas.save(\"out.png\")"],),
        (790, "OUTPUTS", "#10b981", ["• PNG, WebP, APNG, GIF", "• Interactive HTML viewer", "• NumPy & Pillow interop"],),
    ]
    for cx, title, accent, lines in cards:
        cw = 350 if cx == 790 else 340
        banner.draw_drop_shadow(cx, 276, cw, 156, rx=12, blur=18.0, offset_y=8.0, color="rgba(0,0,0,0.5)")
        banner.draw_rounded_rect(cx, 276, cw, 156, rx=12, fill="#111422", stroke="#252c42", stroke_width=1.5)
        banner.draw_text(title, cx + 20, 294, size=16, color=accent, font=font)
        for i, line in enumerate(lines):
            col = "#cbd5e1" if title == "PYTHON API" else "#f8fafc"
            banner.draw_text(line, cx + 20, 328 + i * 30, size=16, color=col, font=font)

    hero_path = os.path.join(assets_dir, "hero_banner.png")
    banner.save(hero_path)
    print(f"   [OK] Saved -> {hero_path}")

    # =========================================================================
    # 2. INTERACTIVE WINDOW PREVIEW (800 x 520)
    # =========================================================================
    print("[2/4] Generating interactive_preview.png...")
    iw, ih = 800, 520
    wp = HiDPICanvas(iw, ih, background="#0d0f17")

    wp.draw_rounded_rect(40, 30, 720, 460, rx=10, fill="#161922", stroke="#2d3748", stroke_width=2.0)
    wp.draw_rounded_rect(40, 30, 720, 42, rx=10, fill="#1e2433")
    wp.draw_rect(40, 60, 720, 12, fill="#1e2433")
    for i, col in enumerate(("#f56565", "#ecc94b", "#48c78e")):
        wp.draw_circle(64 + i * 22, 51, 6, fill=col)

    # Title bar shows the pixel under the cursor, as the real viewer does
    wp.draw_text("Feather Viewer  ·  (485, 215)  ·  #48C78E", 140, 41, size=16, color="#cbd5e0", font=font)

    cx, cy = 400, 250
    for r in (110, 70, 30):
        wp.draw_circle(cx, cy, r, stroke="#2d3748", stroke_width=1.5)
    wp.draw_line(cx - 130, cy, cx + 130, cy, stroke="rgba(99, 179, 237, 0.3)", stroke_width=1.0)
    wp.draw_line(cx, cy - 130, cx, cy + 130, stroke="rgba(99, 179, 237, 0.3)", stroke_width=1.0)
    wp.draw_line(cx, cy, cx + 85, cy - 35, stroke="#48c78e", stroke_width=2.5)
    wp.draw_glow(cx + 85, cy - 35, radius=12, blur=12.0, color="rgba(72, 199, 142, 0.7)")
    wp.draw_circle(cx + 85, cy - 35, 5, fill="#48c78e")

    wp.draw_rounded_rect(70, 392, 660, 76, rx=6, fill="rgba(15, 17, 23, 0.85)", stroke="#3182ce", stroke_width=1.5)
    wp.draw_text("Scroll: zoom  ·  Drag: pan  ·  Hover: pixel inspector", 90, 404, size=16, color="#f0f4f8", font=font)
    wp.draw_text("Space: play/pause  ·  R: reset  ·  S: snapshot  ·  Esc: exit", 90, 434, size=16, color="#94a3b8", font=font)

    interactive_path = os.path.join(assets_dir, "interactive_preview.png")
    wp.save(interactive_path)
    print(f"   [OK] Saved -> {interactive_path}")

    # =========================================================================
    # 3. PILLOW VS FEATHER COMPARISON (same shapes, zoomed crop)
    # =========================================================================
    print("[3/4] Generating comparison_feather_vs_pillow.png...")
    import make_comparison
    make_comparison.main()

    # =========================================================================
    # 4. ANIMATED RADAR GIF (480 x 320, 24 frames)
    # =========================================================================
    print("[4/4] Generating animated_radar.gif for README...")
    radar_frames = []
    num_frames = 24
    rw, rh = 480, 320

    for fi in range(num_frames):
        theta = (fi / num_frames) * 2.0 * math.pi
        c = HiDPICanvas(rw, rh, background="#111420")

        for x in range(0, rw, 24):
            for y in range(0, rh, 24):
                c.draw_circle(x, y, 0.8, fill="#1c2233")

        rcx, rcy = 300, 170
        for r in (110, 72, 34):
            c.draw_circle(rcx, rcy, r, stroke="#242e44", stroke_width=1.5)

        c.draw_line(rcx, rcy, rcx + math.cos(theta) * 110, rcy + math.sin(theta) * 110,
                    stroke="#48c78e", stroke_width=2.5)

        t1x, t1y = rcx + math.cos(theta * 0.5) * 60, rcy + math.sin(theta * 0.5) * 60
        c.draw_glow(t1x, t1y, radius=10, blur=12.0, color="rgba(245, 101, 101, 0.7)")
        c.draw_circle(t1x, t1y, 4, fill="#f56565")

        t2x, t2y = rcx - math.cos(theta * 0.7) * 85, rcy - math.sin(theta * 0.7) * 85
        c.draw_glow(t2x, t2y, radius=10, blur=12.0, color="rgba(56, 189, 248, 0.7)")
        c.draw_circle(t2x, t2y, 4, fill="#38bdf8")

        c.draw_rounded_rect(16, 16, 172, 62, rx=6, fill="rgba(22, 27, 42, 0.9)", stroke="#38bdf8", stroke_width=1.0)
        c.draw_text("RADAR SWEEP", 28, 24, size=16, color="#f8fafc", font=font)
        c.draw_text(f"Azimuth {int(math.degrees(theta)):3d}°", 28, 48, size=16, color="#94a3b8", font=font)

        radar_frames.append(c.canvas)

    radar_gif_path = os.path.join(assets_dir, "animated_radar.gif")
    save_gif(radar_frames, radar_gif_path, fps=24, loop_count=0)
    print(f"   [OK] Saved animated_radar.gif -> {radar_gif_path}")

    print("\nAll README graphics generated successfully!")


if __name__ == "__main__":
    generate_all_assets()
