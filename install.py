#!/usr/bin/env python3
"""Install the sri-lanka-pdpa skill for any coding agent, plus an optional git pre-push hook.

Examples
  # for you, across all projects (skills in ~/.agents/skills and ~/.claude/skills)
  python3 install.py

  # inside one project, committed so the whole team gets it, with the pre-push hook
  python3 install.py --scope project --project . --hook

  # only add the hook to a repo (skill already installed for your user)
  python3 install.py --hook-only --project .

  # choose which agents get instruction files (project scope)
  python3 install.py --scope project --agents claude,agents-md,cursor,copilot,gemini,windsurf

  # remove
  python3 install.py --uninstall --scope project --project .
"""
from __future__ import annotations

import argparse
import os
import shutil
import stat
import subprocess
import sys
from pathlib import Path

NAME = "sri-lanka-pdpa"
SRC = Path(__file__).resolve().parent / "skill" / NAME
MARK_START = f"<!-- {NAME}:start -->"
MARK_END = f"<!-- {NAME}:end -->"
HOOK_MARK = f"# {NAME} hook"

# Skill folders that agents scan. ".agents/skills" is the canonical copy; others link to it.
# Edit this table as agents add/rename their skill locations.
SKILL_DIRS = {
    "agents": ".agents/skills",   # open Agent Skills convention (Codex, Copilot, Cursor, Gemini CLI, …)
    "claude": ".claude/skills",   # Claude Code
}

ALL_AGENTS = ["claude", "agents-md", "cursor", "copilot", "gemini", "windsurf"]



def _safe_console() -> None:
    """Windows consoles often can't encode ✓ · • — never crash on output."""
    for s in (sys.stdout, sys.stderr):
        try:
            s.reconfigure(errors="replace")
        except (AttributeError, ValueError):
            pass

def pointer_text(skill_path: str) -> str:
    return f"""## Sri Lanka data protection (PDPA)

This project may process personal data covered by Sri Lanka's Personal Data
Protection Act, No. 9 of 2022. When writing or reviewing code that collects,
stores, logs, shares, analyses or transfers personal data (user records, NIC or
phone numbers, analytics, cloud regions, marketing messages), read and follow
`{skill_path}/SKILL.md` and its `references/`.

Before proposing a commit, run
`python3 {skill_path}/scripts/pdpa_check.py --staged`
and fix or explain every finding. The skill is engineering guidance, not legal advice.
"""


# --------------------------------------------------------------------------- helpers

def copy_skill(dest: Path) -> None:
    keep = {}
    if dest.is_symlink() or dest.is_file():
        dest.unlink()
    elif dest.exists():
        # keep local overrides across reinstalls
        keep = {n: (dest / n).read_bytes() for n in ("config.local.json",) if (dest / n).exists()}
        shutil.rmtree(dest)
    dest.parent.mkdir(parents=True, exist_ok=True)
    shutil.copytree(SRC, dest, ignore=shutil.ignore_patterns("__pycache__", "*.pyc"))
    for n, data in keep.items():
        (dest / n).write_bytes(data)
    for p in list((dest / "scripts").glob("*.py")) + list((dest / "hooks").glob("*")):
        p.chmod(p.stat().st_mode | stat.S_IXUSR | stat.S_IXGRP | stat.S_IXOTH)


def link(target: Path, link_path: Path, relative: bool) -> None:
    link_path.parent.mkdir(parents=True, exist_ok=True)
    if link_path.is_symlink() or link_path.is_file():
        link_path.unlink()
    elif link_path.exists():
        shutil.rmtree(link_path)
    try:
        src = os.path.relpath(target, link_path.parent) if relative else str(target)
        os.symlink(src, link_path, target_is_directory=True)
    except (OSError, NotImplementedError):  # Windows without symlink rights
        shutil.copytree(target, link_path)


def upsert_block(path: Path, body: str) -> None:
    block = f"{MARK_START}\n{body.rstrip()}\n{MARK_END}\n"
    text = path.read_text(encoding="utf-8") if path.exists() else ""
    if MARK_START in text and MARK_END in text:
        pre, rest = text.split(MARK_START, 1)
        _, post = rest.split(MARK_END, 1)
        text = pre + block + post.lstrip("\n")
    else:
        text = (text.rstrip() + "\n\n" if text.strip() else "") + block
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text, encoding="utf-8")


def remove_block(path: Path) -> None:
    if not path.exists():
        return
    text = path.read_text(encoding="utf-8")
    if MARK_START in text and MARK_END in text:
        pre, rest = text.split(MARK_START, 1)
        _, post = rest.split(MARK_END, 1)
        new = (pre.rstrip() + "\n" + post.lstrip("\n")).strip()
        if new:
            path.write_text(new + "\n", encoding="utf-8")
        else:
            path.unlink()


def write_pointers(project: Path, agents, skill_path: str) -> list:
    body = pointer_text(skill_path)
    written = []
    if "agents-md" in agents:
        upsert_block(project / "AGENTS.md", body); written.append("AGENTS.md")
    if "copilot" in agents:
        upsert_block(project / ".github" / "copilot-instructions.md", body)
        written.append(".github/copilot-instructions.md")
    if "gemini" in agents:
        upsert_block(project / "GEMINI.md", body); written.append("GEMINI.md")
    if "cursor" in agents:
        p = project / ".cursor" / "rules" / f"{NAME}.mdc"
        p.parent.mkdir(parents=True, exist_ok=True)
        p.write_text(
            "---\n"
            "description: Sri Lanka PDPA - apply when code handles personal data (user records, NIC, phone, "
            "analytics, logging, storage, cloud regions, marketing)\n"
            "globs:\nalwaysApply: false\n---\n\n" + body, encoding="utf-8")
        written.append(str(p.relative_to(project)))
    if "windsurf" in agents:
        p = project / ".windsurf" / "rules" / f"{NAME}.md"
        p.parent.mkdir(parents=True, exist_ok=True)
        p.write_text(body, encoding="utf-8")
        written.append(str(p.relative_to(project)))
    return written


