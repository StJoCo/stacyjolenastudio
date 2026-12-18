# Stacy Jolena Studio website

The site for stacyjolenastudio.com, moving off Wix. Plain HTML pages plus a
small Python build script: nothing to install, no WordPress, no page builder.

## How it fits together

```
content/pages/   one file per page (home, lessons, coaching, …)
content/posts/   one file per blog post
templates/       the layout every page shares (header, menu, footer)
static/          CSS, JavaScript, images, files, and Cloudflare's _redirects
                 and _headers, all copied as-is
build.py         turns the above into the finished site in public/
wrangler.jsonc   Cloudflare settings: serve public/ as a static site
migration/       one-time scripts and notes from moving off Wix
```

Each content file starts with a few `key: value` lines, then `---`, then the
page's HTML:

```
title: Stacy Jolena Studio | Private Lessons
description: Shown in Google results.
path: /lessons
---
<h1>Private Lessons</h1>
<p>…</p>
```

Blog posts use `title`, `slug`, `date`, `updated`, `author`, `category`,
`description` and `image` (a file in `static/images/`, or blank).

## Build and preview

```bash
python3 build.py
```

```bash
python3 build.py --serve
```

The second command builds the site and serves it at http://localhost:8000.

## Publishing

Hosted on Cloudflare Workers (static assets only, free plan), connected to
github.com/StJoCo/stacyjolenastudio. Every push to `main` goes live
automatically.

Cloudflare build settings: build command `python3 build.py`, deploy command
`npx wrangler deploy` (reads `wrangler.jsonc`). `/lessons` is served from
`public/lessons.html`. Redirects from old Wix addresses are in
`static/_redirects`, response headers in `static/_headers`.
