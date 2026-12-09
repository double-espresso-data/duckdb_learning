"""Generate 1400x788 cover images (SVG + PNG) for "DuckDB for the Single-Node Data Engineer".

Usage:
    python 00_plan/make_cover.py 0        # intro  -> assets/intro/cover.svg + cover.png
    python 00_plan/make_cover.py 0 3      # several covers by key in covers.json
    python 00_plan/make_cover.py          # every cover in covers.json

Cover keys in covers.json: "0" = series intro; "m00".."m07" = module posts;
any other key (e.g. "post_00_sql") = standalone post -> assets/<key>/ (no progress strip).
Optional per-cover overrides: "header", "block_label", "block_number", "show_progress".
PNG: uses the first renderer found: playwright (Chromium), cairosvg, or ImageMagick
(`magick`, or `convert` on Linux/macOS only, since Windows has an unrelated convert.exe).
If none is installed, only the SVG is written.
"""

import json
import os
import shutil
import subprocess
import sys
from html import escape
from pathlib import Path

W, H = 1400, 788
MODULES = 8  # modules 00..07 -> progress strip

# Palette (amber = DuckDB identity; neutrals as in the sister series)
INK = "#0f172a"
MUTED = "#64748b"
FILL = "#f1f5f9"
ACCENT = "#ca8a04"
ACCENT_SOFT = "#fef9c3"
SERIES_NAME = "DUCKDB FOR THE SINGLE-NODE DATA ENGINEER"
FOOTER_TAG = "DuckDB 2.0 · in-process analytical SQL"
REPO = "github.com/double-espresso-data/duckdb_learning"

SANS = "Inter, Segoe UI, Helvetica, Arial, DejaVu Sans, sans-serif"
MONO = "JetBrains Mono, Consolas, DejaVu Sans Mono, monospace"
MAX_CHIPS = 4  # more than 4 runs into the footer


def load_covers() -> dict:
    with open(Path(__file__).resolve().parent / "covers.json", encoding="utf-8") as f:
        return json.load(f)


def t(x, y, s, size, weight=400, fill=INK, anchor="start", family=None):
    # No letter-spacing on purpose: some PNG renderers exaggerate it badly.
    fam = f" font-family='{family}'" if family else ""
    return (f"<text x='{x}' y='{y}' font-size='{size}' font-weight='{weight}' fill='{fill}' "
            f"text-anchor='{anchor}'{fam}>{escape(s)}</text>")


def generate_cover_svg(key: str, c: dict) -> str:
    is_intro = key == "0"
    is_module = key.startswith("m") and key[1:].isdigit()
    module = int(key[1:]) if is_module else None
    o = [f"<svg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 {W} {H}' width='{W}' height='{H}' "
         f"font-family='{SANS}' role='img' "
         f"aria-label='{SERIES_NAME}: {escape(' '.join(c['title']))}'>",
         f"<rect width='{W}' height='{H}' fill='#ffffff'/>",
         f"<rect width='{W}' height='10' fill='{ACCENT}'/>"]

    # header: series name (left), phase (right)
    o.append(t(80, 92, c.get("header", SERIES_NAME), 20, 700, ACCENT))
    o.append(t(W - 80, 92, c.get("phase", ""), 20, 500, MUTED, "end"))

    # number block
    o.append(f"<rect x='80' y='140' width='220' height='220' rx='20' fill='{ACCENT}'/>")
    label = c.get("block_label", "INTRO" if is_intro else "MODULE" if is_module else "POST")
    number = c.get("block_number", "00" if is_intro else f"{module:02d}" if is_module else "00")
    o.append(t(190, 200, label, 24, 700, "#ffffff", "middle"))
    o.append(t(190, 322, number, 110, 800, "#ffffff", "middle"))

    # title
    for i, line in enumerate(c["title"]):
        o.append(t(340, 222 + i * 68, line, 54, 750, INK))

    # points
    y0 = 450
    for i, p in enumerate(c["points"][:4]):
        y = y0 + i * 54
        o.append(f"<rect x='80' y='{y - 22}' width='8' height='28' rx='2' fill='{ACCENT}'/>")
        o.append(t(105, y, p, 28, 500, INK))

    # chips (right column)
    o.append(t(W - 80, y0 - 6, c.get("chips_label", "KEY IDEAS"), 16, 700, MUTED, "end"))
    y = y0 + 28
    for a in c.get("apis", [])[:MAX_CHIPS]:
        w = 28 + 14.2 * len(a)
        o.append(f"<rect x='{W - 80 - w:.1f}' y='{y - 28}' width='{w:.1f}' height='40' rx='20' "
                 f"fill='{ACCENT_SOFT}' stroke='{ACCENT}' stroke-width='1.5'/>")
        o.append(t(W - 80 - w / 2, y, a, 21, 600, ACCENT, "middle", family=MONO))
        y += 52

    # footer: module progress strip (series covers only)
    fy = H - 92
    if c.get("show_progress", is_intro or is_module):
        gap = 8
        cw = (W - 160 - (MODULES - 1) * gap) / MODULES
        done = 0 if is_intro else module + 1
        for i in range(MODULES):
            x = 80 + i * (cw + gap)
            o.append(f"<rect x='{x:.1f}' y='{fy}' width='{cw:.1f}' height='14' rx='3' "
                     f"fill='{ACCENT if i < done else FILL}'/>")
        o.append(t(80, fy + 48, f"{FOOTER_TAG} · {done} / {MODULES} modules", 18, 600, MUTED))
    else:
        o.append(f"<rect x='80' y='{fy}' width='{W - 160}' height='4' rx='2' fill='{FILL}'/>")
        o.append(t(80, fy + 48, FOOTER_TAG, 18, 600, MUTED))
    o.append(t(W - 80, fy + 48, REPO, 18, 500, MUTED, "end"))
    o.append("</svg>")
    return "".join(o)


def render_png(svg_path: Path) -> bool:
    png = svg_path.with_suffix(".png")
    try:  # 1) headless Chromium: best font rendering
        from playwright.sync_api import sync_playwright
        with sync_playwright() as p:
            b = p.chromium.launch()
            pg = b.new_page(viewport={"width": W, "height": H})
            pg.goto(svg_path.resolve().as_uri())
            pg.screenshot(path=str(png))
            b.close()
        return True
    except Exception:
        pass
    try:  # 2) cairosvg
        import cairosvg
        cairosvg.svg2png(url=str(svg_path), write_to=str(png), output_width=W, output_height=H)
        return True
    except Exception:
        pass
    # 3) ImageMagick (never Windows' convert.exe, which formats disks)
    tool = shutil.which("magick") or (shutil.which("convert") if os.name != "nt" else None)
    if tool:
        r = subprocess.run([tool, "-background", "white", "-density", "96", str(svg_path), str(png)],
                           capture_output=True, text=True)
        return r.returncode == 0 and png.exists()
    return False


def main():
    root = Path(__file__).resolve().parent.parent
    covers = load_covers()
    keys = sys.argv[1:] or list(covers)
    for key in keys:
        if key not in covers:
            print(f"skip {key}: not in covers.json"); continue
        folder = ("intro" if key == "0" else
                  f"module_{int(key[1:]):02d}" if key.startswith("m") and key[1:].isdigit() else key)
        out = root / "assets" / folder / "cover.svg"
        out.parent.mkdir(parents=True, exist_ok=True)
        out.write_text(generate_cover_svg(key, covers[key]), encoding="utf-8")
        print("wrote", out, "| png:", "yes" if render_png(out) else "no renderer found")


if __name__ == "__main__":
    main()
