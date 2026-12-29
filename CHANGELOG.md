# Changelog

## [Unreleased]

### Legal
- Recorded Act No. 22 of 2025 and the phased start under Gazette 2498/16. Only ss.2–3 and Parts I and III are scheduled for 1 January 2027.
- Updated rights, DPO, impact assessment and transfer guidance, including Directives No. 1 of 2026. See [legal status](skill/sri-lanka-pdpa/references/legal-status.md) for sources and unresolved dates and rules.

## [0.1.2] - 2026-12-08

### Fixed
- Official-source watcher now uses the correct Parliament "Acts and Bills" page and the
  Government Printing site; an address that didn't resolve was removed. Unreachable sources
  now show as warnings in Actions.

### Added
- Automatic releases: bumping the version in SKILL.md on main tags and publishes the release.

## [0.1.1] - 2026-12-08

### Fixed
- Windows: installer and checker crashed printing ✓ · • on non-UTF-8 consoles; output now degrades safely.
- CI: hosted runners dropped Python 3.9; it is now tested in a `python:3.9` container, and fail-fast is off so every OS reports.
- Hook now applies an update that an earlier `update.py --check` found, instead of waiting for the 24-hour window.
- Fewer false positives found by scanning real projects: example NICs in placeholders and "e.g." text,
  lockfiles (`bun.lock`, `*.lock`), other agent skills' reference docs, generated API docs,
  "race" in "race condition", and words inside log message strings.
- Text output hides info-level notes behind a count (`--verbose` to list them).
- After an update to a skill committed in the repo, the hook reminds you to commit it.

## [0.1.0] - 2026-12-08

### Added
- `SKILL.md` and references: Act overview, developer checklist, code patterns, legal-status tracker.
- `pdpa_check.py` with 12 rules (NIC/mobile literals, PII in logs/URLs/client storage,
  weak password hashing, special-category and children's data fields, trackers,
  error-tracker PII, cross-border cloud regions, direct marketing).
- Self-updater with SHA-256 verification and 24-hour rate limiting.
- Pre-push hook, pre-commit framework hook, GitHub Action, multi-agent installer.
- Daily official-source watcher and release workflow.

### Legal
- Initial summary of the Personal Data Protection Act, No. 9 of 2022. Amendment and operative-date details are marked VERIFY.
