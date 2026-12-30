"""End-to-end tests: checker, updater, installer and the pre-push hook.

Run: python3 -m unittest discover -s tests -v
"""
import hashlib
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SKILL = ROOT / "skill" / "sri-lanka-pdpa"
CHECK = SKILL / "scripts" / "pdpa_check.py"
sys.path.insert(0, str(SKILL / "scripts"))
import pdpa_check  # noqa: E402

# Current skill version, read from SKILL.md so version bumps don't break tests.
CUR = "version: " + re.search(r"^\s*version:\s*(\S+)", (SKILL / "SKILL.md").read_text(), re.M).group(1)

# Synthetic identifiers assembled at runtime so this file doesn't trip the checker itself.
FAKE_OLD_NIC = "85" + "263" + "1487" + "V"   # 9 digits + V, day-of-year 263
FAKE_NEW_NIC = "1985" + "263" + "14" + "827"     # 12 digits, day-of-year 263
FAKE_MOBILE = "07" + "7" + "4829" + "163"


def run(cmd, cwd, env=None, input_text=None):
    e = dict(os.environ, NO_COLOR="1", PDPA_NO_UPDATE="1")
    e.update(env or {})
    return subprocess.run(cmd, cwd=cwd, env=e, input=input_text, capture_output=True, text=True)


def git(cwd, *args):
    r = run(["git", *args], cwd)
    if r.returncode != 0:
        raise RuntimeError(r.stderr)
    return r.stdout


def init_repo(path):
    git(path, "init", "-q", "-b", "main")
    git(path, "config", "user.email", "t@example.com")
    git(path, "config", "user.name", "t")
    git(path, "config", "commit.gpgsign", "false")


class ValidatorTests(unittest.TestCase):
    def test_nic(self):
        self.assertTrue(pdpa_check._lk_nic(FAKE_OLD_NIC))
        self.assertTrue(pdpa_check._lk_nic(FAKE_NEW_NIC))
        self.assertFalse(pdpa_check._lk_nic("200512080843"))   # YYYYMMDDhhmm timestamp
        self.assertFalse(pdpa_check._lk_nic("859990000V"))     # day-of-year 999 invalid
        self.assertFalse(pdpa_check._lk_nic("123456789V"))     # placeholder

    def test_mobile(self):
        self.assertTrue(pdpa_check._lk_mobile(FAKE_MOBILE))
        self.assertFalse(pdpa_check._lk_mobile("0771234567"))
        self.assertFalse(pdpa_check._lk_mobile("+94770000000"))


class LegalGuidanceTests(unittest.TestCase):
    def test_rule_advice_and_non_matches(self):
        meta, rules = pdpa_check.load_rules({})
        cases = [
            ("SPECIAL-CATEGORY-FIELD", "biometric_template BLOB", "account_balance INT",
             "unique identification", "s.24(1)"),
            ("CHILD-DATA-FIELD", "guardian_name TEXT", "display_name TEXT",
             "under 16", "If relying on Schedule II(a)"),
            ("TRACKER-SDK", "posthog.init(key)", "metrics.count(key)",
             "actual destinations", "s.26 separately"),
            ("CLOUD-REGION-CROSS-BORDER", 'region = "ap-south-1"', 'region = "local"',
             "s.26(2) instrument", "s.26(3) exception", "VERIFY", "Directives No. 1 of 2026"),
            ("DIRECT-MARKETING", "sendMarketingEmail()", "sendReceipt()",
             "VERIFY Part IV", "free opt-out", "at collection and with each message"),
        ]
        for rule, match, control, *phrases in cases:
            with self.subTest(rule=rule):
                path = "db/schema.sql" if rule.endswith("-FIELD") else "src/app.js"
                files = {path: [(1, match, ""), (2, control, match)]}
                findings = pdpa_check.scan(files, rules, meta, {})
                self.assertEqual([(f.rule, f.line) for f in findings], [(rule, 1)])
                advice = findings[0].message + " " + findings[0].fix
                for phrase in phrases:
                    self.assertIn(phrase, advice)


