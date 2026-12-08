#!/usr/bin/env python3
"""Sri Lanka PDPA checker — flags code patterns that commonly cause problems
under the Personal Data Protection Act, No. 9 of 2022.

Heuristic, not legal advice. Standard library only (Python 3.8+).

Modes (pick one; default is --staged):
  --staged              lines added in the git index
  --range A..B          lines added between two commits
  --pre-push REMOTE     read git pre-push refs from stdin (used by the hook)
  --all                 every tracked file in the repo
  FILE [FILE ...]       whole files (used by the pre-commit framework)

Suppress a justified finding on the same line (or the line above):
  token = lookup(nic)  # pdpa-ignore: PII-IN-LOG reason why this is fine
  // pdpa-ignore-next-line: LK-NIC-LITERAL synthetic test value

Project config (optional) in .pdpa.json at the repo root:
  {"exclude": ["docs/**"], "disable": ["DIRECT-MARKETING"],
   "severity": {"TRACKER-SDK": "error"}, "fail_on": "error"}
"""
from __future__ import annotations

import argparse
import fnmatch
import json
import os
import re
import subprocess
import sys
from dataclasses import dataclass, asdict
from pathlib import Path

SKILL_DIR = Path(__file__).resolve().parent.parent
RULES_FILE = SKILL_DIR / "data" / "rules.json"
SEVERITY_RANK = {"info": 0, "warning": 1, "error": 2, "never": 99}
EMPTY_TREE = "4b825dc642cb6eb9a060e54bf8d69288fbee4904"
ZERO_SHA = re.compile(r"^0+$")
MAX_BYTES = 1_000_000
IGNORE_RX = re.compile(r"pdpa-ignore(?:-next-line)?\s*:?\s*([A-Z0-9\-, ]*)")


def _safe_console() -> None:
    """Windows consoles often can't encode ✓ · • — never crash on output."""
    for s in (sys.stdout, sys.stderr):
        try:
            s.reconfigure(errors="replace")
        except (AttributeError, ValueError):
            pass


@dataclass
class Finding:
    rule: str
    severity: str
    title: str
    section: str
    path: str
    line: int
    text: str
    message: str
    fix: str


# --------------------------------------------------------------------------- validators

def _lk_nic(m: str) -> bool:
    s = m.strip()
    if len(s) == 10:  # old: YY DDD SSSS V/X
        day = int(s[2:5])
    elif len(s) == 12:  # new: YYYY DDD SSSSS
        day = int(s[4:7])
        # reject things that look like YYYYMMDDhhmm timestamps
        mo, dd, hh, mi = int(s[4:6]), int(s[6:8]), int(s[8:10]), int(s[10:12])
        if 1 <= mo <= 12 and 1 <= dd <= 31 and hh < 24 and mi < 60:
            return False
    else:
        return False
    if day > 500:
        day -= 500  # women: day-of-year + 500
    if not 1 <= day <= 366:
        return False
    digits = re.sub(r"\D", "", s)
    if len(set(digits)) <= 2 or "123456789" in digits or "000000" in digits:
        return False  # obvious placeholder
    return True


def _lk_mobile(m: str) -> bool:
    d = re.sub(r"\D", "", m)
    tail = d[-7:]
    if len(set(tail)) <= 2 or "1234567" in d or "0000000" in tail or "2345678" in d:
        return False  # obvious placeholder
    return True


VALIDATORS = {"lk_nic": _lk_nic, "lk_mobile": _lk_mobile}

_STR = re.compile(r"""(`|"|')((?:\\.|(?!\1).)*)\1""")
_INTERP = re.compile(r"\{[^{}]*\}")


def strip_string_literals(line: str) -> str:
    """Blank out string-literal text but keep interpolations like ${email} / {user.email},
    so words inside messages ("no email found") don't look like logged values."""
    return _STR.sub(lambda m: m.group(1) + " ".join(_INTERP.findall(m.group(2))) + m.group(1), line)


# --------------------------------------------------------------------------- rules & config

def glob_match(path: str, patterns) -> bool:
    p = "/" + path.replace("\\", "/").lstrip("/")
    return any(fnmatch.fnmatchcase(p, pat if pat.startswith(("/", "*")) else "/" + pat) for pat in patterns)


