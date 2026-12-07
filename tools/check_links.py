"""Check the site: every internal link works, and every old WordPress URL redirects correctly.

Usage (from the repo root):
    python3 -I tools/check_links.py http://localhost:8788          # local preview (wrangler pages dev site)
    python3 -I tools/check_links.py https://<project>.pages.dev     # test deploy
    python3 -I tools/check_links.py https://indylawrencewoods.org   # after cutover

It needs a server that applies site/_redirects (Cloudflare Pages or
`wrangler pages dev`); `python3 -m http.server` ignores that file.
Exits non-zero if anything fails.
"""

import sys
import urllib.error
import urllib.request
from html.parser import HTMLParser
from pathlib import Path
from urllib.parse import urljoin, urlparse

REDIRECTS = Path(__file__).resolve().parent.parent / "site" / "_redirects"

# Sample URLs for wildcard (*) rules: old event pages and category archives.
WILDCARD_SAMPLES = {
    "/index.php/events/2026-annual-meeting/": "/events/",
    "/index.php/events/block-party-2025/": "/events/",
    "/index.php/category/uncategorized/": "/news/",
}


class _Links(HTMLParser):
    def __init__(self) -> None:
        super().__init__()
        self.found: list[str] = []

    def handle_starttag(self, tag, attrs):
        a = dict(attrs)
        for key in ("href", "src"):
            if a.get(key) and not (tag == "link" and a.get("rel") == "canonical"):
                self.found.append(a[key])


class _NoRedirect(urllib.request.HTTPRedirectHandler):
    def redirect_request(self, *args, **kwargs):
        return None


_plain = urllib.request.build_opener(_NoRedirect)


def fetch(url: str) -> tuple[int, str, bytes]:
    req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0 link-check"})
    try:
        with _plain.open(req, timeout=30) as r:
            return r.status, r.headers.get("Location", ""), r.read()
    except urllib.error.HTTPError as e:
        return e.code, e.headers.get("Location", ""), b""


def crawl(base: str) -> list[str]:
    host = urlparse(base).netloc
    seen, queue, errors = set(), ["/"], []
    while queue:
        path = queue.pop()
        if path in seen:
            continue
        seen.add(path)
        status, _, body = fetch(base + path)
        if status != 200:
            errors.append(f"{status}  {path}")
            continue
        if not path.endswith("/") and not path.endswith(".html"):
            continue  # not a page; don't parse PDFs/images
        parser = _Links()
        parser.feed(body.decode("utf-8", "replace"))
        for link in parser.found:
            u = urlparse(urljoin(base + path, link))
            if u.path.startswith("/cdn-cgi/"):
                continue  # added by Cloudflare at the edge (e.g. email obfuscation), not our files
            if u.scheme in ("http", "https") and u.netloc in (host, "indylawrencewoods.org"):
                queue.append(u.path or "/")
    print(f"crawled {len(seen)} internal URLs")
    return errors


def redirect_cases() -> dict[str, str]:
    cases = dict(WILDCARD_SAMPLES)
    for line in REDIRECTS.read_text().splitlines():
        parts = line.split()
        if len(parts) == 3 and not line.startswith("#") and "*" not in parts[0]:
            cases[parts[0]] = parts[1]
    return cases


def check_redirects(base: str) -> list[str]:
    errors = []
    cases = redirect_cases()
    for old, want in cases.items():
        status, location, _ = fetch(base + old)
        got = urlparse(urljoin(base + old, location)).path if location else ""
        if status not in (301, 302, 308) or got != want:
            errors.append(f"{old} -> expected 301 to {want}, got {status} {location or '(no Location)'}")
            continue
        final, _, _ = fetch(base + want)
        if final != 200:
            errors.append(f"{old} -> {want} returns {final}")
    print(f"checked {len(cases)} old WordPress URLs")
    return errors


def main(base: str) -> int:
    base = base.rstrip("/")
    errors = crawl(base) + check_redirects(base)
    # The dropped Got-Junk flyer should be gone (404), not redirected.
    gone = "/wp-content/uploads/2022/02/1-800-GOT-JUNK-Booking-Protocol-Associa-USA_1.pdf"
    status, _, _ = fetch(base + gone)
    if status != 404:
        errors.append(f"{gone} should be 404, got {status}")
    for e in errors:
        print("FAIL", e)
    print("OK" if not errors else f"{len(errors)} problem(s)")
    return 1 if errors else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1] if len(sys.argv) > 1 else "http://localhost:8788"))