class CheckerTests(unittest.TestCase):
    def setUp(self):
        self.tmp = Path(tempfile.mkdtemp())
        init_repo(self.tmp)
        (self.tmp / "README.md").write_text("hi\n")
        git(self.tmp, "add", ".")
        git(self.tmp, "commit", "-qm", "init")

    def tearDown(self):
        shutil.rmtree(self.tmp, ignore_errors=True)

    def check(self, *args):
        r = run([sys.executable, str(CHECK), "--format", "json", *args], self.tmp)
        return r.returncode, json.loads(r.stdout)

    def rules_hit(self, data):
        return {f["rule"] for f in data["findings"]}

    def test_staged_findings(self):
        (self.tmp / "src").mkdir()
        (self.tmp / "src" / "app.js").write_text(
            f'const nic = "{FAKE_NEW_NIC}";\n'
            'console.log("user", user.email);\n'
            'fetch(`/api/users?nic=${nic}`);\n'
            'const h = md5(password);\n'
            'localStorage.setItem("phone", phone);\n'
            'Sentry.init({ sendDefaultPii: true });\n'
        )
        (self.tmp / "db").mkdir()
        (self.tmp / "db" / "schema.sql").write_text("CREATE TABLE p (religion TEXT, guardian_phone TEXT);\n")
        git(self.tmp, "add", ".")
        code, data = self.check("--staged")
        hits = self.rules_hit(data)
        for rid in ["LK-NIC-LITERAL", "PII-IN-LOG", "PII-IN-URL", "WEAK-PASSWORD-HASH",
                    "CLIENT-STORAGE-PII", "ERROR-TRACKER-PII", "SPECIAL-CATEGORY-FIELD", "CHILD-DATA-FIELD"]:
            self.assertIn(rid, hits)
        self.assertEqual(code, 1)

    def test_test_files_downgraded(self):
        (self.tmp / "tests").mkdir()
        (self.tmp / "tests" / "user_test.py").write_text(f'NIC = "{FAKE_OLD_NIC}"\n')
        git(self.tmp, "add", ".")
        code, data = self.check("--staged")
        self.assertEqual([f["severity"] for f in data["findings"]], ["warning"])
        self.assertEqual(code, 0)

    def test_docs_downgraded(self):
        (self.tmp / "GUIDE.md").write_text('Bad: `GET /api/users?email=x`\n')
        git(self.tmp, "add", ".")
        code, data = self.check("--staged")
        self.assertEqual([f["severity"] for f in data["findings"]], ["info"])
        self.assertEqual(code, 0)

    def test_false_positives_from_real_repos(self):
        (self.tmp / "app").mkdir()
        (self.tmp / "app" / "form.tsx").write_text(
            f'<input placeholder="{FAKE_OLD_NIC} or {FAKE_NEW_NIC}" />\n'
            f'.regex(NIC_RE, "Enter a valid NIC (e.g. {FAKE_OLD_NIC}).")\n'
            'logger.warn("no speaker email", { id });\n'
            'console.error(`${install.id} summary email failed`, e);\n')
        (self.tmp / "bun.lock").write_text('"@firebase/analytics": ["@firebase/analytics@0.10.25"]\n')
        (self.tmp / ".agents" / "skills" / "other").mkdir(parents=True)
        (self.tmp / ".agents" / "skills" / "other" / "ref.md").write_text('region: "us-central1"\n')
        (self.tmp / "model").mkdir()
        (self.tmp / "model" / "registry.go").write_text("// so go test -race can detect a data race\n")
        git(self.tmp, "add", ".")
        _, data = self.check("--staged")
        self.assertEqual(data["findings"], [])

    def test_template_interpolation_still_caught(self):
        (self.tmp / "a.ts").write_text('console.log(`${user.email} is now admin`);\nprint(f"hi {email}")\n')
        git(self.tmp, "add", ".")
        _, data = self.check("--staged")
        self.assertEqual([f["rule"] for f in data["findings"]], ["PII-IN-LOG", "PII-IN-LOG"])

    def test_suppression(self):
        (self.tmp / "a.py").write_text(
            'print(user.email)  # pdpa-ignore: PII-IN-LOG local CLI output only\n'
            '# pdpa-ignore-next-line: PII-IN-URL legacy partner API, ticket #12\n'
            'url = "/x?email=" + e\n'
        )
        git(self.tmp, "add", ".")
        code, data = self.check("--staged")
        self.assertEqual(data["findings"], [])
        self.assertEqual(code, 0)

    def test_only_added_lines_in_range(self):
        (self.tmp / "old.py").write_text('print(user.email)\n')
        git(self.tmp, "add", ".")
        git(self.tmp, "commit", "-qm", "old issue")
        base = git(self.tmp, "rev-parse", "HEAD").strip()
        (self.tmp / "new.py").write_text('x = 1\n')
        git(self.tmp, "add", ".")
        git(self.tmp, "commit", "-qm", "clean")
        code, data = self.check("--range", f"{base}..HEAD")
        self.assertEqual(data["findings"], [])
        code, data = self.check("--all")
        self.assertIn("PII-IN-LOG", self.rules_hit(data))

    def test_project_config(self):
        (self.tmp / ".pdpa.json").write_text(json.dumps({"disable": ["PII-IN-URL"], "fail_on": "never"}))
        (self.tmp / "a.py").write_text('u = "/x?email=" + e\n')
        git(self.tmp, "add", ".")
        code, data = self.check("--staged")
        self.assertEqual(data["findings"], [])
        self.assertEqual(code, 0)

    def test_timestamp_not_nic(self):
        (self.tmp / "a.py").write_text('BUILD = "200512080843"\n')
        git(self.tmp, "add", ".")
        _, data = self.check("--staged")
        self.assertNotIn("LK-NIC-LITERAL", self.rules_hit(data))