def load_rules(cfg: dict):
    data = json.loads(RULES_FILE.read_text(encoding="utf-8"))
    disabled = set(cfg.get("disable", []))
    overrides = cfg.get("severity", {})
    rules = []
    for r in data["rules"]:
        if r["id"] in disabled:
            continue
        flags = re.I if "i" in r.get("flags", "") else 0
        r = dict(r)
        r["rx"] = re.compile(r["pattern"], flags)
        r["skip_rx"] = re.compile(r["skip_if_line_matches"]) if r.get("skip_if_line_matches") else None
        if r["id"] in overrides:
            r["severity"] = r["test_severity"] = r["doc_severity"] = overrides[r["id"]]
        rules.append(r)
    return data, rules


def git(*args: str, check: bool = True) -> str:
    res = subprocess.run(["git", *args], capture_output=True, text=True, encoding="utf-8", errors="replace")
    if check and res.returncode != 0:
        raise RuntimeError(f"git {' '.join(args)} failed: {res.stderr.strip()}")
    return res.stdout


def repo_root() -> Path:
    try:
        return Path(git("rev-parse", "--show-toplevel").strip())
    except (RuntimeError, FileNotFoundError):
        return Path.cwd()


def load_project_config(root: Path) -> dict:
    p = root / ".pdpa.json"
    if p.exists():
        try:
            return json.loads(p.read_text(encoding="utf-8"))
        except ValueError as e:
            print(f"pdpa: ignoring invalid .pdpa.json ({e})", file=sys.stderr)
    return {}


# --------------------------------------------------------------------------- input collection
# Each source yields (path, [(line_no, text, prev_text)])

def parse_diff(diff: str):
    files = {}
    path = None
    new_line = 0
    prev = ""
    for raw in diff.splitlines():
        if raw.startswith("+++ "):
            target = raw[4:].strip()
            path = None if target == "/dev/null" else re.sub(r"^b/", "", target)
            if path:
                files.setdefault(path, [])
            continue
        if raw.startswith("@@"):
            m = re.match(r"@@ -\d+(?:,\d+)? \+(\d+)(?:,\d+)? @@", raw)
            new_line = int(m.group(1)) if m else 0
            prev = ""
            continue
        if path is None or raw.startswith(("--- ", "diff ", "index ", "\\")):
            continue
        if raw.startswith("+"):
            files[path].append((new_line, raw[1:], prev))
            prev = raw[1:]
            new_line += 1
        elif raw.startswith(" "):
            prev = raw[1:]
            new_line += 1
    return files


def diff_range(base: str, head: str):
    return parse_diff(git("diff", "--no-color", "--no-ext-diff", "-U1", "-M", "--diff-filter=ACMR", base, head))


def diff_staged():
    return parse_diff(git("diff", "--cached", "--no-color", "--no-ext-diff", "-U1", "-M", "--diff-filter=ACMR"))


def read_files(paths, root: Path):
    out = {}
    for rel in paths:
        p = (root / rel) if not os.path.isabs(rel) else Path(rel)
        try:
            if p.stat().st_size > MAX_BYTES:
                continue
            data = p.read_bytes()
        except OSError:
            continue
        if b"\0" in data[:8192]:
            continue
        text = data.decode("utf-8", errors="replace")
        lines = text.splitlines()
        try:
            relpath = str(p.resolve().relative_to(root.resolve()))
        except ValueError:
            relpath = str(rel)
        out[relpath] = [(i + 1, l, lines[i - 1] if i else "") for i, l in enumerate(lines)]
    return out


def pre_push_ranges(remote: str, stdin_text: str):
    """Return list of (base, head) for refs being pushed."""
    ranges = []
    for line in stdin_text.splitlines():
        parts = line.split()
        if len(parts) != 4:
            continue
        _lref, lsha, _rref, rsha = parts
        if ZERO_SHA.match(lsha):
            continue  # branch deletion
        if not ZERO_SHA.match(rsha):
            ranges.append((rsha, lsha))
            continue
        # new branch: only commits not already on the remote
        commits = git("rev-list", lsha, "--not", f"--remotes={remote}", check=False).split()
        if not commits:
            commits = git("rev-list", lsha, "--not", "--remotes", check=False).split()
        if not commits:
            continue
        oldest = commits[-1]
        parent = git("rev-parse", "--verify", "-q", f"{oldest}^", check=False).strip()
        ranges.append((parent or EMPTY_TREE, lsha))
    return ranges


