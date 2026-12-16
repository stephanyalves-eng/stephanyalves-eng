"""Render the profile banner: .github/banner/banner.html -> assets/banner.png (3200 x 800, 2x).

Edit the text, numbers or cards in banner.html, then run from the repository root:

    pip install playwright pillow
    python -m playwright install chromium
    python .github/banner/render.py

The design system fonts and the official C2 symbol (reversed, for dark surfaces) are
downloaded once from the procurement-market-briefs repository into .github/banner/.cache/,
which git ignores. The symbol is inlined unchanged, as the design system requires.
"""
import pathlib
import re
import urllib.request

from PIL import Image
from playwright.sync_api import sync_playwright

HERE = pathlib.Path(__file__).resolve().parent
ROOT = HERE.parent.parent
CACHE = HERE / ".cache"
SOURCE = "https://raw.githubusercontent.com/stephanyalves-eng/procurement-market-briefs/main"
FONTS = ["Newsreader.ttf", "Newsreader-Italic.ttf", "IBMPlexMono-Medium.ttf",
         "IBMPlexMono-Regular.ttf", "IBMPlexSans-Regular.ttf", "IBMPlexSans-Medium.ttf"]


def fetch(url, path):
    if not path.exists():
        path.parent.mkdir(parents=True, exist_ok=True)
        with urllib.request.urlopen(url, timeout=60) as resp:
            path.write_bytes(resp.read())


def main():
    for name in FONTS:
        fetch(f"{SOURCE}/fonts/{name}", CACHE / "fonts" / name)
    fetch(f"{SOURCE}/briefs/brand/c2-editorial-reversed.svg", CACHE / "c2-reversed.svg")

    svg = (CACHE / "c2-reversed.svg").read_text(encoding="utf-8")
    svg = re.sub(r'\s(width|height)="\d+"', "", svg[svg.find("<svg"):], count=2)
    page = CACHE / "banner.rendered.html"  # next to fonts/, so the relative font URLs resolve
    page.write_text((HERE / "banner.html").read_text(encoding="utf-8").replace("__SYMBOL__", svg), encoding="utf-8")

    shot = CACHE / "banner.png"
    with sync_playwright() as p:
        browser = p.chromium.launch()
        tab = browser.new_page(viewport={"width": 1600, "height": 400}, device_scale_factor=2)
        tab.goto(page.as_uri())
        tab.wait_for_timeout(700)
        loaded = tab.evaluate("[...document.fonts].filter(f => f.status === 'loaded').length")
        if loaded < 4:
            raise SystemExit(f"Only {loaded} design system fonts loaded; the banner would use fallback fonts.")
        tab.locator(".bn").screenshot(path=str(shot))
        browser.close()
    Image.open(shot).convert("RGB").save(ROOT / "assets" / "banner.png", optimize=True)
    print("Wrote assets/banner.png")


if __name__ == "__main__":
    main()
