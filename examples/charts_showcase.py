"""
Feather Charts Showcase: Generate an executive multi-panel analytics dashboard
demonstrating AreaChart, BarChart, DonutChart, RadarChart, and Gauge.
"""

import os
from feather import charts
from _hidpi import HiDPICanvas, hidpi_charts

# Chart internals use fixed 10-12 px text; raise it to 16 px
MIN_TEXT = 16.0


def generate_dashboard():
    print("Generating Feather Charts Showcase Dashboard...")
    output_dir = os.path.join(os.path.dirname(__file__), "..", "assets")
    os.makedirs(output_dir, exist_ok=True)

    # 1. Main canvas (1400 x 960 logical, rendered at 2x), Catppuccin Mocha colours
    dashboard = HiDPICanvas(1400, 960, background="#11111b")

    # Header Banner
    dashboard.draw_text("feather.charts", 50.0, 28.0, size=30.0, color="#ffffff")
    dashboard.draw_text("Area, bar, donut and radar charts rendered with Feather  ·  sample data", 50.0, 66.0, size=18.0, color="#9399b2")


    # -------------------------------------------------------------------------
    # Panel 1: Area Chart (Top Half: 1300 x 360)
    # -------------------------------------------------------------------------
    area = charts.AreaChart(
        width=1300,
        height=350,
        title="Network Throughput",
        subtitle="Cubic Bézier splines with gradient area fills",
        theme="dark",
        smooth=True,
    )
    area.set_x_labels(["00:00", "03:00", "06:00", "09:00", "12:00", "15:00", "18:00", "21:00", "24:00"])
    area.add_series("Inbound (MB/s)", [140, 220, 180, 490, 620, 850, 710, 530, 920], color="#89b4fa", fill_opacity=0.3)
    area.add_series("Outbound (MB/s)", [80, 110, 95, 240, 380, 490, 420, 310, 580], color="#a6e3a1", fill_opacity=0.25)
    
    with hidpi_charts(min_text=MIN_TEXT):
        area_c = area.render()
    dashboard.draw_image(area_c, 50.0, 100.0)

    # -------------------------------------------------------------------------
    # Panel 2: Bar Chart (Bottom Left: 430 x 430)
    # -------------------------------------------------------------------------
    bar = charts.BarChart(
        width=410,
        height=430,
        title="Orders by Channel",
        subtitle="Thousands per quarter",
        theme="dark",
        corner_radius=6.0,
    )
    bar.set_categories(["Q1", "Q2", "Q3", "Q4"])
    bar.add_series("Online", [142, 98, 165, 182], color="#89b4fa")
    bar.add_series("Retail", [91, 78, 102, 120], color="#f38ba8")
    
    with hidpi_charts(min_text=MIN_TEXT):
        bar_c = bar.render()
    dashboard.draw_image(bar_c, 50.0, 480.0)

    # -------------------------------------------------------------------------
    # Panel 3: Donut Chart (Bottom Center: 430 x 430)
    # -------------------------------------------------------------------------
    donut = charts.DonutChart(
        width=410,
        height=430,
        title="Storage by Type",
        subtitle="Share of 4.2 TB",
        theme="dark",
        cutout_ratio=0.62,
        center_text="4.2 TB",
        center_subtext="Total",
    )
    donut.add_slice("Images", 48.0, color="#89b4fa")
    donut.add_slice("Video", 24.0, color="#cba6f7")
    donut.add_slice("Docs", 16.0, color="#a6e3a1")
    donut.add_slice("Other", 12.0, color="#fab387")

    with hidpi_charts(min_text=MIN_TEXT):
        donut_c = donut.render()
    dashboard.draw_image(donut_c, 495.0, 480.0)

    # -------------------------------------------------------------------------
    # Panel 4: Radar & Gauge (Bottom Right: 410 x 430)
    # -------------------------------------------------------------------------
    radar = charts.RadarChart(
        width=410,
        height=430,
        title="Product Comparison",
        subtitle="Review scores out of 100",
        theme="dark",
    )
    radar.set_axes(["Speed", "Range", "Comfort", "Safety", "Price", "Design"])
    radar.add_series("Model A", [88, 72, 90, 85, 60, 92], color="#94e2d5")
    radar.add_series("Model B", [65, 90, 70, 80, 85, 68], color="#f38ba8")

    with hidpi_charts(min_text=MIN_TEXT):
        radar_c = radar.render()
    dashboard.draw_image(radar_c, 940.0, 480.0)

    # Save to assets
    out_path = os.path.join(output_dir, "charts_dashboard.png")
    dashboard.save(out_path)
    dashboard.save(os.path.join(output_dir, "charts_preview.png"))  # the README links this name
    print(f"[OK] Feather Charts Dashboard saved to: {out_path}")

if __name__ == "__main__":
    generate_dashboard()
