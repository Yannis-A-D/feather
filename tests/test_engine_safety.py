"""Engine safety checks: bad input must raise a Python exception, never abort the process
(the Rust extension is built with panic = "abort")."""

import math
import os

import pytest

import feather
from feather import Canvas, LinearGradient, Path

NAN = float("nan")
INF = float("inf")


def px(c, x, y):
    i = (y * c.width + x) * 4
    return tuple(c.to_bytes()[i : i + 4])


def has_default_font():
    try:
        feather.Font.default_font()
        return True
    except RuntimeError:
        return False


needs_font = pytest.mark.skipif(not has_default_font(), reason="no system font")


# --- panics turned into exceptions ---


@pytest.mark.parametrize(
    "call",
    [
        lambda c: c.draw_circle(10, 10, NAN, fill="red"),
        lambda c: c.draw_circle(NAN, 10, 5, fill="red"),
        lambda c: c.draw_ellipse(INF, 1, 2, 2, fill="red"),
        lambda c: c.draw_line(0, 0, NAN, 1, "red"),
        lambda c: c.clip_circle(NAN, 1, 2),
        lambda c: c.clip_circle(1, 1, INF),
        lambda c: c.blur(NAN),
        lambda c: c.draw_rect(0, 0, 10, 10, stroke="red", stroke_width=NAN),
        lambda c: c.draw_drop_shadow(0, 0, 1e9, 10),
        lambda c: c.draw_drop_shadow(0, 0, 10, 10, blur=NAN),
        lambda c: c.draw_glow(10, 10, 5, blur=1e12),
        lambda c: c.resize(100000, 100000),
        lambda c: c.draw_svg_document('<svg xmlns="http://www.w3.org/2000/svg" width="10" height="10"/>', width=NAN),
        lambda c: c.draw_svg_document('<svg xmlns="http://www.w3.org/2000/svg" width="10" height="10"/>', width=0),
    ],
)
def test_bad_numbers_raise_value_error(call):
    c = Canvas(50, 50)
    with pytest.raises(ValueError):
        call(c)


@pytest.mark.parametrize("size", [(100000, 100000), (40000, 10), (0, 10)])
def test_canvas_size_limits(size):
    with pytest.raises(ValueError):
        Canvas(*size)


def test_huge_blur_sigma_does_not_crash():
    c = Canvas(20, 20, background="red")
    assert px(c.blur(1e30), 10, 10)[3] == 255


def test_fill_respects_clip():
    c = Canvas(20, 20)
    c.clip_rect(0, 0, 10, 20)
    c.fill("red")
    assert px(c, 5, 5) == (255, 0, 0, 255)
    assert px(c, 15, 5)[3] == 0


@pytest.mark.parametrize("x,y", [(3e9, 0), (0, 1e30), (-3e9, NAN), (INF, 0)])
def test_far_offscreen_positions_do_not_crash(x, y):
    c = Canvas(50, 50)
    src = Canvas(10, 10, background="red")
    c.draw_image(src, x, y)
    if math.isfinite(x) and math.isfinite(y):
        c.draw_drop_shadow(x, y, 10, 10)
    else:
        with pytest.raises(ValueError):
            c.draw_drop_shadow(x, y, 10, 10)
    if has_default_font():
        c.draw_text("x", x, y)
    assert not any(c.to_bytes())


def test_batch_blur_nan():
    with pytest.raises(ValueError):
        feather.batch_blur([Canvas(10, 10)], NAN)


def test_negative_stroke_width_draws_nothing():
    c = Canvas(20, 20)
    c.draw_rect(5, 5, 10, 10, stroke="red", stroke_width=-1)
    assert not any(c.to_bytes())


@needs_font
@pytest.mark.parametrize("size", [0.0, -5.0])
def test_zero_or_negative_font_size_draws_nothing(size):
    c = Canvas(50, 50)
    c.draw_text("a", 5, 5, size=size)
    assert not any(c.to_bytes())
    assert c.measure_text("a", size=size) == (0.0, 0.0)


@needs_font
@pytest.mark.parametrize("size", [1e7, NAN, INF])
def test_bad_font_size(size):
    c = Canvas(50, 50)
    with pytest.raises(ValueError):
        c.draw_text("a", 0, 0, size=size)
    with pytest.raises(ValueError):
        c.measure_text("a", size=size)


def test_gradient_nan_offset():
    with pytest.raises(ValueError):
        LinearGradient(0, 0, 10, 0, [(NAN, "red"), (1.0, "blue")])


def test_viewer_rejects_mismatched_frames():
    # Raised before any window opens.
    with pytest.raises(ValueError):
        feather.show_interactive([Canvas(10, 10), Canvas(5, 5)])


@pytest.mark.parametrize("w,h", [(0, 100), (100, 0), (100000, 100)])
def test_viewer_rejects_bad_window_size(w, h):
    with pytest.raises(ValueError):
        feather.show_interactive([Canvas(10, 10)], window_width=w, window_height=h)


# --- bug fixes ---


