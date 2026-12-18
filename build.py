"""Build the Stacy Jolena Studio site into public/.

Plain Python 3 standard library only — no packages to install.

    python3 build.py            # build into public/
    python3 build.py --serve    # build, then preview at http://localhost:8000

Content lives in content/pages/*.html and content/posts/*.html. Each file
starts with "key: value" lines, then a line with just ---, then the HTML body.
"""
import datetime as dt
import html
import os
import re
import shutil
import sys
from string import Template

ROOT = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(ROOT, "public")
SITE = "https://www.stacyjolenastudio.com"
NAME = "Stacy Jolena Studio"

CATEGORIES = {"musical-theatre-listening": "Musical Theatre Listening"}

# Main menu: (label, path) or (label, [(label, path), ...]) for a dropdown.
NAV = [
    ("Home", "/"),
    ("About", [("About Stacy", "/stacy"), ("About the Studio", "/studio")]),
    ("Services", [
        ("Private Lessons", "/lessons"),
        ("Repertoire Coaching", "/coaching"),
        ("Live Accompaniment", "/live"),
        ("Music Recording", "/recordings"),
    ]),
    ("Testimonials", "/testimonials"),
    ("Blog", "/blog"),
    ("Book", "/book"),
    ("Contact", "/contact"),
]


def read_doc(path):
    raw = open(path, encoding="utf-8").read()
    head, sep, body = raw.partition("\n---\n")
    if not sep:
        raise SystemExit(f"{path}: missing the --- line between the header and the body")
    meta = {}
    for line in head.splitlines():
        if line.strip():
            k, _, v = line.partition(":")
            meta[k.strip()] = v.strip()
    meta["body"] = body.strip()
    return meta


def nav_html(current):
    items = []
    for label, target in NAV:
        if isinstance(target, list):
            active = any(current == p for _, p in target)
            sub = "".join(
                f'<li><a href="{p}"{" aria-current=page" if current == p else ""}>{html.escape(l)}</a></li>'
                for l, p in target
            )
            items.append(
                f'<li class="has-sub{" active" if active else ""}"><button type="button" aria-expanded="false">'
                f'{html.escape(label)}</button><ul>{sub}</ul></li>'
            )
        else:
            on = current == target or (target == "/blog" and current.startswith(("/blog", "/post/")))
            items.append(f'<li><a href="{target}"{" aria-current=page" if on else ""}>{html.escape(label)}</a></li>')
    return "".join(items)


LAYOUT = Template(open(os.path.join(ROOT, "templates", "base.html"), encoding="utf-8").read())


def banner_html(meta, body):
    """Full-width banner above a page, set by a "banner:" header line.

    banner: lessons-keys  -> photo static/images/lessons-keys-1600.jpg (and -800.jpg)
    banner: navy          -> plain navy band, no photo
    The page's first <h1> moves into the banner.
    """
    name = meta.get("banner", "")
    if not name:
        return "", body, ""
    m = re.search(r"<h1>(.*?)</h1>\s*", body, re.S)
    heading = m.group(1) if m else html.escape(meta["title"].split("|")[-1].strip())
    if m:
        body = body[:m.start()] + body[m.end():]
    if name == "navy":
        return f'<section class="page-banner plain"><h1>{heading}</h1></section>', body, ""
    alt = html.escape(meta.get("banner_alt", ""), quote=True)
    img = (f'<img src="/images/{name}-1600.jpg" srcset="/images/{name}-800.jpg 800w, '
           f'/images/{name}-1600.jpg 1600w" sizes="100vw" alt="{alt}" fetchpriority="high">')
    return f'<section class="page-banner">{img}<h1>{heading}</h1></section>', body, f"{name}-1600.jpg"


def render(path, title, description, body, *, image="", page_class="", extra_head="", banner=""):
    full_title = title if NAME in title else f"{title} | {NAME}"
    og_image = f"{SITE}/images/{image or 'welcome-1600.jpg'}"
    return LAYOUT.substitute(
        title=html.escape(full_title),
        description=html.escape(description, quote=True),
        canonical=SITE + (path if path != "/" else ""),
        og_image=og_image,
        nav=nav_html(path),
        body=body,
        banner=banner,
        page_class=page_class,
        extra_head=extra_head,
        year=dt.date.today().year,
    )


def write(path, content):
    # /lessons -> public/lessons.html. Cloudflare serves it at /lessons
    # (no trailing slash, matching the old Wix addresses).
    dest = os.path.join(OUT, path.strip("/") + ".html") if path != "/" else os.path.join(OUT, "index.html")
    os.makedirs(os.path.dirname(dest), exist_ok=True)
    with open(dest, "w", encoding="utf-8") as f:
        f.write(content)


def nice_date(iso):
    if not iso:
        return ""
    d = dt.date.fromisoformat(iso)
    return d.strftime("%B ") + str(d.day) + d.strftime(", %Y")


def post_card(p):
    return (
        f'<li class="post-card"><a href="{p["url"]}"><h2>{html.escape(p["title"])}</h2>'
        f'<p class="meta">{nice_date(p["date"])}</p>'
        f'<p>{html.escape(p["description"][:160])}{"…" if len(p["description"]) > 160 else ""}</p></a></li>'
    )


