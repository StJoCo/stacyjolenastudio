"""One-time migration: turn each Wix blog post into content/posts/<name>.html.

Reads the post URLs from wix-capture.json, downloads each post page with curl
(cached in $TMPDIR/wix/posts), pulls the article body out of Wix's rich-content
markup, and writes clean HTML with a small header the site builder reads.

Usage (from the project root):  python3 -I migration/convert_posts.py
"""
import html as htmllib
import json
import os
import re
import subprocess
import sys
import unicodedata
import urllib.parse
from html.parser import HTMLParser

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
BASE = "https://www.stacyjolenastudio.com"
CACHE = os.path.join(os.environ.get("TMPDIR", "/tmp"), "wix", "posts")
OUT = os.path.join(ROOT, "content", "posts")
os.makedirs(CACHE, exist_ok=True)
os.makedirs(OUT, exist_ok=True)


def fetch(url, dest):
    if os.path.exists(dest) and os.path.getsize(dest) > 10000:
        return open(dest, encoding="utf-8").read()
    subprocess.run(["curl", "-sL", "--max-time", "40", "--retry", "2", "-o", dest, url], check=True)
    return open(dest, encoding="utf-8").read()


class Body(HTMLParser):
    """Convert Wix rich-content HTML into plain semantic HTML."""

    KEEP = {"p": "p", "h1": "h2", "h2": "h2", "h3": "h3", "h4": "h4", "h5": "h4", "h6": "h4",
            "ul": "ul", "ol": "ol", "li": "li", "blockquote": "blockquote",
            "strong": "strong", "b": "strong", "em": "em", "i": "em"}

    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.out = []
        self.stack = []  # tags we emitted, for closing in order
        self.images = []
        self.skip = 0

    def handle_starttag(self, tag, attrs):
        a = dict(attrs)
        if tag in ("script", "style", "svg", "button"):
            self.skip += 1
            self.stack.append(("skip", tag))
            return
        if self.skip:
            self.stack.append((None, tag))
            return
        if tag == "div" and "data-ricos-paragraph" in a:
            tag = "p"
        if tag == "br":
            self.out.append("<br>")
            return
        if tag == "a" and a.get("href"):
            href = a["href"].replace(BASE, "") or "/"
            ext = href.startswith("http")
            attrs_out = f' href="{htmllib.escape(href, quote=True)}"'
            if ext:
                attrs_out += ' target="_blank" rel="noopener"'
            self.out.append(f"<a{attrs_out}>")
            self.stack.append(("a", tag))
            return
        if tag == "iframe" and a.get("src"):
            src = a["src"]
            if "youtube" in src or "vimeo" in src:
                self.out.append(f'<div class="embed"><iframe src="{htmllib.escape(src, quote=True)}" loading="lazy" allowfullscreen></iframe></div>')
            self.stack.append((None, tag))
            return
        if tag == "wow-image" and a.get("data-image-info"):
            try:
                info = json.loads(a["data-image-info"])
                uri = info.get("imageData", {}).get("uri")
                if uri:
                    self.images.append(uri)
                    alt = info.get("imageData", {}).get("alt") or ""
                    self.out.append(f'<img src="/images/{uri}" alt="{htmllib.escape(alt, quote=True)}" loading="lazy">')
            except ValueError:
                pass
        mapped = self.KEEP.get(tag)
        if mapped:
            self.out.append(f"<{mapped}>")
            self.stack.append((mapped, tag))
        else:
            self.stack.append((None, tag))

    def handle_endtag(self, tag):
        # pop to the matching start tag
        for i in range(len(self.stack) - 1, -1, -1):
            if self.stack[i][1] == tag or (tag == "div" and self.stack[i][1] == "div"):
                emitted, _ = self.stack[i]
                for e, _t in reversed(self.stack[i + 1:]):
                    self._close(e)
                del self.stack[i:]
                self._close(emitted)
                return

    def _close(self, emitted):
        if emitted == "skip":
            self.skip = max(0, self.skip - 1)
        elif emitted:
            self.out.append(f"</{emitted}>")

    def handle_data(self, d):
        if not self.skip:
            self.out.append(htmllib.escape(d, quote=False))

    def result(self):
        s = "".join(self.out)
        s = re.sub(r"<p>\s*(<br>)?\s*</p>", "", s)  # empty lines
        s = re.sub(r"<(strong|em)>\s*</\1>", "", s)
        s = re.sub(r"(</(p|h2|h3|h4|ul|ol|blockquote|div)>)", r"\1\n", s)
        return s.strip()


def file_name(slug):
    s = unicodedata.normalize("NFKD", slug).encode("ascii", "ignore").decode()
    return s.strip("_-").lower() or "post"


def main():
    pages = json.load(open(os.path.join(ROOT, "migration", "wix-capture.json"), encoding="utf-8"))
    posts = [p for p in pages if p["kind"] == "blog-posts"]
    report = []
    for p in posts:
        url = p["final_url"]
        slug = p["path"].split("/post/", 1)[1]
        name = file_name(slug)
        raw = fetch(url, os.path.join(CACHE, name + ".html"))

        meta = {}
        for m in re.finditer(r'<script type="application/ld\+json"[^>]*>(.*?)</script>', raw, re.S):
            try:
                j = json.loads(m.group(1))
            except ValueError:
                continue
            if isinstance(j, dict) and j.get("@type") == "BlogPosting":
                meta = j
        cats = re.findall(r'href="https://www\.stacyjolenastudio\.com/blog/categories/([a-z0-9-]+)"', raw)

        a = raw.find('data-hook="rcv-block-first"')
        b = raw.find('data-hook="rcv-block-last"')
        if a < 0 or b < 0:
            print("!! no body found:", slug, file=sys.stderr)
            continue
        start = raw.rfind("<", 0, a)
        parser = Body()
        parser.feed(raw[start:b])
        body = parser.result()

        # Wix's "hero" slot on these posts only holds the site logo, so no
        # per-post image is carried over.
        hero = None
        hm = None and re.search(r'data-hook="post-hero-image".{0,4000}?"uri":"([^"]+)"', raw.replace("&quot;", '"'), re.S)
        if hm:  # disabled, see above
            hero = urllib.parse.unquote(hm.group(1))

        header = {
            "title": meta.get("headline") or p["title"],
            "slug": slug,
            "date": (meta.get("datePublished") or "")[:10],
            "updated": (meta.get("dateModified") or "")[:10],
            "author": (meta.get("author") or {}).get("name", "Stacy Collins"),
            "category": cats[0] if cats else "",
            "description": re.sub(r"\s+", " ", meta.get("description") or p.get("description") or "")[:300],
            "image": hero or "",
        }
        with open(os.path.join(OUT, name + ".html"), "w", encoding="utf-8") as f:
            for k, v in header.items():
                f.write(f"{k}: {v}\n")
            f.write("---\n")
            f.write(body + "\n")
        report.append((slug, header["date"], len(body), len(parser.images) + (1 if hero else 0)))
    for r in sorted(report, key=lambda r: r[1]):
        print(f"{r[1]}  {r[0]:55} body={r[2]:5} imgs={r[3]}")
    print(f"converted {len(report)} of {len(posts)} posts")


if __name__ == "__main__":
    main()
