"""Render the project highlight cards in assets/projects/, one light and one dark SVG per project.

The README shows them in a 2x2 grid with <picture>, so each viewer gets the card that
matches their GitHub theme. Edit PROJECTS and run the script again to change a card:

    python .github/scripts/project_cards.py
"""

import os
from xml.sax.saxutils import escape

OUT = os.path.join(os.path.dirname(__file__), "..", "..", "assets", "projects")
W, H = 600, 300

PROJECTS = [
    dict(slug="olist", eyebrow="Procurement analytics", title="Procurement analytics on Olist",
         sub="Spend concentration and a supplier scorecard on 99k orders",
         metric="60 of 633", label="sellers to act on first, by spend and score",
         tags=["SQL", "DuckDB", "Python", "Power BI"]),
    dict(slug="mine-to-port", eyebrow="Operations research", title="Mine-to-port planning",
         sub="Mine, rail and port constraints ranked by shadow price",
         metric="US$ 35.2M / month", label="from 6 Mt a year more high-grade mine and rail",
         tags=["Python", "PuLP", "Weibull", "Power BI"]),
    dict(slug="should-cost", eyebrow="Strategic sourcing", title="Wire harness should-cost",
         sub="Bottom-up cost model with a copper clause backtest",
         metric="USD 0.57M / year", label="savings potential, 88% with four suppliers",
         tags=["Python", "DuckDB", "Comex Stat", "Power BI"]),
    dict(slug="field-failure-spc", eyebrow="Supplier quality", title="Field failure and crimping SPC",
         sub="NHTSA and FAA failure modes linked to crimp height control",
         metric="Cpk 1.30", label="against 1.33 required: not ready for release",
         tags=["Python", "SPC", "PFMEA", "Streamlit"]),
]

# Stephany Alves Design System 2.0, light and dark themes.
THEMES = {
    "light": dict(bg="#F6F3E8", border="#E7E2D9", eyebrow="#4F615A", title="#06402B", sub="#4F615A", rule="#E7E2D9",
                  tag_bg="#FBF9F4", tag_border="#E7E2D9", tag_text="#2B2F2E", pill_bg="#06402B", pill_text="#FBF9F4"),
    "dark": dict(bg="#06402B", border="#3D6B58", eyebrow="#C5D3CB", title="#FBF9F4", sub="#C5D3CB", rule="#3D6B58",
                 tag_bg="#2B2F2E", tag_border="#3D6B58", tag_text="#F6F3E8", pill_bg="#F6F3E8", pill_text="#06402B"),
}
BRONZE = "#C97A3A"
MONO = "'IBM Plex Mono',Consolas,'DejaVu Sans Mono',monospace"
SERIF = "'Newsreader',Georgia,'Times New Roman',serif"
SANS = "'IBM Plex Sans','Segoe UI',Ubuntu,Helvetica,Arial,sans-serif"


def card(p, t):
    pad = 32
    parts = [
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="{W}" height="{H}" role="img" aria-labelledby="t d">',
        f'<title id="t">{escape(p["title"])}</title>',
        f'<desc id="d">{escape(p["sub"])}. {escape(p["metric"])}: {escape(p["label"])}. Complete.</desc>',
        f'<rect x="0.75" y="0.75" width="{W - 1.5}" height="{H - 1.5}" rx="8" fill="{t["bg"]}" stroke="{t["border"]}" stroke-width="1.5"/>',
        f'<rect x="{pad}" y="0.75" width="48" height="3" fill="{BRONZE}"/>',
        f'<rect x="{pad}" y="34" width="8" height="8" fill="{BRONZE}"/>',
        f'<text x="{pad + 16}" y="42" font-family="{MONO}" font-size="12" font-weight="500" letter-spacing="1.4" fill="{t["eyebrow"]}">{escape(p["eyebrow"].upper())}</text>',
    ]
    # status pill, top right
    pill_w = 104
    parts += [
        f'<rect x="{W - pad - pill_w}" y="24" width="{pill_w}" height="26" rx="13" fill="{t["pill_bg"]}"/>',
        f'<text x="{W - pad - pill_w / 2}" y="41.5" text-anchor="middle" font-family="{MONO}" font-size="11" font-weight="500" letter-spacing="1.2" fill="{t["pill_text"]}">✔ COMPLETE</text>',
        f'<text x="{pad}" y="92" font-family="{SERIF}" font-size="30" fill="{t["title"]}">{escape(p["title"])}</text>',
        f'<text x="{pad}" y="120" font-family="{SANS}" font-size="15" fill="{t["sub"]}">{escape(p["sub"])}</text>',
        f'<line x1="{pad}" y1="144" x2="{W - pad}" y2="144" stroke="{t["rule"]}" stroke-width="1"/>',
        f'<text x="{pad}" y="196" font-family="{SERIF}" font-size="40" fill="{t["title"]}">{escape(p["metric"])}</text>',
        f'<text x="{pad}" y="222" font-family="{SANS}" font-size="14" fill="{t["sub"]}">{escape(p["label"])}</text>',
    ]
    # tags, bottom left
    x = pad
    for tag in p["tags"]:
        w = 20 + 7.4 * len(tag)
        parts += [
            f'<rect x="{x}" y="246" width="{w:.1f}" height="26" rx="4" fill="{t["tag_bg"]}" stroke="{t["tag_border"]}"/>',
            f'<text x="{x + w / 2:.1f}" y="263.5" text-anchor="middle" font-family="{MONO}" font-size="12" fill="{t["tag_text"]}">{escape(tag)}</text>',
        ]
        x += w + 8
    parts.append("</svg>")
    return "\n".join(parts) + "\n"


def main():
    os.makedirs(OUT, exist_ok=True)
    for p in PROJECTS:
        for theme, suffix in (("light", ""), ("dark", "-dark")):
            with open(os.path.join(OUT, f"{p['slug']}{suffix}.svg"), "w", encoding="utf-8", newline="\n") as f:
                f.write(card(p, THEMES[theme]))


if __name__ == "__main__":
    main()
