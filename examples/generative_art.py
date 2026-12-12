"""
Feather Generative Art Demo: harmonic waveform ribbons drawn as translucent
cubic Bézier paths, coloured along a teal-to-violet ramp interpolated in OKLCH.
"""

import math
import os
import time

from _hidpi import HiDPICanvas, SCALE


def oklch_to_rgb(l, c, h_deg):
    """OKLCH -> 8-bit sRGB (Björn Ottosson's OKLab matrices)."""
    h = math.radians(h_deg)
    a, b = c * math.cos(h), c * math.sin(h)
    l_ = (l + 0.3963377774 * a + 0.2158037573 * b) ** 3
    m_ = (l - 0.1055613458 * a - 0.0638541728 * b) ** 3
    s_ = (l - 0.0894841775 * a - 1.2914855480 * b) ** 3
    lin = (
        4.0767416621 * l_ - 3.3077115913 * m_ + 0.2309699292 * s_,
        -1.2684380046 * l_ + 2.6097574011 * m_ - 0.3413193965 * s_,
        -0.0041960863 * l_ - 0.7034186147 * m_ + 1.7076147010 * s_,
    )
    def encode(v):
        v = min(1.0, max(0.0, v))
        v = 12.92 * v if v <= 0.0031308 else 1.055 * v ** (1 / 2.4) - 0.055
        return round(v * 255)
    return tuple(encode(v) for v in lin)


def generate_waveforms():
    print("Generating Feather Generative Waveform Visualizer...")
    output_dir = os.path.join(os.path.dirname(__file__), "..", "assets")
    os.makedirs(output_dir, exist_ok=True)

    w, h = 1280, 720
    num_ribbons = 90
    steps = 140
    step_dx = w / steps

    t0 = time.perf_counter()
    canvas = HiDPICanvas(w, h, background="#0a0c16")

    for ri in range(num_ribbons):
        t = ri / (num_ribbons - 1)
        base_y = h * 0.53 + (t - 0.5) * 300.0
        phase = t * math.pi * 3.5
        freq1 = 2.0 + t * 1.5
        freq2 = 3.5 - t * 1.2
        amp1 = 70.0 + math.sin(t * math.pi * 2.0) * 35.0
        amp2 = 40.0 * math.cos(t * math.pi * 1.5)

        # Teal (hue 190) -> blue (250) -> violet (300), constant lightness and chroma
        r, g, b = oklch_to_rgb(0.78, 0.13, 190.0 + 110.0 * t)
        alpha = 0.10 + 0.20 * math.sin(t * math.pi)

        pts = []
        for s in range(steps + 1):
            px = s * step_dx
            norm_x = (px / w) * math.pi * 2.0
            envelope = math.sin(px / w * math.pi)  # taper at the edges
            py = base_y + envelope * (
                amp1 * math.sin(norm_x * freq1 + phase) +
                amp2 * math.cos(norm_x * freq2 - phase * 0.7)
            )
            pts.append((px, py))

        # Catmull-Rom points -> cubic Bézier SVG path
        path_cmds = [f"M {pts[0][0]:.1f} {pts[0][1]:.1f}"]
        for i in range(len(pts) - 1):
            p0 = pts[i - 1] if i > 0 else pts[i]
            p1, p2 = pts[i], pts[i + 1]
            p3 = pts[i + 2] if i + 2 < len(pts) else p2
            cp1x = p1[0] + (p2[0] - p0[0]) / 6.0
            cp1y = p1[1] + (p2[1] - p0[1]) / 6.0
            cp2x = p2[0] - (p3[0] - p1[0]) / 6.0
            cp2y = p2[1] - (p3[1] - p1[1]) / 6.0
            path_cmds.append(f"C {cp1x:.1f} {cp1y:.1f}, {cp2x:.1f} {cp2y:.1f}, {p2[0]:.1f} {p2[1]:.1f}")

        canvas.draw_svg_path(" ".join(path_cmds), stroke=f"rgba({r}, {g}, {b}, {alpha:.3f})", stroke_width=1.0)

    elapsed_ms = (time.perf_counter() - t0) * 1000.0
    px_w, px_h = int(w * SCALE), int(h * SCALE)
    print(f"Drew {num_ribbons} paths at {px_w}x{px_h} in {elapsed_ms:.1f} ms (this machine, this run)")

    canvas.draw_text("Harmonic interference", 56.0, 44.0, size=34.0, color="#f2f4ff")
    canvas.draw_text(f"{num_ribbons} translucent cubic Bézier ribbons, colours interpolated in OKLCH",
                     56.0, 92.0, size=18.0, color="#9aa3c7")
    canvas.draw_text(f"Paths drawn in {elapsed_ms:.0f} ms at {px_w}×{px_h} on the machine that made this image",
                     56.0, h - 52.0, size=16.0, color="#6f7796")

    out_path = os.path.join(output_dir, "generative_waveform.png")
    canvas.save(out_path)
    print(f"[OK] Feather Generative Waveform saved to: {out_path}")


if __name__ == "__main__":
    generate_waveforms()
