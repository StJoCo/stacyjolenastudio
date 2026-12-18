# Stacy Jolena Studio website

The site for stacyjolenastudio.com, moving off Wix. Plain HTML pages plus a
small Python build script: nothing to install, no WordPress, no page builder.

## How it fits together

```
content/pages/   one file per page (home, lessons, coaching, …)
content/posts/   one file per blog post
templates/       the layout every page shares (header, menu, footer)
static/          CSS, JavaScript, images and files copied as-is
build.py         turns the above into the finished site in public/
vercel.json      hosting settings and redirects from old Wix addresses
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

Vercel builds the site with `python3 build.py` and serves `public/`. See
`vercel.json`. The site is not deployed yet: see `migration/INVENTORY.md`
for the switch-over plan.