class UpdaterTests(unittest.TestCase):
    """Simulate a newer release served from file:// and check it is applied safely."""

    def setUp(self):
        self.tmp = Path(tempfile.mkdtemp())
        self.installed = self.tmp / "installed" / "sri-lanka-pdpa"
        shutil.copytree(SKILL, self.installed, ignore=shutil.ignore_patterns("__pycache__"))
        self.release = self.tmp / "release"
        shutil.copytree(SKILL, self.release, ignore=shutil.ignore_patterns("__pycache__"))
        skill_md = self.release / "SKILL.md"
        skill_md.write_text(skill_md.read_text().replace(CUR, "version: 9.9.9", 1))
        rules = json.loads((self.release / "data" / "rules.json").read_text())
        rules["rules_version"] = "2099.1.0"
        (self.release / "data" / "rules.json").write_text(json.dumps(rules, indent=2))
        (self.release / "references" / "new-guidance.md").write_text("new\n")
        self.files = {
            p.relative_to(self.release).as_posix(): hashlib.sha256(p.read_bytes()).hexdigest()
            for p in self.release.rglob("*") if p.is_file()
        }
        self.manifest = self.tmp / "manifest.json"
        self.write_manifest()
        self.env = {"PDPA_MANIFEST_URL": self.manifest.as_uri(), "PDPA_ALLOW_FILE_URL": "1",
                    "XDG_CACHE_HOME": str(self.tmp / "cache"), "PDPA_NO_UPDATE": "0"}

    def write_manifest(self, **over):
        m = {"schema": 1, "version": "9.9.9", "rules_version": "2099.1.0",
             "base_url": self.release.as_uri() + "/", "files": self.files,
             "legal_changes": ["Example: breach notice deadline confirmed"]}
        m.update(over)
        self.manifest.write_text(json.dumps(m))

    def tearDown(self):
        shutil.rmtree(self.tmp, ignore_errors=True)

    def upd(self, *args):
        return run([sys.executable, str(self.installed / "scripts" / "update.py"), *args], self.tmp, self.env)

    def test_check_then_update(self):
        r = self.upd("--check")
        self.assertEqual(r.returncode, 10, r.stdout + r.stderr)
        self.assertIn("9.9.9", r.stdout)
        r = self.upd()
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertIn("version: 9.9.9", (self.installed / "SKILL.md").read_text())
        self.assertTrue((self.installed / "references" / "new-guidance.md").exists())
        self.assertIn("full-repo scan", r.stdout)
        self.assertEqual(self.upd("--check").returncode, 0)

    def test_checksum_mismatch_changes_nothing(self):
        bad = dict(self.files)
        bad["SKILL.md"] = "0" * 64
        self.write_manifest(files=bad)
        before = (self.installed / "SKILL.md").read_text()
        r = self.upd()
        self.assertEqual(r.returncode, 1)
        self.assertIn("checksum mismatch", r.stderr)
        self.assertEqual((self.installed / "SKILL.md").read_text(), before)

    def test_path_traversal_rejected(self):
        evil = dict(self.files)
        evil["../escape.txt"] = "0" * 64
        self.write_manifest(files=evil)
        r = self.upd()
        self.assertEqual(r.returncode, 1)
        self.assertFalse((self.tmp / "installed" / "escape.txt").exists())

    def test_auto_is_rate_limited_and_offline_safe(self):
        self.env["PDPA_MANIFEST_URL"] = (self.tmp / "missing.json").as_uri()
        self.assertEqual(self.upd("--auto").returncode, 0)   # offline: silent, success
        self.env["PDPA_MANIFEST_URL"] = self.manifest.as_uri()
        r = self.upd("--auto")                                # within 24h: skipped
        self.assertEqual(r.stdout, "")
        self.assertIn(CUR, (self.installed / "SKILL.md").read_text())
        r = self.upd("--auto", "--force")
        self.assertIn("9.9.9", r.stdout)

    def test_auto_applies_update_found_by_earlier_check(self):
        # `--check` within the interval must not stop the next hook run from applying it
        self.assertEqual(self.upd("--check").returncode, 10)
        r = self.upd("--auto")
        self.assertIn("9.9.9", r.stdout)
        self.assertIn("version: 9.9.9", (self.installed / "SKILL.md").read_text())

    def test_non_https_rejected(self):
        self.env.pop("PDPA_ALLOW_FILE_URL")
        r = self.upd("--check")
        self.assertEqual(r.returncode, 2)
        self.assertIn("non-https", r.stderr)


