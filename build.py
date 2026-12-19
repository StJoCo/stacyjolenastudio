"""Build the Stacy Jolena Studio site into public/.

Plain Python 3 standard library only — no packages to install.

    python3 build.py            # build into public/
    python3 build.py --serve    # build, then preview at http://localhost:8000

Content lives in content/pages/*.html. Each file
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
            on = current == target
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


DEFAULT_CTA = ('<a class="pill" href="/contact">Contact us</a>\n'
               '  <a class="pill" href="/testimonials">Testimonials</a>')


def cta_html(line):
    """Buttons above the footer. A page's "cta:" header line swaps the usual
    Contact us / Testimonials pair for one button:  cta: Button text | /link
    "cta: none" leaves the buttons off that page."""
    if line.lower() == "none":
        return ""
    if not line:
        inner = DEFAULT_CTA
    else:
        text, _, href = line.rpartition("|")
        inner = f'<a class="pill pill-wide" href="{html.escape(href.strip(), quote=True)}">{html.escape(text.strip())}</a>'
    return f'<div class="footer-cta">\n  {inner}\n</div>'


def render(path, title, description, body, *, image="", page_class="", extra_head="", banner="", cta=""):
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
        footer_cta=cta_html(cta),
    )


def write(path, content):
    # /lessons -> public/lessons.html. Cloudflare serves it at /lessons
    # (no trailing slash, matching the old Wix addresses).
    dest = os.path.join(OUT, path.strip("/") + ".html") if path != "/" else os.path.join(OUT, "index.html")
    os.makedirs(os.path.dirname(dest), exist_ok=True)
    with open(dest, "w", encoding="utf-8") as f:
        f.write(content)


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
                                banner=banner, page_class=f'page-{fn[:-5]}', cta=d.get("cta", "")))
        urls.append(d["path"])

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
                # /lessons -> lessons.html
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
