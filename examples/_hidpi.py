"""
2x ("retina") rendering for the example pictures, so they stay sharp on phones.

Geometry is scaled with canvas.scale(). The engine's draw_text, draw_text_box,
draw_glow and draw_drop_shadow ignore the canvas transform, so this wrapper
scales their arguments by hand and draws them with the transform reset (still
correct if the engine starts honouring the transform for them).
"""

from contextlib import contextmanager

from feather import Canvas
from feather.markdown import render_markdown

SCALE = 2.0


class HiDPICanvas:
    """Behaves like a Canvas of width x height; the pixels are SCALE times bigger."""

    def __init__(self, width, height, background=None, scale=SCALE, min_text=0.0):
        self.canvas = Canvas(int(width * scale), int(height * scale), background=background)
        self.canvas.scale(scale, scale)
        self.s = scale
        self.min_text = min_text  # floor for text drawn by library code with fixed small sizes
        self.width, self.height = width, height

    def __getattr__(self, name):
        return getattr(self.canvas, name)

    def _unscaled(self, fn, *args, **kwargs):
        self.canvas.save_state()
        self.canvas.reset_transform()
        try:
            return fn(*args, **kwargs)
        finally:
            self.canvas.restore_state()

    def draw_text(self, text, x, y, size=16.0, color=None, font=None):
        s, size = self.s, max(size, self.min_text)
        self._unscaled(self.canvas.draw_text, text, x * s, y * s, size=size * s, color=color, font=font)

    def draw_text_box(self, text, x, y, max_width, size=16.0, color=None, line_spacing=4.0, font=None):
        s, size = self.s, max(size, self.min_text)
        w, h = self._unscaled(self.canvas.draw_text_box, text, x * s, y * s, max_width * s,
                              size=size * s, color=color, line_spacing=line_spacing * s, font=font)
        return w / s, h / s

    def measure_text(self, text, size=16.0, font=None):
        return self.canvas.measure_text(text, size=max(size, self.min_text), font=font)

    def draw_markdown(self, text, x, y, max_width=None, size=16.0, default_color="#cdd6f4",
                      line_spacing=6.0, font=None):
        return render_markdown(self, text, x, y, max_width=max_width, size=size,
                               default_color=default_color, line_spacing=line_spacing, font=font)

    def draw_glow(self, cx, cy, radius, blur=15.0, color=None):
        s = self.s
        self._unscaled(self.canvas.draw_glow, cx * s, cy * s, radius * s, blur=blur * s, color=color)

    def draw_drop_shadow(self, x, y, width, height, rx=0.0, ry=None, blur=10.0,
                         offset_x=0.0, offset_y=4.0, color=None):
        s = self.s
        self._unscaled(self.canvas.draw_drop_shadow, x * s, y * s, width * s, height * s,
                       rx=rx * s, ry=None if ry is None else ry * s, blur=blur * s,
                       offset_x=offset_x * s, offset_y=offset_y * s, color=color)

    def draw_image(self, other, x, y, opacity=1.0, blend_mode="source_over"):
        if isinstance(other, HiDPICanvas):  # already at full resolution: copy pixels 1:1
            self._unscaled(self.canvas.draw_image, other.canvas, x * self.s, y * self.s,
                           opacity=opacity, blend_mode=blend_mode)
        else:
            self.canvas.draw_image(other, x, y, opacity=opacity, blend_mode=blend_mode)


@contextmanager
def hidpi_charts(min_text=0.0):
    """Inside this block, feather.charts render() returns HiDPICanvas objects."""
    from feather.charts import area_chart, bar_chart, donut_chart, gauge, radar_chart

    modules = (area_chart, bar_chart, donut_chart, gauge, radar_chart)
    for m in modules:
        m.Canvas = lambda w, h, background=None: HiDPICanvas(w, h, background, min_text=min_text)
    try:
        yield
    finally:
        for m in modules:
            m.Canvas = Canvas
