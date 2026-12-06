# indylawrencewoods.org

The community website for Lawrence Woods, a neighborhood of about 118 homes in
Lawrence Township, Indianapolis.

It is a plain static website: HTML files and one stylesheet. There is no
database, no login, no plugins, and nothing to update. Anyone who can edit a
text file can maintain it.

## What's where

```
site/                    Everything that gets published
  index.html             Home page
  about/index.html       Each page is a folder with an index.html inside
  documents/  acr/  events/  news/  archive/
  404.html               Shown for addresses that don't exist
  assets/style.css       The one stylesheet for every page
  forms/                 The fillable ACR
  wp-content/uploads/    PDFs and images, kept at their old WordPress addresses
  _redirects             Old WordPress addresses -> new pages (Cloudflare Pages)
  _headers               Extra HTTP headers (Cloudflare Pages)
  ads.txt                Google AdSense publisher record
  robots.txt  sitemap.xml
tools/                   Helper scripts (not published)
PLAN.md                  The 2026-27 migration plan and checklist
old-media/               Local only (git-ignored): old WordPress files that are not on the site
tmp/                     Local only (git-ignored): scratch space
```

## Editing

1. Open the page's `index.html` in any text editor and change the text between the tags.
2. Preview it (see below).
3. Commit and push. Cloudflare publishes the change in about a minute.

Every page repeats the same header, navigation, and footer. If you change the
menu or footer, change it in **every** `index.html` (and `404.html`).
A project-wide find-and-replace in your editor does this in one step.

### Adding a document

1. Put the PDF in `site/files/` (create the folder the first time).
2. Add a line to the right list in `site/documents/index.html`, copying an existing line
   (PDF links open in a new tab, via `target="_blank"`):
   ```html
   <li><a href="/files/my-document.pdf" target="_blank" rel="noopener">My document</a> <span class="muted">(PDF, 200 KB)</span></li>
   ```

### Adding an event

The Events page lists past events by hand. Once the HOA's public Google
Calendar exists, uncomment the calendar block at the top of
`site/events/index.html` and paste in the calendar's embed address; after
that, new events are added in Google Calendar, not here.

### Adding a news post

Copy `site/news/our-old-website/` to a new folder under `site/news/`, edit the
title, date, and text, then add a link to it in `site/news/index.html` and its
address to `site/sitemap.xml`.

## Previewing

The simplest preview works for checking text and layout:

```sh
cd site && python3 -m http.server 8000     # then open http://localhost:8000
```

To also test the redirects in `_redirects`, use Cloudflare's local server
(needs Node.js):

```sh
npx wrangler pages dev site               # then open http://localhost:8788
python3 tools/check_links.py http://localhost:8788
```

`check_links.py` follows every internal link and checks that every old
WordPress address still redirects to the right page.

## Publishing

The repository is connected to Cloudflare Pages. Pushing to `main` publishes the
site. Pushing any other branch publishes a private preview at its own
`*.pages.dev` address, which is handy for showing the board a draft first.

Cloudflare Pages settings: no build command, build output directory `site`.

## Tools

| Script | What it does |
|---|---|
| `tools/check_links.py` | Checks links and old-URL redirects against a running copy of the site |
| `tools/make_fillable_acr.py` | Rebuilds `site/forms/acr-fillable.pdf` from the printable ACR. Needs `pip install pymupdf`. If the printable form changes, the field positions in the script must be re-measured. |
| `tools/fetch_uploads.py` | One-time: copied the PDFs and images from the old WordPress site |

## Services

| Service | Used for |
|---|---|
| Cloudflare | Hosting (Pages), DNS, Web Analytics, domain registration |
| Zoho Mail | The HOA mailbox |
| GitHub | This repository (in the HOA's GitHub organization) |
| Google AdSense | Ads (the script tag in each page's `<head>`, plus `ads.txt`) |

Account logins are kept by the board, never in this repository. The repository
is public, so never commit passwords, API keys, or residents' personal
information.
