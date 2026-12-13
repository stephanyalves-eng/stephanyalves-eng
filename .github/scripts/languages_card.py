"""Render the languages card: the share of code by language across the owner's public repositories.

Replaces the hosted top-languages card, whose fixed GitHub language colors made
TypeScript, Python and PLpgSQL three near-identical blues. Colors here come from
the profile palette and are assigned by rank, so neighbours always contrast.

Writes a light card to <output.svg> and a dark one next to it (<output>-dark.svg), for the
README's <picture> element to switch with the viewer's GitHub theme.

Usage: GITHUB_TOKEN=... python .github/scripts/languages_card.py <username> <output.svg>
"""

import json
import os
import sys
import urllib.request
from xml.sax.saxutils import escape

MAX_LANGS = 6

# Stephany Alves Design System 2.0. Each palette is ranked so neighbouring segments contrast on its card.
# The dark palette lightens Blue and Plum, which have too little contrast on Deep Forest.
THEMES = {
    "light": dict(bg="#F6F3E8", border="#E7E2D9", title="#06402B", text="#2B2F2E", muted="#4F615A", track="#E7E2D9",
                  palette=["#06402B", "#C97A3A", "#376C8C", "#8FAF9E", "#705477", "#8A4A1C"], other="#A6B0A9"),
    "dark": dict(bg="#06402B", border="#3D6B58", title="#FBF9F4", text="#F6F3E8", muted="#C5D3CB", track="#2B2F2E",
                 palette=["#8FAF9E", "#C97A3A", "#7FA9C4", "#F6F3E8", "#A98DB0", "#D9A77E"], other="#6F857A"),
}


def api(path):
    req = urllib.request.Request(f"https://api.github.com{path}")
    req.add_header("Accept", "application/vnd.github+json")
    token = os.environ.get("GITHUB_TOKEN")
    if token:
        req.add_header("Authorization", f"Bearer {token}")
    with urllib.request.urlopen(req, timeout=30) as resp:
        return json.load(resp)


def language_bytes(user):
    totals = {}
    for repo in api(f"/users/{user}/repos?type=owner&per_page=100"):
        if repo["fork"] or repo["name"].lower() == user.lower():
            continue
        for lang, size in api(f"/repos/{repo['full_name']}/languages").items():
            totals[lang] = totals.get(lang, 0) + size
    return totals


def top_shares(totals):
    total = sum(totals.values())
    ranked = sorted(totals.items(), key=lambda kv: kv[1], reverse=True)
    shares = [(lang, size / total) for lang, size in ranked[:MAX_LANGS]]
    rest = sum(size for _, size in ranked[MAX_LANGS:])
    if rest:
        # Fold the tail into the last slot so the legend never exceeds six rows.
        shares = shares[: MAX_LANGS - 1] + [("Other", (rest + ranked[MAX_LANGS - 1][1]) / total)]
    return shares


def render(shares, theme):
    t = THEMES[theme]
    width, height, pad = 495, 200, 25
    bar_y, bar_w, bar_h = 62, width - 2 * pad, 10
    parts = [
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{width}" height="{height}" viewBox="0 0 {width} {height}" role="img" aria-labelledby="t d">',
        '<title id="t">Most Used Languages</title>',
        '<desc id="d">' + escape(", ".join(f"{lang} {share:.1%}" for lang, share in shares)) + "</desc>",
        "<style>text{font-family:'IBM Plex Sans','Segoe UI',Ubuntu,'Helvetica Neue',Arial,sans-serif}"
        f".title{{font-family:'Newsreader',Georgia,'Times New Roman',serif;font-size:22px;font-weight:400;fill:{t['title']}}}"
        f".lang{{font-size:13px;fill:{t['text']}}}.pct{{font-size:13px;fill:{t['muted']}}}</style>",
        f'<rect x="0.5" y="0.5" width="{width - 1}" height="{height - 1}" rx="8" fill="{t['bg']}" stroke="{t['border']}"/>',
        f'<text class="title" x="{pad}" y="38">Most Used Languages</text>',
        f'<clipPath id="bar"><rect x="{pad}" y="{bar_y}" width="{bar_w}" height="{bar_h}" rx="5"/></clipPath>',
        f'<rect x="{pad}" y="{bar_y}" width="{bar_w}" height="{bar_h}" rx="5" fill="{t['track']}"/>',
        '<g clip-path="url(#bar)">',
    ]
    colors = [t['other'] if lang == "Other" else t['palette'][i] for i, (lang, _) in enumerate(shares)]
    x = pad
    for (lang, share), color in zip(shares, colors):
        w = share * bar_w
        # A 1px gap between segments keeps adjacent colors readable.
        parts.append(f'<rect x="{x:.2f}" y="{bar_y}" width="{max(w - 1, 0.5):.2f}" height="{bar_h}" fill="{color}"/>')
        x += w
    parts.append("</g>")

    col_x, row_y, row_h = [pad, pad + 235], 100, 30
    for i, ((lang, share), color) in enumerate(zip(shares, colors)):
        cx, cy = col_x[i % 2], row_y + (i // 2) * row_h
        parts.append(f'<circle cx="{cx + 6}" cy="{cy - 4}" r="6" fill="{color}"/>')
        parts.append(f'<text class="lang" x="{cx + 20}" y="{cy}">{escape(lang)}</text>')
        parts.append(f'<text class="pct" x="{cx + 215}" y="{cy}" text-anchor="end">{share:.1%}</text>')
    parts.append("</svg>")
    return "\n".join(parts) + "\n"


def main():
    user, out = sys.argv[1], sys.argv[2]
    shares = top_shares(language_bytes(user))
    stem, ext = os.path.splitext(out)
    for theme, path in (("light", out), ("dark", f"{stem}-dark{ext}")):
        with open(path, "w", encoding="utf-8", newline="\n") as f:
            f.write(render(shares, theme))


if __name__ == "__main__":
    main()