def remove_pointers(project: Path) -> None:
    for rel in ("AGENTS.md", ".github/copilot-instructions.md", "GEMINI.md"):
        remove_block(project / rel)
    for rel in (f".cursor/rules/{NAME}.mdc", f".windsurf/rules/{NAME}.md"):
        p = project / rel
        if p.exists():
            p.unlink()


def git_hooks_dir(project: Path) -> Path:
    def g(*a):
        r = subprocess.run(["git", "-C", str(project), *a], capture_output=True, text=True)
        return r.stdout.strip() if r.returncode == 0 else ""
    if not g("rev-parse", "--git-dir"):
        raise SystemExit(f"{project} is not a git repository")
    custom = g("config", "--get", "core.hooksPath")
    if custom:
        p = Path(custom)
        return p if p.is_absolute() else Path(g("rev-parse", "--show-toplevel")) / p
    return Path(g("rev-parse", "--absolute-git-dir")) / "hooks"


def install_hook(project: Path, skill_dir: Path) -> str:
    hooks = git_hooks_dir(project)
    hooks.mkdir(parents=True, exist_ok=True)
    hook = hooks / "pre-push"
    ours = (skill_dir / "hooks" / "pre-push").read_text(encoding="utf-8")
    ours = ours.replace("# sri-lanka-pdpa pre-push hook", HOOK_MARK, 1)
    if hook.exists():
        existing = hook.read_text(encoding="utf-8", errors="replace")
        if HOOK_MARK not in existing and "sri-lanka-pdpa pre-push hook" not in existing:
            local = hooks / "pre-push.local"
            if local.exists():
                raise SystemExit(f"{hook} and {local} both exist; merge them manually")
            hook.rename(local)
            print(f"  moved existing pre-push hook to {local.name} (it still runs after the PDPA check)")
    hook.write_text(ours, encoding="utf-8")
    hook.chmod(0o755)
    return str(hook)


def uninstall_hook(project: Path) -> None:
    try:
        hooks = git_hooks_dir(project)
    except SystemExit:
        return
    hook, local = hooks / "pre-push", hooks / "pre-push.local"
    if hook.exists() and (HOOK_MARK in hook.read_text(encoding="utf-8", errors="replace")
                          or "sri-lanka-pdpa pre-push hook" in hook.read_text(encoding="utf-8", errors="replace")):
        hook.unlink()
        if local.exists():
            local.rename(hook)


# --------------------------------------------------------------------------- main

def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--scope", choices=["user", "project"], default="user")
    ap.add_argument("--project", default=".", help="project directory (for --scope project, pointers or --hook)")
    ap.add_argument("--agents", default="all", help=f"comma list from {','.join(ALL_AGENTS)} or 'all'")
    ap.add_argument("--hook", action="store_true", help="install the git pre-push hook in --project")
    ap.add_argument("--hook-only", action="store_true", help="only install the hook")
    ap.add_argument("--uninstall", action="store_true")
    a = ap.parse_args()

    project = Path(a.project).resolve()
    agents = ALL_AGENTS if a.agents == "all" else [x.strip() for x in a.agents.split(",") if x.strip()]
    unknown = set(agents) - set(ALL_AGENTS)
    if unknown:
        raise SystemExit(f"unknown agent(s): {', '.join(sorted(unknown))}")
    base = Path.home() if a.scope == "user" else project
    canonical = base / SKILL_DIRS["agents"] / NAME

    if a.uninstall:
        for rel in SKILL_DIRS.values():
            p = base / rel / NAME
            if p.is_symlink() or p.is_file():
                p.unlink()
            elif p.exists():
                shutil.rmtree(p)
        if a.scope == "project" or a.project != ".":
            remove_pointers(project)
            uninstall_hook(project)
        print("sri-lanka-pdpa removed.")
        return 0

    if not a.hook_only:
        copy_skill(canonical)
        print(f"✓ skill installed: {canonical}")
        if "claude" in agents:
            claude = base / SKILL_DIRS["claude"] / NAME
            link(canonical, claude, relative=(a.scope == "project"))
            print(f"✓ Claude Code: {claude} -> {canonical}")
        if a.scope == "project":
            written = write_pointers(project, agents, f"{SKILL_DIRS['agents']}/{NAME}")
            for w in written:
                print(f"✓ agent instructions: {w}")
            print("  Commit these files so teammates and their agents get them.")
        else:
            print("  Agents that read ~/.agents/skills or ~/.claude/skills will pick it up.")
            print("  For agents that only read project files (Cursor rules, Copilot instructions),")
            print("  run again with --scope project inside a repo.")

    if a.hook or a.hook_only:
        skill_dir = canonical if canonical.exists() else (Path.home() / SKILL_DIRS["agents"] / NAME)
        if not skill_dir.exists():
            raise SystemExit("install the skill first (run without --hook-only)")
        print(f"✓ pre-push hook: {install_hook(project, skill_dir)}")
        print("  Each push now pulls the latest PDPA rules (max once/day) and checks the pushed commits.")

    return 0


if __name__ == "__main__":
    _safe_console()
    sys.exit(main())