class InstallAndHookTests(unittest.TestCase):
    def setUp(self):
        self.tmp = Path(tempfile.mkdtemp())
        self.remote = self.tmp / "remote.git"
        git(self.tmp, "init", "-q", "--bare", str(self.remote))
        self.proj = self.tmp / "proj"
        self.proj.mkdir()
        init_repo(self.proj)
        (self.proj / "README.md").write_text("x\n")
        git(self.proj, "add", ".")
        git(self.proj, "commit", "-qm", "init")
        git(self.proj, "remote", "add", "origin", str(self.remote))
        git(self.proj, "push", "-q", "origin", "main")

    def tearDown(self):
        shutil.rmtree(self.tmp, ignore_errors=True)

    def test_project_install_and_push_blocking(self):
        env = {"HOME": str(self.tmp / "home")}
        r = run([sys.executable, str(ROOT / "install.py"), "--scope", "project",
                 "--project", str(self.proj), "--hook"], self.proj, env)
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        self.assertTrue((self.proj / ".agents/skills/sri-lanka-pdpa/SKILL.md").exists())
        self.assertTrue((self.proj / ".claude/skills/sri-lanka-pdpa/SKILL.md").exists())
        self.assertIn("sri-lanka-pdpa:start", (self.proj / "AGENTS.md").read_text())
        self.assertTrue((self.proj / ".cursor/rules/sri-lanka-pdpa.mdc").exists())
        self.assertTrue((self.proj / ".github/copilot-instructions.md").exists())

        # reinstall is idempotent (one block only)
        run([sys.executable, str(ROOT / "install.py"), "--scope", "project", "--project", str(self.proj)],
            self.proj, env)
        self.assertEqual((self.proj / "AGENTS.md").read_text().count("sri-lanka-pdpa:start"), 1)

        git(self.proj, "add", ".")
        git(self.proj, "commit", "-qm", "add pdpa skill")

        # a bad commit is blocked
        (self.proj / "api.js").write_text('fetch("/u?nic=" + nic)\n')
        git(self.proj, "add", ".")
        git(self.proj, "commit", "-qm", "bad")
        r = run(["git", "push", "origin", "main"], self.proj, env)
        self.assertNotEqual(r.returncode, 0)
        self.assertIn("PII-IN-URL", r.stdout + r.stderr)

        # fixed commit goes through
        (self.proj / "api.js").write_text('fetch("/u", {method: "POST", body})\n')
        git(self.proj, "add", ".")
        git(self.proj, "commit", "-qm", "fix")
        # the bad line is still in the pushed range's history, but not in the net diff
        r = run(["git", "push", "origin", "main"], self.proj, env)
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)

    def test_existing_hook_is_chained(self):
        hooks = self.proj / ".git" / "hooks"
        (hooks / "pre-push").write_text("#!/bin/sh\necho OLD-HOOK-RAN\n")
        (hooks / "pre-push").chmod(0o755)
        env = {"HOME": str(self.tmp / "home")}
        run([sys.executable, str(ROOT / "install.py"), "--scope", "project", "--project", str(self.proj),
             "--hook"], self.proj, env)
        self.assertTrue((hooks / "pre-push.local").exists())
        (self.proj / "ok.txt").write_text("fine\n")
        git(self.proj, "add", ".")
        git(self.proj, "commit", "-qm", "ok")
        r = run(["git", "push", "origin", "main"], self.proj, env)
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        self.assertIn("OLD-HOOK-RAN", r.stdout + r.stderr)

        run([sys.executable, str(ROOT / "install.py"), "--uninstall", "--scope", "project",
             "--project", str(self.proj)], self.proj, env)
        self.assertIn("OLD-HOOK-RAN", (hooks / "pre-push").read_text())
        self.assertFalse((self.proj / ".agents/skills/sri-lanka-pdpa").exists())


if __name__ == "__main__":
    unittest.main()
