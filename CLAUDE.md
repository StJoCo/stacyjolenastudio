# Stacy Jolena Studio website

Static site for stacyjolenastudio.com (Stacy Collins's music studio, Scarborough ON).
See README.md for the layout and migration/INVENTORY.md for the Wix move.

- Python 3.9 standard library only. Do not add packages, frameworks, a CMS or
  third-party scripts (fonts, analytics, widgets) without asking Stacy first:
  the point of this site is that nothing outside it is needed.
- Keep Stacy's wording on pages as written unless she asks for changes.
- Hosted on Cloudflare Workers static assets (free plan; Vercel's free plan is
  non-commercial only). Settings in wrangler.jsonc; pushes to main deploy.
- Every page or post that moves or is removed needs a 301 redirect in static/_redirects.
- After any change, run `python3 build.py` and check the page in the preview.
- Prices are in Canadian dollars.
- Commit as Stacy Collins <stacyjcollins@gmail.com>.
