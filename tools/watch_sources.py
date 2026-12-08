#!/usr/bin/env python3
"""Watch official Sri Lankan sources for PDPA-related changes.

Fetches each URL in sources.json, extracts either relevant links ("links" mode)
or normalised page text ("text" mode), and compares with sources.lock.json.
Writes a markdown report of what changed to --report and exits 1 if anything
changed (so CI can open an issue), 0 if nothing changed.

Standard library only. Run locally:  python3 tools/watch_sources.py --report report.md
"""
from __future__ import annotations

import argparse
import hashlib
import html
import json
import re
import ssl
import sys
import urllib.request
from datetime import datetime, timezone
from html.parser import HTMLParser
from pathlib import Path
from urllib.parse import urljoin

ROOT = Path(__file__).resolve().parent.parent



def _safe_console() -> None:
    """Windows consoles often can't encode ✓ · • — never crash on output."""
    for s in (sys.stdout, sys.stderr):
        try:
            s.reconfigure(errors="replace")
        except (AttributeError, ValueError):
            pass

class LinkText(HTMLParser):
    def __init__(self, base):
        super().__init__(convert_charrefs=True)
        self.base, self.links, self.text, self._href, self._buf, self._skip = base, [], [], None, [], 0

    def handle_starttag(self, tag, attrs):
        if tag in ("script", "style", "noscript"):
            self._skip += 1
        if tag == "a":
            self._href = dict(attrs).get("href")
            self._buf = []

    def handle_endtag(self, tag):
        if tag in ("script", "style", "noscript") and self._skip:
            self._skip -= 1
        if tag == "a" and self._href is not None:
            label = " ".join("".join(self._buf).split())
            self.links.append((label, urljoin(self.base, self._href)))
            self._href = None

    def handle_data(self, data):
        if self._skip:
            return
        self.text.append(data)
        if self._href is not None:
            self._buf.append(data)


def fetch(url: str) -> str:
    req = urllib.request.Request(url, headers={"User-Agent": "sri-lanka-pdpa-skill-watcher (+github)"})
    with urllib.request.urlopen(req, timeout=30, context=ssl.create_default_context()) as r:
        raw = r.read(5_000_000)
        charset = r.headers.get_content_charset() or "utf-8"
    return raw.decode(charset, errors="replace")


def extract(src: dict, page: str, keywords) -> dict:
    p = LinkText(src["url"])
    p.feed(page)
    if src.get("mode") == "text":
        text = " ".join(html.unescape(" ".join(p.text)).split())
        # drop volatile bits: dates, times, visitor counters
        text = re.sub(r"\b\d{1,2}[:/.-]\d{1,2}([:/.-]\d{2,4})?\b", "", text)
        return {"hash": hashlib.sha256(text.encode()).hexdigest(), "excerpt": text[:500]}
    links = set()
    for label, href in p.links:
        hay = f"{label} {href}".lower()
        if src.get("all_links") or any(k in hay for k in keywords):
            if href.startswith(("http", "/")) and "#" not in href.split("/")[-1][:1]:
                links.add(f"{label} | {href}")
    links = sorted(links)
    return {"hash": hashlib.sha256("\n".join(links).encode()).hexdigest(), "links": links}


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--sources", default=str(ROOT / "sources.json"))
    ap.add_argument("--lock", default=str(ROOT / "sources.lock.json"))
    ap.add_argument("--report", default="watch-report.md")
    ap.add_argument("--no-write", action="store_true", help="don't update the lock file")
    a = ap.parse_args()

    cfg = json.loads(Path(a.sources).read_text(encoding="utf-8"))
    lock_path = Path(a.lock)
    lock = json.loads(lock_path.read_text(encoding="utf-8")) if lock_path.exists() else {}
    keywords = [k.lower() for k in cfg.get("keywords", [])]
    now = datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M UTC")

    changes, errors = [], []
    for src in cfg["sources"]:
        try:
            cur = extract(src, fetch(src["url"]), keywords)
        except Exception as e:  # network issues shouldn't look like legal changes
            errors.append(f"- **{src['name']}** ({src['url']}): {e}")
            # surface in the Actions UI so a broken source doesn't pass silently
            print(f"::warning title=Source unreachable: {src['id']}::{src['url']} - {e}")
            continue
        prev = lock.get(src["id"])
        if prev is None:
            lock[src["id"]] = {**cur, "first_seen": now, "checked": now}
            continue  # first run establishes a baseline
        if prev.get("hash") != cur["hash"]:
            entry = [f"### {src['name']}", f"<{src['url']}>", ""]
            if "links" in cur:
                added = sorted(set(cur["links"]) - set(prev.get("links", [])))
                removed = sorted(set(prev.get("links", [])) - set(cur["links"]))
                entry += [f"- ➕ {l}" for l in added[:50]] + [f"- ➖ {l}" for l in removed[:50]]
            else:
                entry += ["Page text changed. New excerpt:", "", "> " + cur.get("excerpt", "")[:500]]
            changes.append("\n".join(entry))
        lock[src["id"]] = {**cur, "first_seen": prev.get("first_seen", now), "checked": now}

    if not a.no_write:
        lock_path.write_text(json.dumps(lock, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")

    lines = [f"# PDPA source watch — {now}", ""]
    if changes:
        lines += ["Official sources changed. A maintainer should review whether the Act, amendments, "
                  "rules or operative dates changed, then update `references/legal-status.md`, "
                  "`references/act-overview.md` and `data/rules.json` and cut a release.", ""] + changes
    else:
        lines += ["No changes detected."]
    if errors:
        lines += ["", "## Fetch errors", ""] + errors
    Path(a.report).write_text("\n".join(lines) + "\n", encoding="utf-8")
    print("\n".join(lines))
    return 1 if changes else 0


if __name__ == "__main__":
    _safe_console()
    sys.exit(main())
