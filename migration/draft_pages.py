"""One-time migration: draft content/pages/*.html from the captured Wix page text.

The drafts keep Stacy's wording but none of Wix's layout; each page is meant
to be reviewed and tidied by hand afterwards.

Usage (from the project root):  python3 -I migration/draft_pages.py
"""
import html
import json
import os
from collections import Counter

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(ROOT, "content", "pages")
os.makedirs(OUT, exist_ok=True)

# Wix path -> (new file name, new path). Pages not listed here are retired
# and redirected (see vercel.json).
KEEP = {
    "/": ("home", "/"),
    "/studio": ("studio", "/studio"),
    "/stacy": ("stacy", "/stacy"),
    "/lessons": ("lessons", "/lessons"),
    "/coaching": ("coaching", "/coaching"),
    "/live": ("live", "/live"),
    "/recordings": ("recordings", "/recordings"),
    "/testimonials": ("testimonials", "/testimonials"),
    "/book": ("book", "/book"),
    "/contact": ("contact", "/contact"),
    "/privacy": ("privacy", "/privacy"),
}
# Leftover Wix widget text that should not become content.
NOISE = {"Send", "Success! Message received.", "Book Now", "Read More", "Search", "All Posts", "​", "SCHEDULE YOUR SESSION ONLINE!"}

pages = {p["path"]: p for p in json.load(open(os.path.join(ROOT, "migration", "wix-capture.json"), encoding="utf-8"))}
common = Counter()
for p in pages.values():
    common.update(set(p["text"].split("\n")))
nav_lines = {line for line, n in common.items() if n >= len(pages) * 0.8}

for wix_path, (name, new_path) in KEEP.items():
    p = pages[wix_path]
    heads = {h.split(": ", 1)[1]: h.split(": ", 1)[0] for h in p["headings"]}
    lines = [l for l in p["text"].split("\n") if l not in nav_lines and l.strip() not in NOISE]
    if lines and lines[0] == p["title"]:
        lines = lines[1:]
    body = []
    for line in lines:
        esc = html.escape(line, quote=False)
        if line in heads:
            body.append(f"<h2>{esc}</h2>")
        else:
            body.append(f"<p>{esc}</p>")
    title = p["title"].replace("Stac Jolena", "Stacy Jolena")
    with open(os.path.join(OUT, name + ".html"), "w", encoding="utf-8") as f:
        f.write(f"title: {title}\n")
        f.write(f"description: {p['description']}\n")
        f.write(f"path: {new_path}\n")
        f.write("---\n")
        f.write("\n".join(body) + "\n")
    print(f"{new_path:15} {len(body):3} blocks")
