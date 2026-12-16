"""Rewrite the "Latest writing" list in README.md from the Medium, DEV and Substack feeds, newest first.

Replaces the blog-post-workflow action, which stopped the whole run when one feed failed
(Substack answers 403 to some clients) and kept Medium's tracking parameters in the links.
A feed that fails here is reported and skipped; if every feed fails, the list is left as it is.

Usage: python .github/scripts/latest_writing.py README.md
"""

import re
import sys
import urllib.request
import xml.etree.ElementTree as ET
from email.utils import parsedate_to_datetime
from datetime import datetime

FEEDS = [
    "https://medium.com/feed/@stephany.alves",
    "https://dev.to/feed/stephanyalves",
    "https://signalstructuredispatch.substack.com/feed",
]
MAX_POSTS = 4
START, END = "<!-- BLOG-POST-LIST:START -->", "<!-- BLOG-POST-LIST:END -->"
# Some platforms refuse requests that do not look like a feed reader or browser.
HEADERS = {"User-Agent": "Mozilla/5.0 (compatible; profile-readme-feed-reader/1.0; +https://github.com/stephanyalves-eng)",
           "Accept": "application/rss+xml, application/atom+xml, application/xml;q=0.9, */*;q=0.8"}
ATOM = "{http://www.w3.org/2005/Atom}"


def fetch(url):
    req = urllib.request.Request(url, headers=HEADERS)
    with urllib.request.urlopen(req, timeout=30) as resp:
        return resp.read()


def parse(xml):
    root = ET.fromstring(xml)
    posts = []
    for item in root.iter("item"):  # RSS
        title, link, date = item.findtext("title"), item.findtext("link"), item.findtext("pubDate")
        if title and link and date:
            posts.append((parsedate_to_datetime(date), title.strip(), link.strip()))
    for entry in root.iter(f"{ATOM}entry"):  # Atom
        title = entry.findtext(f"{ATOM}title")
        link_el = entry.find(f"{ATOM}link")
        link = link_el.get("href") if link_el is not None else None
        date = entry.findtext(f"{ATOM}published") or entry.findtext(f"{ATOM}updated")
        if title and link and date:
            posts.append((datetime.fromisoformat(date.replace("Z", "+00:00")), title.strip(), link.strip()))
    return posts


def clean_link(url):
    # Medium appends ?source=rss-... to every feed link; the article URL works without it.
    return url.split("?source=rss")[0]


def line(when, title, link):
    title = re.sub(r"([\[\]])", r"\\\1", title)
    return f"- [{title}]({clean_link(link)}) · <sub>{when:%b} {when.day}, {when.year}</sub>"


def main():
    readme = sys.argv[1]
    posts, failed = [], []
    for url in FEEDS:
        try:
            got = parse(fetch(url))
            print(f"{url}: {len(got)} posts")
            posts += got
        except Exception as err:  # one bad feed must not block the others
            failed.append(url)
            print(f"::warning::{url} could not be read ({err}); its posts are skipped this run")
    if not posts:
        print("No feed could be read; the list is left unchanged.")
        return
    seen, unique = set(), []
    for when, title, link in sorted(posts, key=lambda p: p[0], reverse=True):
        if clean_link(link) not in seen:
            seen.add(clean_link(link))
            unique.append(line(when, title, link))
    text = open(readme, encoding="utf-8").read()
    a, b = text.index(START) + len(START), text.index(END)
    text = text[:a] + "\n" + "\n".join(unique[:MAX_POSTS]) + "\n" + text[b:]
    with open(readme, "w", encoding="utf-8", newline="\n") as f:
        f.write(text)


if __name__ == "__main__":
    main()