def main():
    if os.path.isdir(OUT):
        shutil.rmtree(OUT)
    shutil.copytree(os.path.join(ROOT, "static"), OUT)
    urls = []

    # Pages
    pages_dir = os.path.join(ROOT, "content", "pages")
    for fn in sorted(os.listdir(pages_dir)):
        if not fn.endswith(".html"):
            continue
        d = read_doc(os.path.join(pages_dir, fn))
        banner, inner, image = banner_html(d, d["body"])
        body = f'<article class="page">{inner}</article>'
        write(d["path"], render(d["path"], d["title"], d.get("description", ""), body, image=image,
                                banner=banner, page_class=f'page-{fn[:-5]}'))
        urls.append(d["path"])

    # Blog posts
    posts_dir = os.path.join(ROOT, "content", "posts")
    posts = []
    for fn in sorted(os.listdir(posts_dir)):
        if fn.endswith(".html"):
            d = read_doc(os.path.join(posts_dir, fn))
            d["name"] = fn[:-5]
            d["url"] = f"/post/{d['name']}"
            posts.append(d)
    posts.sort(key=lambda p: (p["date"], p["title"]), reverse=True)
    for p in posts:
        cat = p.get("category", "")
        cat_link = (f' · <a href="/blog/categories/{cat}">{html.escape(CATEGORIES.get(cat, cat))}</a>'
                    if cat else "")
        hero = (f'<img class="post-hero" src="/images/{p["image"]}" alt="" width="1200" height="630">'
                if p.get("image") else "")
        body = (
            f'<article class="post"><p class="back"><a href="/blog">← All posts</a></p>{hero}'
            f'<h1>{html.escape(p["title"])}</h1>'
            f'<p class="meta">{html.escape(p.get("author", ""))} · {nice_date(p["date"])}{cat_link}</p>'
            f'{p["body"]}</article>'
        )
        ld = ('<script type="application/ld+json">{"@context":"https://schema.org","@type":"BlogPosting",'
              f'"headline":{_json(p["title"])},"datePublished":{_json(p["date"])},'
              f'"dateModified":{_json(p.get("updated") or p["date"])},'
              f'"author":{{"@type":"Person","name":{_json(p.get("author", ""))}}}}}</script>')
        write(p["url"], render(p["url"], p["title"], p["description"], body, image=p.get("image", ""),
                               page_class="page-post", extra_head=ld))
        urls.append(p["url"])

    # Blog index and category pages
    intro = '<h1>Blog</h1>'
    write("/blog", render("/blog", "Blog", f"News and musical theatre listening guides from {NAME}.",
                          f'<section class="blog">{intro}<ul class="post-list">{"".join(map(post_card, posts))}</ul></section>',
                          page_class="page-blog"))
    urls.append("/blog")
    for slug, label in CATEGORIES.items():
        in_cat = [p for p in posts if p.get("category") == slug]
        path = f"/blog/categories/{slug}"
        write(path, render(path, label, f"{label} posts from {NAME}.",
                           f'<section class="blog"><p class="back"><a href="/blog">← All posts</a></p>'
                           f'<h1>{html.escape(label)}</h1><ul class="post-list">{"".join(map(post_card, in_cat))}</ul></section>',
                           page_class="page-blog"))
        urls.append(path)

    # 404, sitemap, robots
    with open(os.path.join(OUT, "404.html"), "w", encoding="utf-8") as f:
        f.write(render("/404", "Page not found", "",
                       '<article class="page"><h1>Page not found</h1><p>Sorry, that page has moved or no longer exists.</p>'
                       '<p><a href="/">Go to the home page</a> or <a href="/contact">contact us</a>.</p></article>'))
    sm = ['<?xml version="1.0" encoding="UTF-8"?>', '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">']
    sm += [f"<url><loc>{SITE}{u if u != '/' else ''}</loc></url>" for u in urls]
    sm.append("</urlset>")
    with open(os.path.join(OUT, "sitemap.xml"), "w", encoding="utf-8") as f:
        f.write("\n".join(sm) + "\n")
    with open(os.path.join(OUT, "robots.txt"), "w", encoding="utf-8") as f:
        f.write(f"User-agent: *\nAllow: /\n\nSitemap: {SITE}/sitemap.xml\n")

    # Lets anyone check which build is live: /version.txt
    with open(os.path.join(OUT, "version.txt"), "w", encoding="utf-8") as f:
        f.write(dt.datetime.now(dt.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ") + "\n")
    print(f"Built {len(urls)} pages into public/")


def _json(s):
    import json
    return json.dumps(s, ensure_ascii=False)


if __name__ == "__main__":
    main()
    if "--serve" in sys.argv:
        import functools
        import http.server

        class Preview(http.server.SimpleHTTPRequestHandler):
            """Serve /lessons from lessons.html, the way Cloudflare Pages does."""

            def translate_path(self, path):
                fs = super().translate_path(path)
                # /blog -> blog.html even though a blog/ folder exists too
                if not path.split("?")[0].endswith("/") and os.path.isfile(fs + ".html"):
                    return fs + ".html"
                # /lessons/ -> lessons.html too (Cloudflare redirects it to /lessons)
                if path.split("?")[0] not in ("", "/") and os.path.isfile(fs.rstrip("/") + ".html"):
                    return fs.rstrip("/") + ".html"
                return fs

            def send_error(self, code, message=None, explain=None):
                if code == 404:
                    body = open(os.path.join(OUT, "404.html"), "rb").read()
                    self.send_response(404)
                    self.send_header("Content-Type", "text/html; charset=utf-8")
                    self.send_header("Content-Length", str(len(body)))
                    self.end_headers()
                    self.wfile.write(body)
                else:
                    super().send_error(code, message, explain)

        port = int(sys.argv[sys.argv.index("--serve") + 1]) if len(sys.argv) > sys.argv.index("--serve") + 1 else 8000
        handler = functools.partial(Preview, directory=OUT)
        print(f"Preview at http://localhost:{port}  (Ctrl+C to stop)")
        http.server.ThreadingHTTPServer(("127.0.0.1", port), handler).serve_forever()