# --------------------------------------------------------------------------- scanning

def suppressed(rule_id: str, text: str, prev: str) -> bool:
    for src, needs_next in ((text, False), (prev, True)):
        if "pdpa-ignore" not in src:
            continue
        if needs_next and "pdpa-ignore-next-line" not in src:
            continue
        if not needs_next and "pdpa-ignore-next-line" in src:
            continue
        m = IGNORE_RX.search(src)
        ids = [x for x in re.split(r"[,\s]+", m.group(1) if m else "") if x]
        if not ids or rule_id in ids:
            return True
    return False


def scan(files: dict, rules, meta: dict, cfg: dict):
    findings = []
    excludes = list(meta.get("global_exclude", [])) + list(cfg.get("exclude", []))
    test_paths = meta.get("test_paths", [])
    doc_paths = meta.get("doc_paths", [])
    for path, lines in files.items():
        if glob_match(path, excludes):
            continue
        is_test = glob_match(path, test_paths)
        is_doc = glob_match(path, doc_paths)
        applicable = [r for r in rules if not r.get("paths") or glob_match(path, r["paths"])]
        if not applicable:
            continue
        for line_no, text, prev in lines:
            if len(text) > 2000:
                continue  # minified / generated
            stripped = None
            for r in applicable:
                target = text
                if r.get("ignore_string_literals"):
                    stripped = stripped if stripped is not None else strip_string_literals(text)
                    target = stripped
                m = r["rx"].search(target)
                if not m:
                    continue
                if r["skip_rx"] and r["skip_rx"].search(text):
                    continue
                v = VALIDATORS.get(r.get("validator", ""))
                if v and not any(v(x.group(0)) for x in r["rx"].finditer(target)):
                    continue
                if suppressed(r["id"], text, prev):
                    continue
                if is_doc:  # examples in docs: still worth a look, rarely worth a blocked push
                    sev = r.get("doc_severity", "info")
                elif is_test:
                    sev = r.get("test_severity", r["severity"])
                else:
                    sev = r["severity"]
                findings.append(Finding(
                    rule=r["id"], severity=sev, title=r["title"], section=r.get("section", ""),
                    path=path, line=line_no, text=text.strip()[:200],
                    message=r["message"], fix=r.get("fix", ""),
                ))
    findings.sort(key=lambda f: (-SEVERITY_RANK[f.severity], f.path, f.line))
    return findings


# --------------------------------------------------------------------------- output

def colour(enabled: bool):
    codes = {"error": "31;1", "warning": "33;1", "info": "36", "dim": "2", "bold": "1"}
    return lambda k, s: f"\033[{codes[k]}m{s}\033[0m" if enabled else s


def report_text(findings, rules_version: str, use_colour: bool, scope: str, verbose: bool = False):
    c = colour(use_colour)
    counts = {s: sum(1 for f in findings if f.severity == s) for s in ("error", "warning", "info")}
    head = f"PDPA check · rules {rules_version} · {scope}"
    if not findings:
        print(f"{head} · no issues found")
        return
    print(c("bold", head) + f" · {counts['error']} error(s), {counts['warning']} warning(s), {counts['info']} info")
    shown = findings if verbose else [f for f in findings if f.severity != "info"]
    hidden = len(findings) - len(shown)
    for f in shown:
        print()
        print(f"{c(f.severity, f.severity.upper()):<8} {f.rule}  {f.path}:{f.line}  [PDPA {f.section}]")
        print(f"  {f.title}: {f.message}")
        print(c("dim", f"  > {f.text}"))
        if f.fix:
            print(f"  fix: {f.fix}")
    if hidden:
        by_rule = {}
        for f in findings:
            if f.severity == "info":
                by_rule[f.rule] = by_rule.get(f.rule, 0) + 1
        print()
        print(c("info", f"{hidden} info note(s) hidden: ") + ", ".join(f"{k} x{v}" for k, v in sorted(by_rule.items()))
              + c("dim", "  (show with --verbose)"))
    print()
    print(c("dim", "Justified exception? add  pdpa-ignore: RULE-ID <reason>  on that line."))
    print(c("dim", "Guidance: see the sri-lanka-pdpa skill (references/). This is a heuristic, not legal advice."))


