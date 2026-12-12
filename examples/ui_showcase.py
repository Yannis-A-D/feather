"""
Feather UI & Markdown Showcase: Composing modern glassmorphic cards,
flexbox auto-layout stacks, KPI metrics, and inline markdown typography.
"""

import os
from feather import ui
from _hidpi import HiDPICanvas

def generate_ui_preview():
    print("Generating Feather UI & Markdown Showcase...")
    output_dir = os.path.join(os.path.dirname(__file__), "..", "assets")
    os.makedirs(output_dir, exist_ok=True)

    # Master canvas
    w, h = 1280, 540
    canvas = HiDPICanvas(w, h, background="#0d0f18")

    # Title header
    canvas.draw_text("feather.ui", 60.0, 36.0, size=30.0, color="#ffffff")
    canvas.draw_text("Cards, rows, metrics, buttons and inline Markdown, laid out automatically  ·  sample content",
                     60.0, 76.0, size=18.0, color="#9399b2")

    # =========================================================================
    # CARD 1: Subscription / Plan Card (Left: x=60, y=120, w=360)
    # =========================================================================
    card1 = ui.Card(
        width=360.0,
        padding=26.0,
        corner_radius=18.0,
        background="rgba(255, 255, 255, 0.04)",
        border_color="rgba(255, 255, 255, 0.12)",
        shadow_blur=24.0,
        shadow_color="rgba(0, 0, 0, 0.50)",
    )

    card1.add(ui.Text("# $49 / month", size=28.0, color="#ffffff"))
    card1.add(ui.Text("Billed annually, or $59 month to month.", size=16.0, color="#7982a9"))
    card1.add(ui.Divider(thickness=1.0, color="rgba(255, 255, 255, 0.08)", margin=6.0))

    # Feature checklist with inline markdown
    features_md = (
        "- **Unlimited** projects\n"
        "- `resvg` SVG import\n"
        "- <color=#a6e3a1>Live</color> desktop viewer\n"
        "- Priority support"
    )
    card1.add(ui.Text(features_md, size=17.0, color="#cdd6f4", line_spacing=6.0))
    card1.add(ui.Spacer(height=8.0))
    card1.add(ui.Button("Upgrade to Pro", background=("#89b4fa", "#cba6f7"), size=17.0, corner_radius=10.0))

    card1.render(canvas, 60.0, 136.0)

    # =========================================================================
    # CARD 2: Analytics KPI Telemetry (Center: x=460, y=120, w=440)
    # =========================================================================
    card2 = ui.Card(
        width=420.0,
        padding=26.0,
        corner_radius=18.0,
        background="rgba(255, 255, 255, 0.04)",
        border_color="rgba(255, 255, 255, 0.12)",
    )

    card2.add(ui.Text("### Weekly Overview", size=22.0, color="#ffffff"))

    metrics_row = ui.Row(gap=30.0)
    # Built from Text + Badge rather than ui.Metric, whose caption and trend pill are fixed at 12/10 px
    for value, label, trend, col in (("12,480", "Active users", "+18%", "#a6e3a1"),
                                     ("3m 12s", "Avg session", "-4%", "#f38ba8")):
        metric = ui.Column(gap=4.0)
        top = ui.Row(gap=10.0)
        top.add(ui.Text(value, size=30.0, color="#ffffff", markdown=False))
        top.add(ui.Badge(trend, color=col, dot=False, size=16.0))
        metric.add(top)
        metric.add(ui.Text(label, size=16.0, color="#9399b2", markdown=False))
        metrics_row.add(metric)
    card2.add(metrics_row)

    card2.add(ui.Divider(thickness=1.0, color="rgba(255, 255, 255, 0.08)", margin=6.0))

    card2.add(ui.Text(
        "**Metrics**, *badges* and buttons size themselves from their text. "
        "Numbers here are <color=#89b4fa>sample data</color>.",
        size=17.0,
        max_width=368.0,
        color="#a6adc8",
        line_spacing=5.0,
    ))

    card2.add(ui.Spacer(height=6.0))
    actions_row = ui.Row(gap=12.0)
    actions_row.add(ui.Button("View report", background="#313244", size=16.0))
    actions_row.add(ui.Button("Export", background="rgba(255, 255, 255, 0.08)", size=16.0))
    card2.add(actions_row)

    card2.render(canvas, 450.0, 136.0)

    # =========================================================================
    # CARD 3: Rich Typography & Markdown Terminal (Right: x=920, y=120, w=300)
    # =========================================================================
    card3 = ui.Card(
        width=320.0,
        padding=22.0,
        corner_radius=18.0,
        background="rgba(17, 19, 29, 0.85)",
        border_color="rgba(137, 180, 250, 0.25)",
    )

    card3.add(ui.Text("## Markdown", size=22.0, color="#ffffff"))
    
    code_demo = (
        "Feather's `draw_markdown` renders:\n\n"
        "- **Bold** emphasis\n"
        "- *Italic* styling\n"
        "- Inline `code` badges\n"
        "- <color=#f38ba8>Custom</color> <color=#fab387>color</color> <color=#a6e3a1>tags</color>\n"
        "- Automatic line wrapping"
    )
    card3.add(ui.Text(code_demo, size=17.0, color="#cdd6f4", line_spacing=5.0))

    card3.render(canvas, 900.0, 136.0)

    out_path = os.path.join(output_dir, "ui_components_preview.png")
    canvas.save(out_path)
    print(f"[OK] Feather UI Showcase saved to: {out_path}")

if __name__ == "__main__":
    generate_ui_preview()
