# Migration plan: indylawrencewoods.org

Moving the Lawrence Woods community site off WordPress at HostGator to a plain
static site on Cloudflare. Once the migration is finished, this file is history;
[README.md](README.md) is the permanent "how to run this site" guide.

## Deadlines

| Date | What happens | Must be done before |
|---|---|---|
| **2027-03-12** | HostGator Baby Plan ends (auto-renew cancelled). The WordPress site, the HOA mailbox, and all stored email disappear. | Phases 1–7 |
| 2027-07-17 | Domain registration expires at Launchpad (HostGator's registrar). | Phase 8 |

Working back from March 12:

- **December 2026:** build and review the site (Phases 1–2)
- **January 2027:** accounts, test deploy, mailbox set up and old mail imported (Phases 3–5)
- **By mid-February 2027:** DNS cutover (Phase 6), leaving a 3–4 week buffer

## Decisions

| Decision | Choice | Why |
|---|---|---|
| Site technology | Plain HTML + one CSS file, no build step | About 10 pages that change a few times a year. Nothing for a future volunteer to learn or keep updated; no platform to die (the lesson from DotNetNuke). |
| Scripts | Python, only for one-time jobs (content export, fillable PDF, link checker) | Not needed to edit or publish the site |
| Hosting | Cloudflare Pages (free) | Free HTTPS, unlimited bandwidth, preview URLs per branch, and room to add serverless functions later |
| DNS | Cloudflare (free) | Same account as hosting |
| Registrar | Cloudflare Registrar (wholesale price) | Domain, DNS, hosting, and email routing in one account, which makes handoff simple |
| Repository | **Public** GitHub repo in a free GitHub organization for the HOA | Everything in it is already public on the website. Handoff means adding the next person as an organization owner. |
| Email | Dedicated mailbox for the HOA address (Zoho Mail, Forever Free plan) | The HOA replies *from* its address, so forwarding alone isn't enough. A mailbox owned by the HOA, not a personal Gmail, survives a handoff. |
| Analytics | Cloudflare Web Analytics (replaces StatCounter) | Free and privacy-friendly. Turned on in the Pages dashboard; Cloudflare adds the script on the next deploy, so no code lives in the site. |
| Ads | Keep Google AdSense (auto ads) | Same publisher ID; `ads.txt` carried over |
| Old URLs | PDFs keep their `/wp-content/uploads/…` paths; old page and post URLs 301-redirect via `site/_redirects` | Links saved in old emails and bookmarks keep working |
| ACR | Both a printable PDF (original) and a fillable PDF | Residents can print or type |
| 2022 Got-Junk discount | Dropped | Expired |
| Rental initiative documents, posts, and vote statistics | Moved to an Archive page | Initiative tabled April 2024; kept for the record |
| Monument photo and favicon | Kept | The photo's original is only 400×300, so it is shown at that size. Favicon files are built from the live site's 16px purple/magenta "LW" icon, enlarged pixel-for-pixel. |
| Events | Embedded Google Calendar (to be created); only the most recent event (2026 Annual Meeting) is listed | Board members can add events without touching the site; older past events dropped |
| TownSq | Promoted on Home, ACR, and Events pages, linking to `https://app.townsq.io/login` | Many ACRs and announcements already go through TownSq. Residents sign up free with the account number on their yearly budget / dues statement. |
| ACR submission | Through TownSq, by uploading the PDF in TownSq, or by emailing the PDF to the HOA mailbox | Owner's decision |
| Newsletter signup | Dropped; old newsletter URL redirects to Home (which has the TownSq box) | One subscriber; TownSq covers announcements |
| Unlinked WordPress media | Kept locally in `old-media/` (git-ignored: never published, never committed) | Some files name residents or are copyrighted articles |
| "Spring Time 2026" | Home quick link restored; the lawn-care post is dated April 9, 2026 | Owner's decision |

## Phase 1: Build the site locally (Claude)

- [x] Create the repo with a git-ignored `tmp/` for raw downloads and scratch files
- [x] Export pages, posts, events, and media from WordPress
- [x] Download every file the content links to, at the same paths
- [x] Write the pages: Home, About, Documents, ACR, Events, News, Archive, 404
- [x] Fillable ACR PDF (`tools/make_fillable_acr.py`, 36 fields on pages 1–3; page 4 "ACR Board Action" left flat for the board; tested in macOS Preview)
- [x] AdSense snippet on every page; `ads.txt`
- [x] `_redirects` for old WordPress URLs, `_headers`, `robots.txt`, `sitemap.xml`, favicons
- [x] Link and redirect checker (`tools/check_links.py`), passing against `wrangler pages dev`
- [x] README with editing and publishing instructions
- [x] Open questions answered (unpublished media files, newsletter signup, ACR submission, quick links)
- [x] Commit email set to the GitHub noreply address; first commit
- [ ] Optional: add the ACR easement waiver and maintenance responsibility guidelines from `old-media/` if they are still current

## Phase 2: Review (owner)

- [ ] Preview locally and request changes
- [x] Test the fillable ACR in macOS Preview: type, save, reopen, check the values are still there
- [ ] Optional: show the board

## Phase 3: Accounts (owner)

Passwords and verification codes stay with the owner.

- [x] Free GitHub organization for the HOA (`indy-lawrence-woods-hoa`); public repo `website` created and pushed
- [x] Cloudflare account (separate `IndyLawrenceWoodsHOA` account, 2FA on)
- [x] Zoho Mail account for the HOA domain (Forever Free; domain verified; `hoa@` mailbox created)

## Phase 4: Test deploy (owner + Claude)

- [x] Connect the GitHub repo to Cloudflare Pages (project `indylawrencewoods`; no build command; output directory `site`)
- [x] Site live at `https://indylawrencewoods.pages.dev`; `tools/check_links.py` passes against it
- [ ] Check every page on a phone (layout was only checked at desktop width)
- [x] Turn on Web Analytics for the Pages project, push any commit to redeploy, and confirm Cloudflare injected the analytics script

## Phase 5: Email (owner + Claude)

- [x] Set up the HOA mailbox in Zoho (verification TXT record added at HostGator on 2026-12-06)
- [x] ~~Import the old HostGator mailbox into Zoho~~ Not needed: the owner has no old HostGator mail worth keeping
- [x] Download a full cPanel backup of the HostGator account and keep it off HostGator (owner has it)

## Phase 6: DNS cutover (owner + Claude)

- [x] ~~Export the current zone file from cPanel's Zone Editor~~ Used the full record list captured from the HostGator portal on 2026-12-06 instead; Cloudflare's scan found all 29 records
- [x] Add the domain to Cloudflare (2026-12-06; assigned nameservers `alaric.ns.cloudflare.com`, `bella.ns.cloudflare.com`); compare its imported records against the zone file and review:
  - [x] the `google-site-verification=…` TXT record (keeps Search Console verified)
  - [x] Zoho MX records (mx/mx2/mx3.zoho.com), SPF `v=spf1 include:zohomail.com ~all` replacing HostGator's, the Zoho DKIM record (`zmail._domainkey`, value in Zoho admin under DNS Mapping), the `zoho-verification` TXT, and a DMARC record
  - [x] In Zoho, verify MX, SPF, and DKIM (Domains > indylawrencewoods.org > Email Configuration; all verified 2026-12-06, DKIM signing on)
  - [x] remove records that point at HostGator (27 cPanel/HostGator records deleted). Two **temporary** DNS-only records keep the old site reachable until Pages is attached: `A @ 108.179.243.172` and `CNAME www indylawrencewoods.org`. Delete each just before attaching that hostname to Pages.
- [x] Before the switch, pointed HostGator's own MX and SPF at Zoho too, so no mail could land in the old inbox while DNS caches expired
- [x] Change nameservers at Launchpad/HostGator to Cloudflare's (2026-12-06). Mail switches to Zoho at this moment; the website stays on HostGator via the temporary records
- [x] Zone shows Active (use "Check nameservers now" on the zone Overview)
- [x] Attach `indylawrencewoods.org` and `www` to the Pages project (Cloudflare replaced the temporary records itself). Redirect Rule "Redirect from WWW to root" sends `www` to the bare domain (301, keeps the query string) (Pages can't attach the apex until the zone is active); wait for Active + certificate
- [x] Verify from outside: site, HTTPS, redirects, `ads.txt`, mail records (`check_links.py` passes against the live domain)
- [x] Check `robots.txt` (unchanged; Cloudflare added nothing): Cloudflare's Bot Preference Sync (left on) prepends lines; make sure Googlebot and Mediapartners-Google aren't blocked and the sitemap line survives
- [x] Send and receive test email both ways (owner; worked 2026-12-06)
- [x] Submit `sitemap.xml` in Search Console (2026-12-06). An old DotNetNuke `SiteMap.aspx` from 2013 is still listed there; it can be removed
- [ ] Next day: check the old HostGator webmail for any stragglers

## Phase 7: Wind down HostGator (owner + Claude)

- [x] ~~Final mail sync from HostGator to Zoho~~ Not needed (no mail migration)
- [ ] Confirm nothing still points at HostGator
- [ ] Let the plan lapse on 2027-03-12

## Phase 8: Domain transfer (owner, with guidance)

- [ ] Before 2027-07-17: unlock the domain at Launchpad, get the transfer (EPP) code, and transfer to Cloudflare Registrar
