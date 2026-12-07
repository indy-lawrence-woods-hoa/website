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
| Cloudflare | Hosting (Pages), DNS, Web Analytics, and domain registration (from 2027) |
| Zoho Mail | The HOA mailbox |
| GitHub | This repository (in the HOA's GitHub organization) |
| Google AdSense | Ads (the script tag in each page's `<head>`, plus `ads.txt`) |

Account logins are kept by the board, never in this repository. The repository
is public, so never commit passwords, API keys, or residents' personal
information.

## Handoff

Everything the site needs lives in the accounts below. Today all of them are
run by one volunteer's login. To let someone else help, or take over, add
them to each account **with their own login**. Never share a password. Each
step can be undone later by removing the person.

| What | Where | Who can manage it today |
|---|---|---|
| Website files | GitHub organization `indy-lawrence-woods-hoa`, repository `website` | Organization owners |
| Hosting (Pages project `indylawrencewoods`), DNS, Web Analytics, the www-to-root redirect rule | Cloudflare account **IndyLawrenceWoodsHOA** | Account members |
| Domain registration | Launchpad (HostGator's registrar) until the move to Cloudflare Registrar in 2027 (see [PLAN.md](PLAN.md)); then the same Cloudflare account. The domain expires every July 17. | The HostGator account holder; then Cloudflare account members |
| `hoa@indylawrencewoods.org` mailbox | Zoho Mail, organization "Lawrence Woods Homeowners Association" (admin console: mailadmin.zoho.com) | Zoho organization admins |
| Search listing | Google Search Console, domain property `indylawrencewoods.org` | Property owners |
| Ads | Google AdSense (publisher ID in `site/ads.txt`) | The AdSense account holder |

### Adding a second person

1. **GitHub:** github.com/indy-lawrence-woods-hoa → People → Invite member →
   role **Owner**. They can then edit and publish the site.
2. **Cloudflare:** IndyLawrenceWoodsHOA account → Manage Account → Members →
   Invite → role **Administrator**. They can then manage hosting, DNS, and
   (once moved) the domain renewal.
3. **Zoho Mail:** Admin console → Users → add them, then make them an
   **admin** of the organization. They can then reset the hoa@ password and
   manage the mailbox. For someone who only needs to read and send HOA mail,
   give them hoa@ mailbox access instead.
4. **Search Console** (optional): Settings → Users and permissions → Add user.

### DNS records that must not be lost

These live in the Cloudflare DNS for `indylawrencewoods.org`. If the domain
ever moves to another DNS provider, copy them across first:

- Website: `@` and `www`, both CNAME to `indylawrencewoods.pages.dev`, proxied
  (Cloudflare Pages creates these itself when a custom domain is attached)
- Email (Zoho): MX `mx.zoho.com` (10), `mx2.zoho.com` (20), `mx3.zoho.com`
  (50); TXT `v=spf1 include:zohomail.com ~all`; TXT `zmail._domainkey` (DKIM
  key, shown in Zoho's admin console under Domains → Email Configuration →
  DKIM); TXT `_dmarc` `v=DMARC1; p=none; rua=mailto:hoa@indylawrencewoods.org`
- Verification: TXT `google-site-verification=…` (Search Console) and TXT
  `zoho-verification=…` (Zoho)
