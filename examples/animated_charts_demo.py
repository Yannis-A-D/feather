"""
Feather Animated Charts Demo:
Renders a bar chart entrance transition (cubic ease-out) to an animated WebP, at 2x resolution.
"""

import os
import feather
from feather import charts
from _hidpi import hidpi_charts

def run_animation_demo():
    print("Generating Feather Animated Chart Showcase...")
    output_dir = os.path.join(os.path.dirname(__file__), "..", "assets")
    os.makedirs(output_dir, exist_ok=True)
    out_path = os.path.join(output_dir, "animated_chart_demo.webp")

    # Create an elegant high-tech multi-series bar chart
    bar = charts.BarChart(
        width=800,
        height=450,
        title="Monthly Sign-ups by Region",
        subtitle="Cubic ease-out entrance animation  ·  sample data",
        theme="dark",
        corner_radius=6.0,
        show_values=True,
    )
    bar.set_categories(["Jan", "Feb", "Mar", "Apr", "May"])
    bar.add_series("Europe", [850, 720, 940, 680, 890], color="#89b4fa")
    bar.add_series("Americas", [610, 650, 710, 590, 760], color="#f38ba8")

    # 30 fps entrance animation; frames are rendered at 2x, then encoded to WebP
    with hidpi_charts(min_text=16.0):
        frames = bar.render_frames(duration_seconds=1.6, fps=30, easing="cubic_out", end_pause_seconds=1.0)
    feather.save_webp([f.canvas for f in frames], out_path, fps=30, loop_count=0, quality=90.0)

    print(f"Animated chart exported to: {out_path} ({os.path.getsize(out_path):,} bytes)")

if __name__ == "__main__":
    run_animation_demo()
