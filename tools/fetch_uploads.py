"""Download every /wp-content/uploads/ file the old WordPress content links to.

Usage (from the repo root):
    python3 -I tools/fetch_uploads.py tmp/raw/json site

Reads pages.json, posts.json and events.json from the raw-export folder,
collects every uploads URL referenced in their HTML (plus the site icons),
and saves each one under <site>/wp-content/uploads/... so the old URLs keep
working on the static site. Unreferenced media-library files are NOT fetched.
"""

import json
import re
import sys
import urllib.request
from pathlib import Path

BASE = "https://indylawrencewoods.org"
ICONS = [
    "/wp-content/uploads/2023/04/favicon.png",
    "/wp-content/uploads/2020/04/apple-touch-icon.png",
]
# Dropped on purpose (expired 2022 discount flyer).
SKIP = {"/wp-content/uploads/2022/02/1-800-GOT-JUNK-Booking-Protocol-Associa-USA_1.pdf"}


def referenced_paths(raw: Path) -> set[str]:
    paths = set(ICONS)
    for name in ("pages.json", "posts.json", "events.json"):
        for item in json.loads((raw / name).read_text()):
            html = item["content"]["rendered"]
            for url in re.findall(r'(?:src|href)="([^"]+)"', html):
                m = re.match(r"https?://indylawrencewoods\.org(/wp-content/uploads/[^\"?#]+)", url)
                if m:
                    paths.add(m.group(1))
    return paths - SKIP


def main(raw_dir: str, site_dir: str) -> None:
    raw, site = Path(raw_dir), Path(site_dir)
    for path in sorted(referenced_paths(raw)):
        dest = site / path.lstrip("/")
        dest.parent.mkdir(parents=True, exist_ok=True)
        # HostGator's firewall rejects Python's default user-agent (HTTP 406).
        req = urllib.request.Request(BASE + path, headers={"User-Agent": "Mozilla/5.0"})
        with urllib.request.urlopen(req, timeout=60) as r:
            data = r.read()
        dest.write_bytes(data)
        print(f"{len(data) / 1024:8.0f}K  {path}")


if __name__ == "__main__":
    main(*sys.argv[1:3])