def test_blend_mode_source_atop_and_legacy_alias():
    src = Canvas(4, 4, background="red")
    for mode in ("source_atop", "source-atop", "src_atop", "source_atyp"):
        dst = Canvas(4, 4, background="blue")
        dst.draw_image(src, 0, 0, blend_mode=mode)
        assert px(dst, 1, 1) == (255, 0, 0, 255)


def test_resize_nearest_is_crisp():
    c = Canvas(2, 2, background="black")
    c.draw_rect(0, 0, 1, 1, fill="white")
    c.draw_rect(1, 1, 1, 1, fill="white")
    big = c.resize(8, 8, filter="nearest")
    data = big.to_bytes()
    colors = {tuple(data[i : i + 4]) for i in range(0, len(data), 4)}
    assert colors == {(0, 0, 0, 255), (255, 255, 255, 255)}
    # Downscaling picks pixels instead of averaging them.
    small = big.resize(2, 2, filter="nearest")
    assert small.to_bytes() == c.to_bytes()


def test_resize_keeps_semi_transparent_color():
    c = Canvas(8, 8, background=(255, 0, 0, 128))
    before = px(c, 4, 4)
    for f in ("bilinear", "lanczos3", "nearest"):
        after = px(c.resize(16, 16, filter=f), 8, 8)
        assert all(abs(a - b) <= 1 for a, b in zip(after, before)), f


def test_gradient_stop_order_does_not_matter():
    a = Canvas(20, 4)
    b = Canvas(20, 4)
    a.draw_rect(0, 0, 20, 4, fill=LinearGradient(0, 0, 20, 0, [(0.0, "red"), (0.5, "lime"), (1.0, "blue")]))
    b.draw_rect(0, 0, 20, 4, fill=LinearGradient(0, 0, 20, 0, [(1.0, "blue"), (0.0, "red"), (0.5, "lime")]))
    assert a.to_bytes() == b.to_bytes()


def test_invert_keeps_transparent_pixels_transparent():
    c = Canvas(4, 4)  # fully transparent
    assert px(c.invert(), 0, 0) == (0, 0, 0, 0)
    opaque = Canvas(4, 4, background=(10, 20, 30))
    assert px(opaque.invert(), 0, 0) == (245, 235, 225, 255)


def test_brightness_never_exceeds_alpha():
    c = Canvas(4, 4, background=(255, 255, 255, 100))
    r, g, b, a = px(c.adjust_brightness(3.0), 0, 0)
    assert max(r, g, b) <= a


@needs_font
def test_text_respects_clip_and_transform():
    c = Canvas(200, 60)
    c.clip_rect(150, 0, 50, 60)
    c.draw_text("Hello", 5, 5, size=30, color="black")
    assert not any(c.to_bytes())  # text is outside the clip

    t = Canvas(200, 60)
    t.translate(100, 0)
    t.draw_text("Hi", 0, 5, size=30, color="black")
    data = t.to_bytes()
    left_alpha = sum(data[(y * 200 + x) * 4 + 3] for y in range(60) for x in range(100))
    right_alpha = sum(data[(y * 200 + x) * 4 + 3] for y in range(60) for x in range(100, 200))
    assert left_alpha == 0 and right_alpha > 0


def test_shadow_respects_transform():
    c = Canvas(200, 50)
    c.translate(120, 0)
    c.draw_drop_shadow(10, 10, 30, 20, blur=3, color="black")
    assert px(c, 25, 25)[3] == 0
    assert px(c, 145, 25)[3] > 0


def test_clip_rounded_rect_clamps_radius():
    c = Canvas(50, 50)
    c.clip_rounded_rect(0, 0, 50, 50, 1000)
    c.fill("red")
    assert px(c, 25, 25) == (255, 0, 0, 255)
    assert px(c, 0, 0)[3] == 0


def test_svg_height_only_scales_uniformly():
    svg = '<svg xmlns="http://www.w3.org/2000/svg" width="10" height="20"><rect width="10" height="20" fill="red"/></svg>'
    c = Canvas(50, 50)
    c.draw_svg_document(svg, height=40)
    assert px(c, 15, 30) == (255, 0, 0, 255)  # width scaled to 20 too
    assert px(c, 25, 30)[3] == 0


def test_path_survives_failed_draw():
    p = Path()
    p.move_to(5, 5)
    c = Canvas(20, 20)
    with pytest.raises(ValueError):
        c.draw_path(p, stroke="red")  # a lone move_to can't be drawn
    p.line_to(15, 5)
    c.draw_path(p, stroke="red", stroke_width=2)
    assert px(c, 10, 5)[3] > 0


def test_save_unsupported_extension_leaves_no_file(tmp_path):
    out = tmp_path / "x.bmp"
    with pytest.raises(ValueError):
        Canvas(4, 4).save(str(out))
    assert not out.exists()


@pytest.mark.parametrize("ext", ["png", "webp"])
def test_alpha_round_trip_through_file(tmp_path, ext):
    c = Canvas(4, 4, background=(255, 0, 0, 128))
    out = str(tmp_path / f"a.{ext}")
    c.save(out)
    back = Canvas.open(out)
    assert all(abs(a - b) <= 2 for a, b in zip(px(back, 1, 1), px(c, 1, 1)))
