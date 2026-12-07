"""Generate Medium & LinkedIn 1400x788 SVG cover images for the DuckDB Series.

Usage:
    python 00_plan/make_cover.py          # generates all covers defined in covers.json
    python 00_plan/make_cover.py 1 2      # generates assets/week_01/cover.svg, assets/week_02/cover.svg
"""

import json
from html import escape
from pathlib import Path
import sys

W, H = 1400, 788
TOTAL_WEEKS = 5  # Week 1 .. Week 5

# High-contrast, clean modern DuckDB-inspired palette
INK = "#0f172a"          # Slate 900
MUTED = "#64748b"        # Slate 500
FILL = "#f1f5f9"         # Slate 100
ACCENT = "#ca8a04"       # Rich Amber / DuckDB Gold
ACCENT_SOFT = "#fef9c3"  # Soft yellow chip fill
SERIES_NAME = "DUCKDB FOR THE SINGLE-NODE DATA ENGINEER"
FOOTER_TAG = "DuckDB 2.0.0 · In-Process Columnar OLAP"


def load_covers() -> dict:
    covers_file = Path(__file__).resolve().parent / "covers.json"
    if covers_file.exists():
        with open(covers_file, encoding="utf-8") as f:
            raw = json.load(f)
            return {int(k): v for k, v in raw.items()}
    raise FileNotFoundError(f"Missing {covers_file}")


def t(x, y, s, size, weight=400, fill=INK, anchor="start", spacing=0, family=None):
    fam = f" font-family='{family}'" if family else ""
    ls = f" letter-spacing='{spacing}'" if spacing else ""
    return (f"<text x='{x}' y='{y}' font-size='{size}' font-weight='{weight}' fill='{fill}' "
            f"text-anchor='{anchor}'{ls}{fam}>{escape(s)}</text>")


def generate_cover_svg(week_num: int, config: dict) -> str:
    o = [
        f"<svg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 {W} {H}' width='{W}' height='{H}' "
        f"font-family='Inter, -apple-system, Segoe UI, Helvetica, Arial, sans-serif' role='img' "
        f"aria-label='{SERIES_NAME}, Week {week_num}: {escape(' '.join(config['title']))}'>",
        f"<rect width='{W}' height='{H}' fill='#ffffff'/>",
        f"<rect width='{W}' height='10' fill='{ACCENT}'/>"
    ]

    # Header top bar
    o.append(t(80, 92, SERIES_NAME, 22, 700, ACCENT, spacing=3))
    phase = config.get("phase", f"Week {week_num}")
    o.append(t(W - 80, 92, phase, 22, 500, MUTED, "end"))

    # Part Block (Square rounded card on top left)
    o.append(f"<rect x='80' y='140' width='220' height='220' rx='20' fill='{ACCENT}'/>")
    o.append(t(190, 200, "WEEK" if week_num > 0 else "INTRO", 24, 600, "#ffffff", "middle", spacing=4))
    o.append(t(190, 322, f"{week_num:02d}", 110, 800, "#ffffff", "middle"))

    # Title lines
    for i, line in enumerate(config["title"]):
        o.append(t(340, 220 + i * 68, line, 54, 750, INK))

    # Key points with vertical accent pill
    y0 = 445
    for i, p in enumerate(config["points"]):
        y = y0 + i * 54
        o.append(f"<rect x='80' y='{y - 22}' width='8' height='28' rx='2' fill='{ACCENT}'/>")
        o.append(t(105, y, p, 28, 500, INK))

    # Right side code chips / APIs
    o.append(t(W - 80, y0 - 8, config.get("chips_label", "KEY CONCEPTS"), 16, 700, MUTED, "end", spacing=2))
    y = y0 + 26
    for a in config.get("apis", []):
        w = 26 + 15.0 * len(a)
        o.append(f"<rect x='{W - 80 - w}' y='{y - 28}' width='{w}' height='42' rx='21' fill='{ACCENT_SOFT}' stroke='{ACCENT}' stroke-width='1.5'/>")
        o.append(t(W - 80 - w / 2, y + 1, a, 22, 600, ACCENT, "middle",
                   family="JetBrains Mono, Consolas, Courier New, monospace"))
        y += 54

    # Footer progress bar (Weeks 1 to 5)
    fy = H - 90
    bar_count = TOTAL_WEEKS
    cw = (W - 160 - (bar_count - 1) * 6) / bar_count
    for i in range(1, bar_count + 1):
        x = 80 + (i - 1) * (cw + 6)
        is_active = (i <= week_num)
        o.append(f"<rect x='{x:.1f}' y='{fy}' width='{cw:.1f}' height='14' rx='3' fill='{ACCENT if is_active else FILL}'/>")

    # Footer labels
    o.append(t(80, fy + 48, FOOTER_TAG, 18, 600, MUTED, family="JetBrains Mono, Consolas, monospace"))
    o.append(t(W - 80, fy + 48, "github.com/double-espresso-data/duckdb_learning", 18, 500, MUTED, "end"))

    o.append("</svg>")
    return "".join(o)


def render_png(svg_path: Path) -> None:
    """Optional PNG render using playwright or cairosvg if available."""
    try:
        from playwright.sync_api import sync_playwright
        with sync_playwright() as p:
            b = p.chromium.launch()
            pg = b.new_page(viewport={"width": W, "height": H})
            pg.goto(svg_path.resolve().as_uri())
            png_path = svg_path.with_suffix(".png")
            pg.screenshot(path=str(png_path))
            b.close()
            print("  rendered PNG:", png_path)
    except ImportError:
        pass


def main():
    root = Path(__file__).resolve().parent.parent
    covers = load_covers()

    args = sys.argv[1:]
    targets = [int(x) for x in args] if args else list(covers.keys())

    for wk in targets:
        if wk not in covers:
            print(f"Skipping week {wk} (not found in covers.json)")
            continue
        cfg = covers[wk]
        folder_name = f"week_{wk:02d}" if wk > 0 else "intro"
        out_dir = root / "assets" / folder_name
        out_dir.mkdir(parents=True, exist_ok=True)
        svg_file = out_dir / "cover.svg"
        svg_file.write_text(generate_cover_svg(wk, cfg), encoding="utf-8")
        print(f"Generated SVG: {svg_file}")
        render_png(svg_file)


if __name__ == "__main__":
    main()
