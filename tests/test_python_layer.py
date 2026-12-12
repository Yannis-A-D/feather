"""Edge-case regression tests for the pure-Python layer (charts, ui, html, cli)."""

import math
import sys

import pytest

import feather
from feather import ui
from feather.charts import AreaChart, BarChart, DonutChart, Gauge, RadarChart, Theme
from feather.charts.animation import resolve_easing, ease_in_out_cubic


def _px(canvas, x, y):
    i = (int(y) * canvas.width + int(x)) * 4
    return tuple(canvas.to_bytes()[i:i + 4])


# --- html_viewer ---

def test_html_title_is_escaped():
    html = feather.Canvas(10, 10).to_html(title="<script>alert(1)</script>")
    assert "<script>alert(1)" not in html
    assert "&lt;script&gt;alert(1)&lt;/script&gt;" in html


# --- animation ---

@pytest.mark.parametrize("chart,probe", [
    # probe: a pixel the final geometry covers (top of the tallest bar / the area peak)
    (BarChart(show_values=False).set_categories(["a", "b"]).add_series("s", [3, 5]), (588, 60)),
    (AreaChart(show_grid=False).add_series("s", [1, 4, 2]), (400, 40)),
    (RadarChart().set_axes(["a", "b", "c"]).add_series("s", [1, 2, 3]), None),
    (DonutChart(center_text="x").add_slice("a", 1).add_slice("b", 2), None),
])
def test_animation_frames_actually_change(chart, probe):
    frames = chart.render_frames(duration_seconds=0.5, fps=10, easing="linear", end_pause_seconds=0)
    mid, last = frames[len(frames) // 2], frames[-1]
    if probe:
        assert _px(mid, *probe) != _px(last, *probe)
    else:
        assert mid.to_bytes() != last.to_bytes()
    assert last.to_bytes() == chart.render().to_bytes()


def test_ease_in_out_cubic_alias():
    assert resolve_easing("ease_in_out_cubic") is ease_in_out_cubic


def test_render_animation_accepts_pathlib(tmp_path):
    out = tmp_path / "g.gif"
    Gauge(50).render_animation(out, duration_seconds=0.1, fps=10, end_pause_seconds=0)
    assert out.exists()


# --- donut ---

@pytest.mark.parametrize("cutout", [0.65, 0.0])
def test_donut_single_slice_is_drawn(cutout):
    d = DonutChart(width=500, height=420, cutout_ratio=cutout, center_text=" ")
    c = d.add_slice("only", 5, color="#ff0000").render()
    r = min(500 * 0.28, 420 * 0.34) * 0.85
    assert _px(c, 500 * 0.34, 210 - r)[:3] == (255, 0, 0)


def test_donut_negative_slice_does_not_rewind_angles():
    d = DonutChart(width=500, height=420, center_text=" ")
    d.add_slice("a", 5, color="#ff0000").add_slice("b", -3, color="#00ff00").add_slice("c", 5, color="#0000ff")
    c = d.render()
    cx, cy, r = 500 * 0.34, 210, min(500 * 0.28, 420 * 0.34) * 0.85
    # With the negative slice ignored, red owns the right half (top -> bottom, clockwise)
    a = math.radians(45)
    assert _px(c, cx + r * math.cos(a), cy + r * math.sin(a))[:3] == (255, 0, 0)


# --- area / radar / theme ---

@pytest.mark.parametrize("series", [[[]], [[5]], [[], [1, 2, 3]], [[7], [1, 2]]])
def test_area_chart_short_series_render(series):
    chart = AreaChart()
    for i, vals in enumerate(series):
        chart.add_series(f"s{i}", vals)
    chart.render()
    chart.render_frames(duration_seconds=0.1, fps=10, end_pause_seconds=0)


def test_fill_opacity_is_used():
    def radar(op):
        return RadarChart().set_axes(["a", "b", "c"]).add_series("s", [3, 3, 3], fill_opacity=op).render()
    assert radar(0.0).to_bytes() != radar(0.6).to_bytes()

    def area(op):
        return AreaChart().add_series("s", [1, 3, 2], fill_opacity=op).render()
    assert area(0.2).to_bytes() != area(0.9).to_bytes()


def test_theme_with_empty_palette():
    t = Theme("x", "#000", "#111", "#222", "#fff", "#aaa", "#333", palette=[])
    BarChart(theme=t).set_categories(["a"]).add_series("s", [1]).render()
    DonutChart(theme=t).add_slice("a", 1).render()
    Gauge(10, theme=t).render()


def test_horizontal_bar_negative_value():
    BarChart(horizontal=True).set_categories(["a", "b"]).add_series("s", [-5, 3]).render()


# --- ui ---

def test_plain_text_honors_max_width():
    long = "word " * 30
    def draw(mw):
        c = feather.Canvas(400, 200)
        ui.Text(long, markdown=False, max_width=mw).render(c, 0, 0)
        return c
    assert draw(None).to_bytes() != draw(150).to_bytes()


# --- canvas helpers ---

def test_native_canvas_repr_png_and_open_pathlib(tmp_path):
    native = feather.Canvas(4, 4, background="#ff0000").resize(2, 2)
    assert native._repr_png_().startswith(b"\x89PNG")
    p = tmp_path / "a.png"
    feather.Canvas(4, 4).save(str(p))
    assert feather.Canvas.open(p).width == 4


# --- cli ---

def _cli(monkeypatch, *argv):
    from feather import cli
    monkeypatch.setattr(sys, "argv", ["feather", *argv])
    cli.main()


def test_cli_resize_requires_a_dimension(tmp_path, monkeypatch):
    src = tmp_path / "in.png"
    feather.Canvas(8, 8).save(str(src))
    with pytest.raises(SystemExit) as e:
        _cli(monkeypatch, "resize", str(src))
    assert e.value.code == 1


def test_cli_resize_default_output_next_to_input(tmp_path, monkeypatch):
    src = tmp_path / "in.png"
    feather.Canvas(8, 4).save(str(src))
    (tmp_path / "cwd").mkdir()
    monkeypatch.chdir(tmp_path / "cwd")
    _cli(monkeypatch, "resize", str(src), "-w", "4")
    out = feather.Canvas.open(tmp_path / "resized_in.png")
    assert (out.width, out.height) == (4, 2)


def test_cli_convert_refuses_to_overwrite_input(tmp_path, monkeypatch):
    src = tmp_path / "in.png"
    feather.Canvas(8, 8).save(str(src))
    before = src.read_bytes()
    with pytest.raises(SystemExit) as e:
        _cli(monkeypatch, "convert", str(src), "-f", "png")
    assert e.value.code == 1
    assert src.read_bytes() == before
