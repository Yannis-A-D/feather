"""
Feather CAD & Blueprint Demo: architectural floor plan with a drafting grid,
poché walls, door swings and dimension strings, using a CAD line-weight
hierarchy (walls 3 px, doors and furniture 1.5 px, dimensions 1 px, grid 0.5 px).
"""

import math
import os

from _hidpi import HiDPICanvas

BG = "#071224"
WALL = "#7fe7ff"
WALL_FILL = "rgba(0, 229, 255, 0.22)"
FURNITURE = "#64b5f6"
DOOR = "#e3f2fd"
DIM = "#ffb74d"
LABEL = "#ffffff"
SUBLABEL = "#90caf9"
FRAME = "rgba(0, 230, 255, 0.70)"


def generate_blueprint():
    print("Generating Feather Architectural CAD Blueprint...")
    output_dir = os.path.join(os.path.dirname(__file__), "..", "assets")
    os.makedirs(output_dir, exist_ok=True)

    w, h = 1280, 820
    canvas = HiDPICanvas(w, h, background=BG)

    # 1. Drafting grid: hairlines, low contrast
    for x in range(0, w, 20):
        a = 0.16 if x % 100 == 0 else 0.07
        canvas.draw_line(float(x), 0.0, float(x), float(h), stroke=f"rgba(0, 220, 255, {a})", stroke_width=0.5)
    for y in range(0, h, 20):
        a = 0.16 if y % 100 == 0 else 0.07
        canvas.draw_line(0.0, float(y), float(w), float(y), stroke=f"rgba(0, 220, 255, {a})", stroke_width=0.5)

    # 2. Sheet border
    canvas.draw_rect(30.0, 30.0, w - 60.0, h - 60.0, stroke=FRAME, stroke_width=2.0)
    canvas.draw_rect(36.0, 36.0, w - 72.0, h - 72.0, stroke="rgba(0, 230, 255, 0.30)", stroke_width=0.75)

    # 3. Walls (poché band between two 3 px outlines)
    bx, by, bw, bh = 200.0, 160.0, 820.0, 470.0
    t = 14.0  # exterior wall thickness
    p = 10.0  # partition thickness

    canvas.draw_rect(bx, by, bw, bh, fill=WALL_FILL)
    canvas.draw_rect(bx + t, by + t, bw - 2 * t, bh - 2 * t, fill=BG)
    lab_x = bx + 340.0          # server room | rest
    mid_y = by + 260.0          # control lab | air lock + power
    pwr_x = bx + 620.0          # air lock | power
    partitions = [
        (lab_x - p / 2, by + t, p, bh - 2 * t),
        (lab_x + p / 2, mid_y - p / 2, bx + bw - t - lab_x - p / 2, p),
        (pwr_x - p / 2, mid_y + p / 2, p, by + bh - t - mid_y - p / 2),
    ]
    for rx, ry, rw, rh in partitions:
        canvas.draw_rect(rx, ry, rw, rh, fill=WALL_FILL)

    # Door openings are cut out of the poché before the outlines are stroked
    doors = [  # (hinge x, hinge y, along-wall direction, swing direction)
        (lab_x, by + 80.0, (0, 1), (1, 0)),
        (bx + 480.0, mid_y, (1, 0), (0, 1)),
        (pwr_x, by + 320.0, (0, 1), (1, 0)),
    ]
    door_w = 42.0
    for hx, hy, (cx, cy), _ in doors:
        if cx:  # opening in a horizontal wall
            canvas.draw_rect(hx, hy - p / 2 - 2, door_w, p + 4, fill=BG)
        else:
            canvas.draw_rect(hx - p / 2 - 2, hy, p + 4, door_w, fill=BG)

    canvas.draw_rect(bx, by, bw, bh, stroke=WALL, stroke_width=3.0)
    canvas.draw_rect(bx + t, by + t, bw - 2 * t, bh - 2 * t, stroke=WALL, stroke_width=3.0)

    def wall_outline(x0, y0, x1, y1, gaps, vertical):
        """Stroke one partition face, leaving door gaps (list of (start, end))."""
        cur = y0 if vertical else x0
        end = y1 if vertical else x1
        for g0, g1 in sorted(gaps) + [(end, end)]:
            if g0 > cur:
                if vertical:
                    canvas.draw_line(x0, cur, x0, g0, stroke=WALL, stroke_width=3.0)
                else:
                    canvas.draw_line(cur, y0, g0, y0, stroke=WALL, stroke_width=3.0)
            cur = g1

    d1 = [(by + 80.0, by + 80.0 + door_w)]
    for x in (lab_x - p / 2, lab_x + p / 2):
        top = by + t
        wall_outline(x, top, x, by + bh - t, d1 if x < lab_x else d1 + [(mid_y - p / 2, mid_y + p / 2)], True)
    d2 = [(bx + 480.0, bx + 480.0 + door_w)]
    wall_outline(lab_x + p / 2, mid_y - p / 2, bx + bw - t, mid_y - p / 2, d2, False)
    wall_outline(lab_x + p / 2, mid_y + p / 2, bx + bw - t, mid_y + p / 2, d2 + [(pwr_x - p / 2, pwr_x + p / 2)], False)
    d3 = [(by + 320.0, by + 320.0 + door_w)]
    for x in (pwr_x - p / 2, pwr_x + p / 2):
        wall_outline(x, mid_y + p / 2, x, by + bh - t, d3, True)
    # Jambs closing the wall ends at each opening
    for hx, hy, (cx, cy), _ in doors:
        for k in (0.0, door_w):
            if cx:
                canvas.draw_line(hx + k, hy - p / 2, hx + k, hy + p / 2, stroke=WALL, stroke_width=3.0)
            else:
                canvas.draw_line(hx - p / 2, hy + k, hx + p / 2, hy + k, stroke=WALL, stroke_width=3.0)

    # 4. Door leaves and 90-degree swing arcs (1.5 px)
    for hx, hy, (cx, cy), (ox, oy) in doors:
        canvas.draw_line(hx, hy, hx + ox * door_w, hy + oy * door_w, stroke=DOOR, stroke_width=1.5)
        arc = [(hx + door_w * (math.cos(a) * ox + math.sin(a) * cx),
                hy + door_w * (math.cos(a) * oy + math.sin(a) * cy))
               for a in (i * math.pi / 2 / 24 for i in range(25))]
        canvas.draw_polyline(arc, stroke="rgba(227, 242, 253, 0.65)", stroke_width=1.0)

    # 5. Server racks (furniture, 1.5 px)
    for row in range(4):
        ry = by + 46.0 + row * 82.0
        for col in range(2):
            rx = bx + 50.0 + col * 130.0
            canvas.draw_rect(rx, ry, 100.0, 50.0, fill="rgba(100, 181, 246, 0.14)", stroke=FURNITURE, stroke_width=1.5)
            for slot in range(4):
                sy = ry + 12.0 + slot * 9.0
                canvas.draw_line(rx + 10.0, sy, rx + 90.0, sy, stroke="rgba(100, 181, 246, 0.55)", stroke_width=0.75)

    # 6. Room labels
    def room(name, area, x, y):
        canvas.draw_text(name, x, y, size=18.0, color=LABEL)
        canvas.draw_text(area, x, y + 26.0, size=16.0, color=SUBLABEL)

    room("HPC SERVER CLUSTER", "86.4 m²  ·  18 °C", bx + 50.0, by + bh - 84.0)
    room("PRIMARY CONTROL LAB", "124.8 m²  ·  ISO-5", bx + 430.0, by + 110.0)
    room("AIR LOCK / DECON", "32.0 m²", bx + 380.0, by + 360.0)
    room("POWER / UPS", "48.0 m²", bx + 660.0, by + 360.0)

    # 7. Dimension strings (1 px lines, 1.5 px ticks, text knocked out of the line)
    def dim_text(text, cx, cy):
        tw, th = canvas.measure_text(text, size=16.0)
        canvas.draw_rect(cx - tw / 2 - 6, cy - 11, tw + 12, 22, fill=BG)
        canvas.draw_text(text, cx - tw / 2, cy - 10, size=16.0, color=DIM)

    def tick(x, y):
        canvas.draw_line(x - 5.0, y + 5.0, x + 5.0, y - 5.0, stroke=DIM, stroke_width=1.5)

    def hdim(x1, x2, y_ref, offset, text):
        y = y_ref - offset
        for x in (x1, x2):
            canvas.draw_line(x, y_ref - 6.0, x, y - 6.0, stroke="rgba(255, 183, 77, 0.45)", stroke_width=0.75)
            tick(x, y)
        canvas.draw_line(x1, y, x2, y, stroke=DIM, stroke_width=1.0)
        dim_text(text, (x1 + x2) / 2, y)

    def vdim(y1, y2, x_ref, offset, text):
        x = x_ref - offset
        for y in (y1, y2):
            canvas.draw_line(x_ref - 6.0, y, x - 6.0, y, stroke="rgba(255, 183, 77, 0.45)", stroke_width=0.75)
            tick(x, y)
        canvas.draw_line(x, y1, x, y2, stroke=DIM, stroke_width=1.0)
        dim_text(text, x, (y1 + y2) / 2)

    hdim(bx, lab_x, by, 36.0, "6.80 m")
    hdim(lab_x, bx + bw, by, 36.0, "9.60 m")
    hdim(bx, bx + bw, by, 82.0, "16.40 m")
    vdim(by, mid_y, bx, 40.0, "5.20 m")
    vdim(mid_y, by + bh, bx, 40.0, "4.20 m")
    vdim(by, by + bh, bx, 110.0, "9.40 m")

    # 8. North arrow
    na_x, na_y = w - 100.0, 110.0
    canvas.draw_circle(na_x, na_y, 26.0, stroke=FRAME, stroke_width=1.5)
    canvas.draw_polygon([(na_x, na_y - 20.0), (na_x - 8.0, na_y + 14.0), (na_x, na_y + 6.0)], fill="#00e5ff")
    canvas.draw_polygon([(na_x, na_y - 20.0), (na_x + 8.0, na_y + 14.0), (na_x, na_y + 6.0)], fill="rgba(0, 229, 255, 0.25)")
    canvas.draw_text("N", na_x - 6.0, na_y - 54.0, size=18.0, color=LABEL)

    # 9. Title block
    tb_w, tb_h = 400.0, 128.0
    tb_x, tb_y = w - 36.0 - tb_w, h - 36.0 - tb_h
    canvas.draw_rect(tb_x, tb_y, tb_w, tb_h, fill=BG, stroke=FRAME, stroke_width=1.5)
    canvas.draw_line(tb_x, tb_y + 44.0, tb_x + tb_w, tb_y + 44.0, stroke=FRAME, stroke_width=1.0)
    canvas.draw_line(tb_x + 236.0, tb_y + 44.0, tb_x + 236.0, tb_y + tb_h, stroke=FRAME, stroke_width=1.0)
    canvas.draw_text("QUANTUM COMPUTE FACILITY", tb_x + 16.0, tb_y + 12.0, size=20.0, color=LABEL)
    canvas.draw_text("LEVEL 02 FLOOR PLAN", tb_x + 16.0, tb_y + 56.0, size=16.0, color=SUBLABEL)
    canvas.draw_text("SCALE 1:50 · METRIC", tb_x + 16.0, tb_y + 94.0, size=16.0, color=SUBLABEL)
    canvas.draw_text("DWG QC-204-B", tb_x + 250.0, tb_y + 56.0, size=16.0, color=LABEL)
    canvas.draw_text("REV 0.4.1", tb_x + 250.0, tb_y + 94.0, size=16.0, color="#69f0ae")

    out_path = os.path.join(output_dir, "blueprint_demo.png")
    canvas.save(out_path)
    print(f"[OK] Feather Architectural CAD Blueprint saved to: {out_path}")
    return canvas


if __name__ == "__main__":
    generate_blueprint()
