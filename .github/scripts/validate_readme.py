"""Check README.md for problems that would break the profile page without any error message.

Checks
1. Every local file the README points to (src, srcset, href, Markdown links and images) exists.
2. Each auto-updated block has exactly one START and one END marker, in that order.
3. Every <picture> holds an <img> with alt text, and every <img> has an alt attribute.
4. Numbered section headings run 01, 02, 03... without gaps or repeats.
5. No color from the retired v1 palette is left in the README or in assets/*.svg.

Usage: python .github/scripts/validate_readme.py   (exit code 1 lists every problem found)
"""

import glob
import os
import re
import sys
from urllib.parse import unquote, urlparse

ROOT = os.path.join(os.path.dirname(__file__), "..", "..")
README = os.path.join(ROOT, "README.md")
MARKERS = [("<!-- BLOG-POST-LIST:START -->", "<!-- BLOG-POST-LIST:END -->"),
           ("<!--START_SECTION:activity-->", "<!--END_SECTION:activity-->")]
OLD_PALETTE = ["0B302B", "35D58A", "1E5246", "123D35", "D2DED7", "8FA99D", "B9E8CF", "5E7F73"]


def local_targets(text):
    found = re.findall(r'(?:src|href)="([^"]+)"', text)
    for srcset in re.findall(r'srcset="([^"]+)"', text):
        found += [part.strip().split(" ")[0] for part in srcset.split(",")]
    found += re.findall(r"\]\(([^)\s]+)\)", text)
    for target in found:
        url = urlparse(target)
        if url.scheme or target.startswith(("#", "mailto:", "//")):
            continue
        yield unquote(url.path)


def main():
    text = open(README, encoding="utf-8").read()
    problems = []

    for target in sorted(set(local_targets(text))):
        if not os.path.exists(os.path.join(ROOT, target)):
            problems.append(f"missing local file: {target}")

    for start, end in MARKERS:
        a, b = text.count(start), text.count(end)
        if a != 1 or b != 1:
            problems.append(f"marker {start} appears {a} times and its END {b} times (expected 1 and 1)")
        elif text.index(start) > text.index(end):
            problems.append(f"marker {end} comes before {start}")

    for block in re.findall(r"<picture>(.*?)</picture>", text, flags=re.S):
        if not re.search(r'<img[^>]*\salt="[^"]+"', block):
            problems.append("a <picture> has no <img> with alt text: " + " ".join(block.split())[:90])
    for img in re.findall(r"<img\b[^>]*>", text):
        if "alt=" not in img:
            problems.append("an <img> has no alt attribute: " + img[:90])

    numbers = [int(n) for n in re.findall(r"^### (\d\d) · ", text, flags=re.M)]
    if numbers != list(range(1, len(numbers) + 1)):
        problems.append(f"section numbers are {numbers}, expected 1 to {len(numbers)} in order")

    for path in [README] + glob.glob(os.path.join(ROOT, "assets", "**", "*.svg"), recursive=True):
        content = open(path, encoding="utf-8").read().upper()
        old = [c for c in OLD_PALETTE if c in content]
        if old:
            problems.append(f"retired v1 colors {old} in {os.path.relpath(path, ROOT)}")

    if problems:
        print("README check failed:")
        for p in problems:
            print(" -", p)
        sys.exit(1)
    print(f"README check passed ({len(numbers)} sections, {text.count('<picture>')} pictures).")


if __name__ == "__main__":
    main()
