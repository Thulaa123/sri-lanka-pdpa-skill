# Sri Lanka PDPA skill for coding agents

**Website:** https://thulaa123.github.io/sri-lanka-pdpa-skill/

An open-source skill that teaches **any coding agent** (Claude Code, Codex,
GitHub Copilot, Cursor, Gemini CLI, Windsurf, …) how to write software that
respects Sri Lanka's **Personal Data Protection Act, No. 9 of 2022**. It also
includes a **pre-push hook** that pulls the latest rules and checks your commits
before they leave your machine.

> ⚠️ Engineering guidance, not legal advice. Items marked **VERIFY** in the
> references are not yet confirmed against official texts. Contributions with
> citations are very welcome.

## What's inside

```
skill/sri-lanka-pdpa/
├── SKILL.md                    # what the agent reads (Agent Skills format)
├── references/
│   ├── act-overview.md         # the Act, section by section, for developers
│   ├── developer-checklist.md  # PR / design-review checklist
│   ├── code-patterns.md        # consent records, NIC masking, log redaction, DSR endpoints…
│   └── legal-status.md         # amendments, rules, operative dates, VERIFY list
├── data/rules.json             # machine-readable checks (versioned separately)
├── scripts/pdpa_check.py       # the checker (stdlib Python, no dependencies)
├── scripts/update.py           # self-updater (SHA-256 verified)
└── hooks/pre-push              # git hook: update rules, then check pushed commits
```

## Install

**For yourself, in all projects:**

```bash
curl -fsSL https://raw.githubusercontent.com/Thulaa123/sri-lanka-pdpa-skill/main/install.sh | sh
```

**In a project, for the whole team, with the pre-push hook:**

```bash
curl -fsSL https://raw.githubusercontent.com/Thulaa123/sri-lanka-pdpa-skill/main/install.sh \
  | sh -s -- --scope project --project . --hook
git add .agents .claude AGENTS.md .cursor .github GEMINI.md .windsurf
git commit -m "Add Sri Lanka PDPA skill"
```

Or clone and run `python3 install.py --help`.

| Agent | How it finds the skill |
|---|---|
| Claude Code | `.claude/skills/sri-lanka-pdpa/` (linked to the canonical copy) |
| Agents supporting the open Agent Skills layout | `.agents/skills/sri-lanka-pdpa/` |
| Codex, Jules, Amp and other `AGENTS.md` readers | block added to `AGENTS.md` |
| GitHub Copilot | block added to `.github/copilot-instructions.md` |
| Cursor | `.cursor/rules/sri-lanka-pdpa.mdc` |
| Gemini CLI | block added to `GEMINI.md` |
| Windsurf | `.windsurf/rules/sri-lanka-pdpa.md` |

Pick agents with `--agents claude,agents-md,cursor`. Remove with `--uninstall`.

## The pre-push hook

Each `git push`:

1. **Updates the skill** if a new release exists (checks at most once every
   24 hours, times out after a few seconds, and never blocks you when you're offline).
   If the rules changed, it tells you what changed and suggests a one-off full scan.
2. **Scans only the lines you're pushing** against the rules.
3. **Blocks the push on `error` findings**, and shows warnings and info without blocking.

```
ERROR    PII-IN-URL  src/signup.ts:3  [PDPA s.10]
  Personal data in URL query string: Query strings end up in server/proxy logs…
  > await fetch(`/api/check?nic=${user.nic}`);
  fix: Send personal data in a POST body over TLS, or reference records by an opaque ID.
```

- Justified exception: `// pdpa-ignore: PII-IN-URL legacy partner API, ticket #42`
- Skip once: `git push --no-verify` · disable: `PDPA_SKIP=1` · offline/air-gapped: `PDPA_NO_UPDATE=1`
- An existing `pre-push` hook is kept and still runs after the check.

**Other hook managers:**

<details><summary>pre-commit framework</summary>

```yaml
# .pre-commit-config.yaml
repos:
  - repo: https://github.com/Thulaa123/sri-lanka-pdpa-skill
    rev: v0.1.0   # `pre-commit autoupdate` keeps this current
    hooks:
      - id: sri-lanka-pdpa
        stages: [pre-push]
```
`pre-commit install --hook-type pre-push`
</details>

<details><summary>Husky</summary>

```sh
# .husky/pre-push
sh .agents/skills/sri-lanka-pdpa/hooks/pre-push "$@"
```
</details>

<details><summary>Lefthook</summary>

```yaml
# lefthook.yml
pre-push:
  commands:
    pdpa:
      run: sh .agents/skills/sri-lanka-pdpa/hooks/pre-push {push_args}
      use_stdin: true
```
</details>

<details><summary>GitHub Actions (enforce on PRs)</summary>

```yaml
# .github/workflows/pdpa.yml
on: [pull_request]
jobs:
  pdpa:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v4
        with: { fetch-depth: 0 }
      - uses: Thulaa123/sri-lanka-pdpa-skill@v0   # moves to each new release
        with: { fail-on: error }
```
</details>

## Configuration (optional)

`.pdpa.json` at the repo root:

```json
{
  "exclude": ["docs/**", "scripts/seed/**"],
  "disable": ["DIRECT-MARKETING"],
  "severity": { "TRACKER-SDK": "error" },
  "fail_on": "error"
}
```

## Checks

| Rule | Severity | PDPA |
|---|---|---|
| `LK-NIC-LITERAL` — real-looking NIC in code (validated: day-of-year, not a timestamp) | error (warning in tests) | s.7, s.10 |
| `PII-IN-URL` — NIC/email/phone/password in query strings | error | s.10 |
| `WEAK-PASSWORD-HASH` — MD5/SHA-1 near passwords | error | s.10 |
| `PII-IN-LOG` — personal data in log/print calls | warning | s.7, s.10 |
| `LK-MOBILE-LITERAL` — real-looking +94 7X mobile number | warning | s.7, s.10 |
| `SPECIAL-CATEGORY-FIELD` — health, biometric, religion, ethnicity… in schemas | warning | s.5, Sch. II, s.24 |
| `TRACKER-SDK` — GA, Meta Pixel, Hotjar, Mixpanel, PostHog… | warning | s.5, s.11, s.26 |
| `CLIENT-STORAGE-PII` — personal data in localStorage etc. | warning | s.10 |
| `ERROR-TRACKER-PII` — `sendDefaultPii: true` | warning | s.10, s.26 |
| `CHILD-DATA-FIELD` — guardian/minor fields in schemas | info | s.5, Sch. II |
| `CLOUD-REGION-CROSS-BORDER` — non-LK cloud regions | info | s.26 |
| `DIRECT-MARKETING` — bulk SMS / marketing sends | info | s.27 |

The checker can't judge lawful basis, retention periods or transfer safeguards.
That's what the skill's guidance and the agent are for.

## How updates flow

```
Official sources (DPA, Parliament, Gazette, LDD)
   │  daily GitHub Action: tools/watch_sources.py
   ▼
Issue "Official PDPA source changed"  ──► maintainer updates references/ + rules.json
   │                                         bumps version, adds CHANGELOG "### Legal" notes
   ▼
git tag vX.Y.Z  ──► release workflow publishes manifest.json (SHA-256 of every file)
   │
   ▼
Every developer's next git push  ──► update.py pulls & verifies  ──► checks run on new rules
```

Updates are verified against the SHA-256 checksums in the manifest, downloaded
from tag-pinned URLs over HTTPS, and applied all-or-nothing. Because `SKILL.md`
contains instructions that agents follow, releases are a supply-chain surface:
keep maintainer access tight and review every change to `skill/`. Signed releases
are on the roadmap.

## Contributing

See [CONTRIBUTING.md](CONTRIBUTING.md). The most valuable contributions are
**resolving VERIFY items with citations** from official sources, and new
rules backed by test cases.

## License

Code: MIT. Legal summaries in `skill/sri-lanka-pdpa/references/`: CC BY 4.0.
