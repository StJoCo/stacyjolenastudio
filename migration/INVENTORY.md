# Wix site inventory: stacyjolenastudio.com

Captured from the live Wix site on 2026-12-18. Raw text, headings and images for
every page are in `wix-capture.json`.

## Where things stand (Dec 2026)

| Piece | Provider | Notes |
|---|---|---|
| Domain registration | Wix | Renews Jul 27, 2027. Transfer away before then. |
| DNS | Wix (`ns6/ns7.wixdns.net`) | Must copy email records before switching. |
| Website | Wix Premium "Core" → Cloudflare Workers | Wix renews Aug 7, 2027. Turn off auto-renew after launch. |
| Email | Google Workspace | **Billing moved from Wix to Google directly, Dec 2026.** |
| Google Business Profile | Stacy's Google account | Independent of Wix. |

### DNS records to recreate at the new DNS host

| Name | Type | Value |
|---|---|---|
| `@` | MX | `1 aspmx.l.google.com` (or Google's five-record set: `aspmx`, `alt1`–`alt4`) |
| `@` | TXT | `v=spf1 include:_spf.google.com ~all` |
| `@` | TXT | `google-site-verification=XyJQ9nSqHFtSZNW499i9iQlLaAhiPFCTB1721hnMy_4` |
| `_dmarc` | TXT | `v=DMARC1; p=none; rua=mailto:info@stacyjolenastudio.com` (replaces Wix's CNAME to `_dmarc.wixemails.com`) |
| `google._domainkey` | TXT | **New:** generate in Google Admin → Apps → Gmail → Authenticate email (DKIM is not set up today) |
| `www` | CNAME | Set by Cloudflare when the domain is added to the Worker as a custom domain |

## Pages (84 URLs in the Wix sitemap)

### Kept, same address

| Address | Page | Notes |
|---|---|---|
| `/` | Home | Rebuilt: Wix home was only a banner image |
| `/stacy` | About Stacy | |
| `/studio` | About the Studio | |
| `/lessons` | Private Lessons | Prices, contract sample PDF |
| `/coaching` | Repertoire Coaching | $50 / $75 / $100 |
| `/live` | Live Accompaniment | |
| `/recordings` | Music Recording | Quote requests by email |
| `/testimonials` | Testimonials | Only one testimonial was on the live page |
| `/book` | Book | Email-only booking (decided Dec 2026: no online booking) |
| `/contact` | Contact | Email and phone, no form |
| `/privacy` | Privacy Policy | Mentions credit-card data collected on the site: review once booking is decided |
| `/blog` | Blog | Removed Dec 2026 at Stacy's request: 301 to `/` |
| `/blog/categories/musical-theatre-listening` | Blog category | Removed: 301 to `/` |
| `/post/<name>` | 59 blog posts | Removed: 301 to `/` (the posts are still in the git history) |

### Blog posts whose address changes (301 redirect)

| Old | New |
|---|---|
| `/post/_cats` | `/post/cats` |
| `/post/_aida` | `/post/aida` |
| `/post/_honk` | `/post/honk` |
| `/post/_1776` | `/post/1776` |
| `/post/amélie` | `/post/amelie` |

### Retired (301 redirect)

| Old | Goes to | Why |
|---|---|---|
| `/covid`, `/copy-of-covid-19-policy` | `/` | Outdated policy |
| `/copy-of-private-lessons` | `/lessons` | Wix duplicate draft |
| `/members`, `/resources` | `/` | Wix members-only area, no longer used (confirmed by Stacy, Dec 2026) |
| `/events`, `/event-details/sjs-holiday-recital-2019` | `/` | Only event was Dec 2019 |
| `/service-page/coaching-*` | `/coaching` | Wix Bookings service pages |
| `/service-page/music-recording` | `/recordings` | Wix Bookings service page |
| `/_files/ugd/16b44b_3101…pdf` | `/files/stacy-jolena-studio-contract-sample.pdf` | Contract sample |

All redirects live in `static/_redirects`.

## Wix features that need a replacement

| Wix feature | Used on | Interim | Options |
|---|---|---|---|
| Bookings (coaching 30/45/60, recording) | `/book` | **Decided:** book by email | — |
| Contact form | `/contact` | **Decided:** email and phone | — |
| Quote request form | `/recordings` | **Decided:** email | — |
| Members area | `/members`, `/resources` | **Decided:** retired, not needed | — |
| Events | `/events` | Retired | Add a page if events return |

## Images

| Wix file | Used on | Whose | Plan |
|---|---|---|---|
| `16b44b_00ba268f…~mv2.png` | every page | Stacy's (logo) | Download |
| `16b44b_ab34893e…~mv2.jpg` | home, lessons | Stacy's | Download |
| `16b44b_0a89abc7…~mv2.jpg` | /stacy | Stacy's (portrait) | Download |
| `16b44b_3945564d…~mv2…jpg` | /live | Stacy's | Download |
| `16b44b_f33ad0e8…~mv2.png` | /events | Stacy's | Download (events page retired) |
| `4936f63a…jpg` | /recordings | Wix stock | Replace: licensed for Wix sites only |
| `7308487655…jpg` | /coaching | Wix stock | Replace: licensed for Wix sites only |
| `11062b_49bd140f…~mv2.jpg` | /covid | Wix stock | Not needed (page retired) |
| `fdcfaba150fc…png` | every page | Wix icon | Not needed |
| `16b44b_31011d5e….pdf` | /lessons | Stacy's (contract sample) | Download |

Files starting `16b44b_` were uploaded by Stacy; the others come from Wix's media library.
