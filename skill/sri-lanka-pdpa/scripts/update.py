#!/usr/bin/env python3
"""Self-updater for the sri-lanka-pdpa skill.

Fetches the latest release manifest, verifies every file's SHA-256, and
replaces the local skill files atomically. Standard library only.

  update.py --check     report whether a newer version exists (exit 10 if so)
  update.py             update now if a newer version exists
  update.py --auto      what hooks call: at most once per check_interval_hours,
                        quiet, never fails the caller on network errors
  update.py --force     re-download even if versions match

Env overrides:
  PDPA_MANIFEST_URL       manifest location (https://, or file:// for local testing)
  PDPA_NO_UPDATE=1        disable network checks entirely (offline / air-gapped)
  PDPA_ALLOW_FILE_URL=1   allow file:// URLs (testing only)
"""
from __future__ import annotations

import argparse
import hashlib
import json
import os
import re
import shutil
import ssl
import sys
import tempfile
import time
import urllib.error
import urllib.request
from pathlib import Path

SKILL_DIR = Path(__file__).resolve().parent.parent
TIMEOUT = 6
MAX_FILE = 2 * 1024 * 1024
EXIT_UPDATE_AVAILABLE = 10


# --------------------------------------------------------------------------- config / state


def _safe_console() -> None:
    """Windows consoles often can't encode ✓ · • — never crash on output."""
    for s in (sys.stdout, sys.stderr):
        try:
            s.reconfigure(errors="replace")
        except (AttributeError, ValueError):
            pass

def load_config() -> dict:
    cfg = {}
    for name in ("config.json", "config.local.json"):
        p = SKILL_DIR / name
        if p.exists():
            try:
                cfg.update(json.loads(p.read_text(encoding="utf-8")))
            except ValueError:
                pass
    if os.environ.get("PDPA_MANIFEST_URL"):
        cfg["manifest_url"] = os.environ["PDPA_MANIFEST_URL"]
    cfg.setdefault("check_interval_hours", 24)
    cfg.setdefault("auto_update", True)
    return cfg


def state_path() -> Path:
    base = os.environ.get("XDG_CACHE_HOME") or (
        os.path.join(os.environ.get("LOCALAPPDATA", ""), "cache") if os.name == "nt" else "~/.cache"
    )
    key = hashlib.sha256(str(SKILL_DIR).encode()).hexdigest()[:16]
    return Path(os.path.expanduser(base)) / "sri-lanka-pdpa-skill" / f"state-{key}.json"