# --------------------------------------------------------------------------- main

def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    g = ap.add_mutually_exclusive_group()
    g.add_argument("--staged", action="store_true")
    g.add_argument("--range", metavar="A..B")
    g.add_argument("--pre-push", metavar="REMOTE", nargs="?", const="origin")
    g.add_argument("--all", action="store_true")
    ap.add_argument("files", nargs="*")
    ap.add_argument("--format", choices=["text", "json"], default="text")
    ap.add_argument("--fail-on", choices=["error", "warning", "info", "never"])
    ap.add_argument("--auto-update", action="store_true", help="check for skill updates first (rate-limited)")
    ap.add_argument("--no-colour", "--no-color", action="store_true")
    ap.add_argument("-v", "--verbose", action="store_true", help="also list info-level notes")
    a = ap.parse_args(argv)

    if os.environ.get("PDPA_SKIP") == "1":
        print("PDPA check skipped (PDPA_SKIP=1)")
        return 0

    full_scan_hint = None
    if a.auto_update:
        try:
            sys.path.insert(0, str(Path(__file__).resolve().parent))
            import update  # noqa: E402
            update.run("auto")
            st = update.load_state()
            if st.get("pending_full_scan"):
                full_scan_hint = st["pending_full_scan"]
        except Exception as e:  # never block a push because the updater broke
            print(f"pdpa: update check skipped ({e})", file=sys.stderr)

    root = repo_root()
    os.chdir(root)
    cfg = load_project_config(root)
    meta, rules = load_rules(cfg)

    if a.pre_push is not None:
        stdin_text = sys.stdin.read() if not sys.stdin.isatty() else ""
        files, n = {}, 0
        for base, head in pre_push_ranges(a.pre_push, stdin_text):
            for path, lines in diff_range(base, head).items():
                files.setdefault(path, []).extend(lines)
            n += 1
        scope = f"pre-push ({n} ref(s))"
    elif a.range:
        base, _, head = a.range.partition("..")
        files, scope = diff_range(base, head or "HEAD"), f"range {a.range}"
    elif a.all:
        tracked = git("ls-files", "-z").split("\0")
        files, scope = read_files([t for t in tracked if t], root), "all tracked files"
    elif a.files:
        files, scope = read_files(a.files, root), f"{len(a.files)} file(s)"
    else:
        files, scope = diff_staged(), "staged changes"

    findings = scan(files, rules, meta, cfg)

    if a.all:  # a full scan satisfies any "rules changed, rescan" reminder
        full_scan_hint = None
        try:
            sys.path.insert(0, str(Path(__file__).resolve().parent))
            import update  # noqa: E402
            st = update.load_state()
            if st.pop("pending_full_scan", None):
                update.save_state(st)
        except Exception:
            pass

    if a.format == "json":
        print(json.dumps({
            "rules_version": meta.get("rules_version"), "scope": scope,
            "findings": [asdict(f) for f in findings],
        }, indent=2))
    else:
        use_colour = sys.stdout.isatty() and not a.no_colour and os.environ.get("NO_COLOR") is None
        report_text(findings, meta.get("rules_version", "?"), use_colour, scope, a.verbose)
        if full_scan_hint:
            print(f"\nPDPA rules were updated to {full_scan_hint}. Scan existing code once with:\n"
                  f"  python3 {Path(__file__).resolve()} --all")

    fail_on = a.fail_on or cfg.get("fail_on", "error")
    threshold = SEVERITY_RANK[fail_on]
    worst = max((SEVERITY_RANK[f.severity] for f in findings), default=-1)
    if worst >= threshold:
        if a.pre_push is not None and a.format == "text":
            print(f"\nPush blocked by PDPA findings at or above '{fail_on}'. "
                  "Fix them, suppress with a reason, or bypass once with: git push --no-verify")
        return 1
    return 0


if __name__ == "__main__":
    _safe_console()
    try:
        sys.exit(main())
    except RuntimeError as e:
        print(f"pdpa: {e}", file=sys.stderr)
        sys.exit(2)
    except BrokenPipeError:  # e.g. piped into `head`
        os.dup2(os.open(os.devnull, os.O_WRONLY), sys.stdout.fileno())
        sys.exit(1)
