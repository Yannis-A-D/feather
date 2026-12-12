# 🪶 Feather

[![Rust](https://img.shields.io/badge/Rust-1.75%2B-orange.svg?logo=rust)](https://www.rust-lang.org)
[![Python](https://img.shields.io/badge/Python-3.10%2B-blue.svg?logo=python)](https://python.org)
[![License: MIT](https://img.shields.io/badge/License-MIT-green.svg)](LICENSE)

<p align="center">
  <img src="assets/hero_banner.png" alt="Feather Banner" width="100%" />
</p>

🤖 *Note: This README documentation was created by AI.*

**Feather** is a 2D vector graphics and image processing library for Python, written in **Rust** on top of [`tiny-skia`](https://github.com/RazrFalcon/tiny-skia).

It draws anti-aliased shapes, paths, gradients, text, shadows and SVGs, and adds charts, UI cards, isometric block scenes, animations and a desktop viewer, with a two-way bridge to **NumPy** and **Pillow**.

---

## 🚀 Why Feather?

| Feature | Pillow (`PIL.ImageDraw`) | Feather |
| :--- | :--- | :--- |
| **Anti-Aliasing** | ❌ Jagged edges (no anti-aliasing) | 🪶 **Smooth anti-aliased edges on every shape and path** |
| **Typography & Text Layout** | ⚠️ No word-wrap | 🪶 **`fontdue` text with automatic word-wrap** |
| **Inline Markdown & Rich Text** | ❌ 1 font/color per call | 🪶 **`draw_markdown`: `**bold**`, `*italic*`, `<color>` tags** |
| **UI Component Engine** | ❌ None (manual coordinate math) | 🪶 **Auto-layout Cards, Flex Stacks, Badges (`feather.ui`)** |
| **Isometric Block Scenes** | ❌ None | 🪶 **`feather.iso`: textured voxel scenes with face shading and hidden-face culling** |
| **CLI Tool** | ❌ None | 🪶 **`feather` command: info, resize, convert, blur, view** |
| **Drop Shadows & Glows** | ❌ None (blur by hand) | 🪶 **One call: `draw_drop_shadow`, `draw_glow`** |
| **Clipping Masks** | ⚠️ Manual `putalpha` masks | 🪶 **Context managers (`clipping_circle`, etc.)** |
| **Transformation Matrix** | ⚠️ Image-level transforms only | 🪶 **State stack: `rotate`, `scale`, `translate` (shapes, text, shadows and SVG all follow it)** |
| **SVG File Rendering** | ❌ None (needs CairoSVG) | 🪶 **Built-in pure-Rust `resvg`** |
| **Built-in Charts** | ❌ None (needs Matplotlib) | 🪶 **Area, Bar, Donut, Radar and Gauge (`feather.charts`)** |
| **Animated Chart Transitions** | ❌ None | 🪶 **Eased entrance animations (`render_animation`)** |
| **Interactive HTML Export** | ❌ None | 🪶 **Self-contained offline pan/zoom viewer (`save_html`)** |
| **Jupyter Notebook Display** | ⚠️ Boilerplate | 🪶 **`_repr_png_()` cell rendering** |
| **Live Interactive Viewer** | ❌ Opens an external photo viewer | 🪶 **Desktop window with pan, zoom and a pixel inspector** |
| **Animation (WebP/APNG/GIF)** | ⚠️ GIF, limited WebP | 🪶 **Animated WebP, lossless APNG and GIF** |
| **Rounded Rectangles** | ⚠️ Basic | 🪶 **Bezier rounded corners (`rx`, `ry`)** |
| **Gradients** | ❌ None (manual loops) | 🪶 **Linear & Radial Gradients with stops** |
| **Vector Paths** | ❌ Polylines only | 🪶 **Quadratic/Cubic Beziers & SVG `d` Paths** |
| **Batch Processing** | ❌ One image at a time | 🪶 **`batch_resize` / `batch_blur` on all cores, GIL released** |
| **Image Resizing** | ⚠️ Standard resampling | 🪶 **`fast_image_resize` (SIMD), see the benchmark below** |
| **Blend Modes** | ⚠️ Basic alpha compositing | 🪶 **23 Blend Modes (Multiply, Screen, etc.)** |
| **NumPy / Pillow Bridge** | — | 🪶 **`to_numpy`, `from_numpy`, `to_pillow`, `from_pillow`** |

<p align="center">
  <img src="assets/comparison_feather_vs_pillow.png" alt="Pillow vs Feather anti-aliasing, same shapes, zoomed 6x" width="95%" />
  <br />
  <em>The same circle and lines drawn by Pillow (left) and Feather (right); the boxed area is zoomed 6x. Made by <code>scripts/make_comparison.py</code>.</em>
</p>

---

## ⏱ Benchmark

Real numbers from `python tests/benchmark.py` (median of 7 runs, Apple Silicon arm64, 10 cores, Python 3.12, Pillow 13). Run it yourself; results depend on your machine.

| Task | Library | Time |
|---|---|---|
| 5,000 circles, 1000x1000 | Pillow (no anti-aliasing) | 6.9 ms |
|  | Pillow 4x + LANCZOS (smooth) | 120.6 ms |
|  | Feather (smooth) | 177.2 ms |
| 2,500 rounded rects, 1000x1000 | Pillow (no anti-aliasing) | 71.3 ms |
|  | Pillow 4x + LANCZOS (smooth) | 330.5 ms |
|  | Feather (smooth) | 104.5 ms |
| Resize 1920x1080 to 512x512, bilinear | Pillow | 3.5 ms |
|  | Feather | 1.3 ms |
| Resize 50 images to 256x256 | Pillow, one thread | 144.6 ms |
|  | Feather `batch_resize`, all cores | 17.7 ms |

Pillow's `ImageDraw` doesn't anti-alias, so the "4x + LANCZOS" row is the usual way to get smooth edges from Pillow: draw 4x bigger, then shrink. Feather is fastest at resizing and at rounded shapes; plain aliased Pillow is fastest for many small circles.

---

## 📦 Installation

```bash
pip install feather-render
```

<details>
<summary><b>Other ways (GitHub / Build from Source)</b></summary>

### Direct from GitHub via pip
```bash
pip install git+https://github.com/Yannis-A-D/feather.git
```

### Build from Source
```bash
git clone https://github.com/Yannis-A-D/feather.git
cd feather
pip install maturin
maturin develop --release
```

Pre-built wheels are on the [GitHub Releases](https://github.com/Yannis-A-D/feather/releases) page.

</details>

---

## 🎨 Quickstart

### 1. Typography & Multi-Line Text Boxes

Feather includes built-in system font fallbacks and anti-aliased glyph rendering powered by [`fontdue`](https://github.com/slimsag/fontdue):

```python
from feather import Canvas, Font

canvas = Canvas(800, 600, background="#11111b")

# Single line text
canvas.draw_text("⚡ Feather 0.2.0: Typography Engine", 50, 40, size=28, color="#f5c2e7")

# Multiline text box with automatic word wrapping
long_text = "Feather renders smooth vector graphics with zero C dependencies. Words wrap smoothly and gracefully."
width, height = canvas.draw_text_box(
    long_text,
    x=50, y=100, max_width=350,
    size=18, color="#cdd6f4", line_spacing=6
)

# Load any custom TTF or OTF font
custom_font = Font.load("path/to/custom_font.ttf")
canvas.draw_text("Custom Font", 50, 200, size=22, font=custom_font)
```

---

### 2. Native Drop Shadows & Glow Effects

Create buttery-smooth, diffused glassmorphic cards and glowing badges in a single call:

```python
# Card with soft drop shadow
canvas.draw_drop_shadow(
    x=450, y=90, width=300, height=160,
    rx=18, blur=18.0, offset_x=0.0, offset_y=10.0,
    color="rgba(0, 0, 0, 0.5)"
)
canvas.draw_rounded_rect(450, 90, 300, 160, rx=18, fill="#1e1e2e", stroke="rgba(255, 255, 255, 0.15)", stroke_width=1.5)

# Outer glow effect on badges or buttons
canvas.draw_glow(cx=520, cy=200, radius=25, blur=20.0, color="rgba(243, 139, 168, 0.7)")
canvas.draw_circle(520, 200, radius=25, fill="#f38ba8")
```

---

### 3. Matrix Transformations & Clipping Masks

Crop avatars into circles, rounded rectangles, or rotate vector art effortlessly with Python context managers:

```python
# Rotate and transform shapes
with canvas.transform_scope():
    canvas.translate(150, 420)
    canvas.rotate(degrees=25)
    canvas.draw_rect(-40, -40, 80, 80, fill="#a6e3a1")

# Circular avatar clipping mask
with canvas.clipping_circle(cx=320, cy=420, radius=55):
    canvas.draw_image(avatar_canvas, 265, 365)  # Automatically clipped to a circle!
```

---

### 4. Zero-Dependency SVG File Rendering (`resvg`)

Render entire `.svg` vector files or SVG XML strings directly onto your canvas at arbitrary coordinates and dimensions:

```python
# Render SVG document string or file
svg_xml = """
<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 100 100">
  <circle cx="50" cy="50" r="40" fill="#f38ba8" stroke="#ffffff" stroke-width="4"/>
</svg>
"""
canvas.draw_svg_document(svg_xml, x=100, y=100, width=150, height=150)

# Or directly from a file:
canvas.draw_svg_file("icons/badge.svg", x=300, y=100, width=150, height=150)
```

---

### 5. Modern Animation Exporter (`save_webp`, `save_apng`, `save_animation`)

Render multi-frame animations with full **32-bit RGBA alpha transparency**:

```python
from feather import Canvas, save_animation, save_webp, save_apng, save_gif

frames = []
for i in range(30):
    frame = Canvas(400, 400, background="#0f0f17")
    angle = i * (360 / 30)
    with frame.transform_scope():
        frame.translate(200, 200)
        frame.rotate(angle)
        frame.draw_rounded_rect(-50, -50, 100, 100, rx=16, fill="#89b4fa")
    frames.append(frame)

# 🌐 Animated WebP (full 32-bit color & alpha)
save_webp(frames, "animation.webp", fps=30, loop_count=0, lossless=True)

# 🖼️ Animated PNG / APNG (lossless 32-bit RGBA for Discord/browsers)
save_apng(frames, "animation.png", fps=30, loop_count=0)

# 🔄 Unified Auto-Detection (detects .webp, .apng, .png, .gif automatically)
save_animation(frames, "animation.webp", fps=30)
```

| Format | Color Depth | Alpha Transparency | Compression | Best For |
| :--- | :--- | :--- | :--- | :--- |
| **WebP** | 32-bit Truecolor | ✅ Full 8-bit Alpha | Usually smaller than GIF | Web, Modern Apps |
| **APNG** | 32-bit Truecolor | ✅ Full 8-bit Alpha | Lossless Truecolor | Discord, Apple, High-DPI |
| **GIF** | 8-bit (256 colors) | ❌ 1-bit Binary Only | Larger file size | Legacy fallback |

<p align="center">
  <img src="assets/animated_radar.gif" alt="Feather Animated Radar Demo" width="480" />
  <br />
  <em>30 FPS animation rendered with Feather</em>
</p>

---

### 6. Instant Live Interactive Window (`canvas.show()`, `show_interactive()`)

Instead of Pillow's `image.show()` that dumps a temporary BMP to Windows Photo Viewer, Feather opens a **native desktop window**:

<p align="center">
  <img src="assets/interactive_preview.png" alt="Feather Interactive Desktop Viewer" width="90%" />
</p>

```python
from feather import Canvas, show_interactive

canvas = Canvas(1000, 700, background="#161922")
# ... draw anything ...

# 🖥️ Open instant interactive desktop viewer
canvas.show(title="My CAD Blueprint")

# 🎬 Or play multi-frame animations in real-time
show_interactive(frames, title="Signal Flow Simulation", fps=30)
```

**Interactive Controls**:
- 🔍 **Smooth Zoom**: Scroll mouse wheel centered directly at your cursor.
- 🖐️ **Pan**: Click and drag with left mouse button anywhere across the canvas.
- 🎯 **Pixel Inspector**: Hover over any pixel to see exact `(X, Y)` coordinates and Hex/RGBA color live in the title bar HUD.
- ⏯️ **Playback**: Press `Space` to Pause/Play, `Left`/`Right` arrow keys to step through animation frames.
- 🔄 **Reset View**: Press `R` to re-center and fit to window.
- 📸 **Instant Snapshot**: Press `S` to save the current frame as a PNG.
- ❌ **Exit**: Press `Esc` or `Q`.

---

### 7. CAD & Electronic Schematic Rendering

Anti-aliased vectors, the transform stack and SVG path parsing make Feather a good fit for CAD diagrams and electronic schematics:

<p align="center">
  <img src="assets/schematic_demo.png" alt="Feather CAD Circuit Schematic" width="95%" />
  <br />
  <em>Complete Op-Amp schematic rendered with Feather (see <code>examples/schematic_demo.py</code>)</em>
</p>

---

### 8. Anti-Aliased Shapes & Gradients

```python
from feather import Canvas, LinearGradient, RadialGradient

canvas = Canvas(800, 600, background="#11111b")

# Linear gradient
grad = LinearGradient(50, 50, 350, 250, stops=[
    (0.0, "#f38ba8"),
    (0.5, "#cba6f7"),
    (1.0, "#89b4fa")
])
canvas.draw_rounded_rect(50, 50, 300, 200, rx=24, fill=grad, stroke="#ffffff", stroke_width=2.5)

# Radial gradient
radial = RadialGradient(550, 200, 90, stops=[
    (0.0, "#a6e3a1"),
    (1.0, "rgba(166, 227, 161, 0)")
])
canvas.draw_circle(550, 200, radius=90, fill=radial, stroke="#94e2d5", stroke_width=3.0)

canvas.save("render.png")
```

---

### 9. Resizing & Image Filters

```python
img = Canvas.open("photo.png")

# Resize (filters: 'nearest', 'box', 'bilinear', 'bicubic', 'lanczos3')
thumbnail = img.resize(256, 256, filter="lanczos3")

# Gaussian blur (batch_blur runs many images on all cores)
blurred = img.blur(sigma=4.5)

# Adjust brightness and contrast
enhanced = img.adjust_contrast(1.2).adjust_brightness(1.05)
enhanced.save("enhanced.jpg", quality=95)
```

---

### 10. Seamless Pillow & NumPy Interop

```python
from PIL import Image
import numpy as np
from feather import Canvas

# Pillow -> Feather
pil_img = Image.open("avatar.png")
canvas = Canvas.from_pillow(pil_img)

# Feather -> Pillow
result_pil = canvas.to_pillow()

# Feather <-> NumPy
np_array = canvas.to_numpy()  # uint8 shape (H, W, 4)
new_canvas = Canvas.from_numpy(np_array)
```

---

### 11. Built-in Modern Charting & Infographics (`feather.charts`)

Generate publication-grade, beautifully anti-aliased data visualizations with **zero external dependencies** (no Matplotlib or Seaborn needed):

<p align="center">
  <img src="assets/charts_preview.png" alt="Feather Charts Showcase Dashboard" width="100%" />
  <br />
  <em>Executive analytics dashboard featuring AreaChart, BarChart, DonutChart, and RadarChart (see <code>examples/charts_showcase.py</code>)</em>
</p>

```python
from feather import charts

# 📈 1. Smooth Bézier Area Chart with Gradient Fill
area = charts.AreaChart(width=800, height=380, title="System Telemetry", theme="dark", smooth=True)
area.set_x_labels(["00:00", "04:00", "08:00", "12:00", "16:00", "20:00"])
area.add_series("Inbound (MB/s)", [120, 240, 480, 890, 720, 950], color="#89b4fa")
area.add_series("Outbound (MB/s)", [60, 110, 230, 410, 350, 520], color="#a6e3a1")
area.render().save("network_throughput.png")

# 📊 2. Pill-Capped Multi-Series Bar Chart
bar = charts.BarChart(width=600, height=380, title="Engine Benchmarks", theme="dark", corner_radius=6.0)
bar.set_categories(["Lines", "Curves", "Circles", "SVG"])
bar.add_series("Feather", [1420, 980, 1650, 820], color="#89b4fa")
bar.add_series("Pillow", [310, 180, 420, 120], color="#f38ba8")
bar.render().save("benchmarks.png")

# 🍩 3. Precision Donut & Gauge Meters
donut = charts.DonutChart(width=500, height=420, title="Resource Allocation", cutout_ratio=0.65, center_text="4.2 GB")
donut.add_slice("VRAM", 48.0, color="#89b4fa")
donut.add_slice("Glyphs", 24.0, color="#cba6f7")
donut.add_slice("Threads", 16.0, color="#a6e3a1")
donut.render().save("donut.png")

# 🎯 4. Multi-Variable Spider / Radar Chart
radar = charts.RadarChart(width=500, height=450, title="Engine Profile", theme="dark")
radar.set_axes(["Speed", "Quality", "Features", "Docs", "Tests"])
radar.add_series("Feather", [98, 95, 92, 88, 94], color="#94e2d5")
radar.render().save("radar.png")
```

---

### 12. Generative Art & Precision Architectural CAD

Anti-aliased, translucent strokes stay clean even when many curves overlap:

<p align="center">
  <img src="assets/generative_waveform.png" alt="Feather Generative Harmonic Art" width="100%" />
  <br />
  <em>90 translucent Bézier curves; the time printed in the corner is measured on each run (see <code>examples/generative_art.py</code>)</em>
</p>

<p align="center">
  <img src="assets/blueprint_demo.png" alt="Feather Architectural CAD Blueprint" width="100%" />
  <br />
  <em>Precision architectural floorplan with dimension arrows, door swing arcs, and drafting title blocks (see <code>examples/blueprint_demo.py</code>)</em>
</p>

---

### 13. Native Jupyter Notebook & Google Colab Display

Feather canvases automatically display inline in Jupyter Notebooks, Google Colab, and VS Code Interactive Python with **zero boilerplate**:

```python
import feather

canvas = feather.Canvas(500, 300, background="#11111b")
canvas.draw_circle(250, 150, 80, fill="#89b4fa", stroke="#ffffff", stroke_width=3.0)

canvas  # 🪄 Instantly renders inline via native _repr_png_()!
```

---

### 14. Modern UI Component & Auto-Layout Engine (`feather.ui`)

Build UI cards, containers, metric badges and buttons with **automatic padding and layout**:

<p align="center">
  <img src="assets/ui_components_preview.png" alt="Feather UI Component Showcase" width="100%" />
  <br />
  <em>Auto-layout cards, flexbox stacks, and stat metrics composed with Feather UI (see <code>examples/ui_showcase.py</code>)</em>
</p>

```python
from feather import ui

# 🎛️ Compose a modern glassmorphic card with flex stacks
card = ui.Card(width=360, padding=24, corner_radius=18, background="rgba(255, 255, 255, 0.04)")

card.add(ui.Text("# $49 / month", size=24, color="#ffffff"))
card.add(ui.Metric("12,480", label="Monthly visitors", trend="+12%"))
card.add(ui.Divider())
card.add(ui.Text("- **Unlimited** projects\n- Full `resvg` SVG support\n- <color=#a6e3a1>Priority</color> support"))
card.add(ui.Button("Upgrade to Pro", background=("#89b4fa", "#cba6f7"), corner_radius=10))

# Render onto canvas or export directly
canvas = card.render_to_canvas()
canvas.save("pricing_card.png")
```

---

### 15. Inline Markdown & Rich Typography (`canvas.draw_markdown`)

Render multi-style text strings in a single call without manual cursor math or multiple font calls:

```python
canvas.draw_markdown(
    "# Feather 0.4.3\n"
    "- Built with **Rust** and `tiny-skia` for maximum speed.\n"
    "- Smooth <color=#89b4fa>anti-aliasing</color> & *soft edges*.\n"
    "- Automatic line wrapping and baseline alignment.",
    x=40, y=60, max_width=500, size=15.0
)
```

---

### 16. CLI Tool (`feather`)

Installed directly with `pip install feather-render`, the `feather` command line tool processes images right from your terminal:

```bash
# 🔍 Inspect image resolution, color memory, and aspect ratio
feather info screenshot.png

# ⚡ Resize
feather resize input.png --width 1920 --filter lanczos3 -o output.png

# 📦 Fast format conversion (WebP, PNG, JPEG, BMP)
feather convert hero.png -o hero.webp

# 💧 Gaussian blur
feather blur background.png --sigma 8.0 -o blurred.png

# 🖥️ Open the interactive desktop window with pixel inspector
feather view photo.png

# 🚀 Quick local benchmark
feather benchmark
```

---

### 17. Animated Chart Transitions (`render_animation`)

Bring your static dashboards to life. Every chart in `feather.charts` inherits the `AnimatableChartMixin`, enabling one-line eased entrance transitions exported directly to **Animated WebP**, **lossless APNG**, or **GIF** with mathematical easing curves (`cubic_out`, `bounce_out`, `elastic_out`, `cubic_in_out`, `linear`):

<p align="center">
  <img src="assets/animated_chart_demo.webp" alt="Animated Chart Entrance Transition" width="85%" />
</p>

```python
from feather.charts import BarChart

bar = BarChart(
    width=800, height=450,
    title="Quarterly Revenue (sample data)",
    subtitle="Cubic ease-out entrance animation",
    theme="dark",
)
bar.set_categories(["Q1", "Q2", "Q3", "Q4"])
bar.add_series("2025", [420, 510, 480, 620], color="#89b4fa")
bar.add_series("2026", [460, 580, 610, 700], color="#f38ba8")

# Export directly to animated WebP with bounce easing
bar.render_animation(
    "animated_chart.webp",
    duration_seconds=1.5,
    fps=30,
    easing="bounce_out",
    loop_count=0,
    quality=90.0,
    end_pause_seconds=1.0,
)

# Or extract individual Canvas frames for custom pipelines
frames = bar.render_frames(duration_seconds=1.2, fps=30, easing="cubic_out")
```

---

### 18. Standalone Interactive HTML Export (`save_html` / `to_html`)

Export any Feather Canvas — whether an architectural CAD schematic, high-density dashboard, or generative artwork — to a 100% self-contained, offline HTML file with zero external dependencies (no CDN, no external scripts or stylesheets):

```python
import feather

canvas = feather.Canvas(1280, 800, background="#071224")
# ... draw complex vectors, blueprints, or dashboards ...

# 1. Save directly as an interactive HTML viewer file
canvas.save_html("schematic.html", title="Quantum Compute Facility - CAD Schematic")

# 2. Or generate the HTML string for web apps / Streamlit / Flask
html_str = canvas.to_html(title="Telemetry View")
```

**Viewer Features:**
- 🖱️ **Pan & Zoom**: Smooth click-and-drag panning and cursor-centered infinite scroll-wheel zooming up to 6400% (with automatic pixelated rendering at high magnification).
- 📱 **Mobile & Touch Pinch**: Native multi-touch pinch-to-zoom and drag navigation.
- 🎯 **Real-time Pixel Inspector HUD**: Live `(X, Y)` coordinate readout hovering over any pixel.
- 🎛️ **Floating Control Bar**: Instant Fit-to-Screen, Actual Size (1:1), and Zoom In/Out controls.

---

### 19. Isometric Block Scenes (`feather.iso`)

Render voxel / block scenes in a crisp isometric style: three fixed face shades, hidden faces culled, nearer blocks drawn over farther ones, and optional 16x16 pixel textures per block.

<p align="center">
  <img src="assets/isometric_demo.png" alt="Isometric block scene rendered with feather.iso" width="90%" />
  <br />
  <em>A small textured scene, 1,041 blocks (see <code>examples/isometric_demo.py</code>)</em>
</p>

```python
from feather import iso

blocks = {(x, 0, z): "#5da13a" for x in range(8) for z in range(8)}   # grass floor
blocks.update({(3, y, 3): (120, 85, 50) for y in range(1, 4)})           # a wooden post
iso.render(blocks, block_size=32).save("scene.png")
```

Axes: x east, z south, y up. Block values are a color (`"#rrggbb"` or `(r, g, b)`) or a small `Canvas` used as a texture.

---

## 🏗 Architecture

- **Rasterizer Engine**: Built on [`tiny-skia`](https://github.com/RazrFalcon/tiny-skia), a pure Rust port of Google's Skia software rasterizer.
- **SVG Engine**: Integrated [`resvg`](https://github.com/RazrFalcon/resvg) for pure-Rust SVG rendering (no Cairo).
- **Font Engine**: Powered by [`fontdue`](https://github.com/slimsag/fontdue) for anti-aliased glyph rasterization and text measurement.
- **Resampling Pipeline**: Uses [`fast_image_resize`](https://github.com/Cykooz/fast_image_resize) for SIMD image resampling.
- **Concurrency**: Work-stealing thread pools powered by [`rayon`](https://github.com/rayon-rs/rayon).
- **Color Engine**: Parses CSS hex, rgb, rgba, hsl, and named colors via [`csscolorparser`](https://github.com/mazznoer/csscolorparser-rs).

---

## 📄 License

This project is licensed under the [MIT License](LICENSE).

---

> 🤖 **Note:** This README was made with AI.

