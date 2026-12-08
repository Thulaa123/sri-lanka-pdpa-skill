#!/usr/bin/env python3
"""Build dist/manifest.json for a release.

  python3 tools/build_manifest.py --tag v0.1.0 [--notes "..."] [--legal-change "..."]...

The manifest lists every skill file with its SHA-256, and a base_url pinned to
the release tag, so installed copies download exactly the released files.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import re
import sys
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SKILL = ROOT / "skill" / "sri-lanka-pdpa"
SKIP = {"manifest.json", "config.local.json"}


def changelog_legal(version: str) -> list:
    path = ROOT / "CHANGELOG.md"
    if not path.exists():
        return []
    section = re.split(r"^## ", path.read_text(encoding="utf-8"), flags=re.M)
    for s in section:
        if s.startswith(f"[{version}]") or s.startswith(version):
            m = re.search(r"^### Legal\s*\n(.*?)(?=^### |\Z)", s, re.M | re.S)
            if m:
                return [l.lstrip("-* ").strip() for l in m.group(1).splitlines() if l.strip().startswith(("-", "*"))]
    return []


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--tag", required=True)
    ap.add_argument("--repo", default=None, help="owner/name (default: from config.json)")
    ap.add_argument("--notes", default="")
    ap.add_argument("--legal-change", action="append", default=[])
    ap.add_argument("--out", default=str(ROOT / "dist" / "manifest.json"))
    ap.add_argument("--from-changelog", action="store_true",
                    help="take legal_changes from the '### Legal' list of this version in CHANGELOG.md")
    a = ap.parse_args()

    if a.from_changelog:
        a.legal_change += changelog_legal(a.tag.lstrip("v"))

    text = (SKILL / "SKILL.md").read_text(encoding="utf-8")
    version = re.search(r"^\s*version:\s*(\S+)", text, re.M).group(1)
    if a.tag.lstrip("v") != version:
        print(f"tag {a.tag} does not match SKILL.md version {version}", file=sys.stderr)
        return 1
    rules_version = json.loads((SKILL / "data" / "rules.json").read_text(encoding="utf-8"))["rules_version"]
    repo = a.repo or json.loads((SKILL / "config.json").read_text(encoding="utf-8"))["repo"]

    files = {}
    for p in sorted(SKILL.rglob("*")):
        if p.is_file() and p.name not in SKIP and "__pycache__" not in p.parts:
            files[p.relative_to(SKILL).as_posix()] = hashlib.sha256(p.read_bytes()).hexdigest()

    manifest = {
        "schema": 1,
        "name": "sri-lanka-pdpa",
        "version": version,
        "rules_version": rules_version,
        "released": datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
        "base_url": f"https://raw.githubusercontent.com/{repo}/{a.tag}/skill/sri-lanka-pdpa/",
        "notes": a.notes,
        "legal_changes": a.legal_change,
        "files": files,
    }
    out = Path(a.out)
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(json.dumps(manifest, indent=2) + "\n", encoding="utf-8")
    print(f"wrote {out} ({len(files)} files, version {version}, rules {rules_version})")
    return 0


if __name__ == "__main__":
    sys.exit(main())