def load_state() -> dict:
    try:
        return json.loads(state_path().read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return {}


def save_state(state: dict) -> None:
    try:
        p = state_path()
        p.parent.mkdir(parents=True, exist_ok=True)
        p.write_text(json.dumps(state, indent=2), encoding="utf-8")
    except OSError:
        pass


# --------------------------------------------------------------------------- versions

def local_version() -> str:
    text = (SKILL_DIR / "SKILL.md").read_text(encoding="utf-8")
    m = re.search(r"^\s*version:\s*([0-9][\w.\-]*)\s*$", text, re.M)
    return m.group(1) if m else "0.0.0"


def local_rules_version() -> str:
    try:
        return json.loads((SKILL_DIR / "data" / "rules.json").read_text(encoding="utf-8")).get("rules_version", "?")
    except (OSError, ValueError):
        return "?"


def vtuple(v: str):
    parts = re.split(r"[.\-+]", v)
    out = []
    for p in parts:
        out.append((0, int(p)) if p.isdigit() else (-1, p))  # pre-release sorts lower
    return tuple(out)


# --------------------------------------------------------------------------- fetching

def _check_url(url: str) -> None:
    if url.startswith("https://"):
        return
    if url.startswith("file://") and os.environ.get("PDPA_ALLOW_FILE_URL") == "1":
        return
    raise ValueError(f"refusing non-https URL: {url}")


def fetch(url: str) -> bytes:
    _check_url(url)
    req = urllib.request.Request(url, headers={"User-Agent": "sri-lanka-pdpa-skill-updater"})
    ctx = ssl.create_default_context()
    kwargs = {"timeout": TIMEOUT}
    if url.startswith("https://"):
        kwargs["context"] = ctx
    with urllib.request.urlopen(req, **kwargs) as r:  # noqa: S310 (scheme checked above)
        data = r.read(MAX_FILE + 1)
    if len(data) > MAX_FILE:
        raise ValueError(f"file too large: {url}")
    return data


def fetch_manifest(cfg: dict) -> dict:
    url = cfg.get("manifest_url")
    if not url:
        raise ValueError("no manifest_url configured")
    m = json.loads(fetch(url).decode("utf-8"))
    if m.get("schema") != 1 or "version" not in m or "files" not in m or "base_url" not in m:
        raise ValueError("unrecognised manifest format")
    return m


def safe_rel(rel: str) -> str:
    if not rel or rel.startswith(("/", "\\")) or "\\" in rel or ".." in rel.split("/") or ":" in rel:
        raise ValueError(f"unsafe path in manifest: {rel!r}")
    return rel


def sha256(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


# --------------------------------------------------------------------------- apply

def apply_update(manifest: dict, quiet: bool = False) -> list:
    base = manifest["base_url"]
    if not base.endswith("/"):
        base += "/"
    files = manifest["files"]
    changed = []
    with tempfile.TemporaryDirectory(prefix="pdpa-update-") as tmp:
        tmpdir = Path(tmp)
        # 1. download + verify everything first; abort without touching anything on failure
        for rel, digest in sorted(files.items()):
            rel = safe_rel(rel)
            dest = SKILL_DIR / rel
            if dest.exists() and sha256(dest.read_bytes()) == digest:
                continue
            data = fetch(base + rel)
            if sha256(data) != digest:
                raise ValueError(f"checksum mismatch for {rel}")
            staged = tmpdir / rel
            staged.parent.mkdir(parents=True, exist_ok=True)
            staged.write_bytes(data)
            changed.append(rel)
        # 2. swap in
        for rel in changed:
            dest = SKILL_DIR / rel
            dest.parent.mkdir(parents=True, exist_ok=True)
            tmp_dest = dest.with_name(dest.name + ".pdpa-new")
            shutil.copyfile(tmpdir / rel, tmp_dest)
            if rel.startswith("scripts/") or rel.startswith("hooks/"):
                os.chmod(tmp_dest, 0o755)
            os.replace(tmp_dest, dest)
    # 3. remove files the previous release managed but this one dropped
    old = {}
    try:
        old = json.loads((SKILL_DIR / "manifest.json").read_text(encoding="utf-8")).get("files", {})
    except (OSError, ValueError):
        pass
    for rel in set(old) - set(files):
        try:
            (SKILL_DIR / safe_rel(rel)).unlink()
        except (OSError, ValueError):
            pass
    (SKILL_DIR / "manifest.json").write_text(json.dumps(manifest, indent=2) + "\n", encoding="utf-8")
    return changed


def print_notes(manifest: dict, prefix: str = "") -> None:
    for line in manifest.get("legal_changes", []) or []:
        print(f"{prefix}  • {line}")
    if manifest.get("notes"):
        print(f"{prefix}  {manifest['notes']}")


def _inside_git_worktree() -> bool:
    try:
        import subprocess
        r = subprocess.run(["git", "-C", str(SKILL_DIR), "rev-parse", "--is-inside-work-tree"],
                           capture_output=True, text=True, timeout=5)
        return r.stdout.strip() == "true"
    except (OSError, subprocess.SubprocessError):
        return False


# --------------------------------------------------------------------------- main

def run(mode: str, force: bool = False) -> int:
    """mode: 'check' | 'update' | 'auto'. Returns an exit code."""
    quiet = mode == "auto"
    if os.environ.get("PDPA_NO_UPDATE") == "1":
        if not quiet:
            print("PDPA skill: updates disabled (PDPA_NO_UPDATE=1)")
        return 0
    cfg = load_config()
    state = load_state()
    now = time.time()

    if mode == "auto":
        if not cfg.get("auto_update", True):
            return 0
        recent = now - state.get("last_check", 0) < cfg["check_interval_hours"] * 3600
        seen = state.get("latest_seen")
        known_newer = bool(seen) and vtuple(seen) > vtuple(local_version())
        if not force and recent and not known_newer:
            return 0

    cur = local_version()
    try:
        manifest = fetch_manifest(cfg)
    except (urllib.error.URLError, OSError, ValueError) as e:
        state["last_check"] = now  # don't hammer the network when offline
        state["last_error"] = str(e)
        save_state(state)
        if not quiet:
            print(f"PDPA skill: could not check for updates ({e})", file=sys.stderr)
            return 2
        return 0

    state["last_check"] = now
    state.pop("last_error", None)
    latest = manifest["version"]
    state["latest_seen"] = latest
    newer = vtuple(latest) > vtuple(cur)

    if mode == "check":
        save_state(state)
        if newer:
            print(f"PDPA skill: update available {cur} -> {latest} (rules {manifest.get('rules_version', '?')})")
            print_notes(manifest)
            print("Run: python3 scripts/update.py")
            return EXIT_UPDATE_AVAILABLE
        print(f"PDPA skill: up to date ({cur}, rules {local_rules_version()})")
        return 0

    if not newer and not force:
        save_state(state)
        if not quiet:
            print(f"PDPA skill: up to date ({cur})")
        return 0

    try:
        old_rules = local_rules_version()
        changed = apply_update(manifest, quiet)
    except (urllib.error.URLError, OSError, ValueError) as e:
        save_state(state)
        print(f"PDPA skill: update to {latest} failed, keeping {cur} ({e})", file=sys.stderr)
        return 0 if quiet else 1

    new_rules = local_rules_version()
    state["updated_from"] = cur
    state["updated_to"] = latest
    state["updated_at"] = now
    if new_rules != old_rules:
        state["pending_full_scan"] = new_rules
    save_state(state)
    print(f"PDPA skill updated {cur} -> {latest} ({len(changed)} file(s) changed)")
    print_notes(manifest)
    if _inside_git_worktree():
        print(f"  The skill is part of this repo: commit {SKILL_DIR.name}/ so teammates get the update too.")
    if new_rules != old_rules:
        print(f"  Rules changed {old_rules} -> {new_rules}. A full-repo scan is recommended: pdpa_check.py --all")
    return 0


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    g = ap.add_mutually_exclusive_group()
    g.add_argument("--check", action="store_true", help="only report whether an update exists")
    g.add_argument("--auto", action="store_true", help="rate-limited, quiet, non-failing (for hooks)")
    ap.add_argument("--force", action="store_true", help="ignore interval / re-download same version")
    a = ap.parse_args(argv)
    mode = "check" if a.check else "auto" if a.auto else "update"
    return run(mode, a.force)


if __name__ == "__main__":
    _safe_console()
    sys.exit(main())
