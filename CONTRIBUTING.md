# Contributing

Thanks for helping Sri Lankan developers build privacy-respecting software.

## Legal content (`skill/sri-lanka-pdpa/references/`)

- **Cite the official source** for every factual change: the Act, an amendment Act,
  or a Gazette (number + date), or a DPA publication with its URL.
- Keep the **VERIFY** marker until a claim is confirmed from an official text.
- Update `references/legal-status.md` (instruments, operative dates, change log) and
  add a `### Legal` bullet in `CHANGELOG.md`. Those bullets are shown to every
  developer when their copy updates.
- Plain language, aimed at developers. No legal advice.

## Rules (`skill/sri-lanka-pdpa/data/rules.json`)

- Each rule needs `id`, `severity`, `title`, `section`, `pattern`, `message`, `fix`.
- Add positive **and** negative test cases to `tests/test_skill.py`.
- Prefer `warning`/`info` unless false positives are rare and the issue is clearly risky.
- Bump `rules_version` (`YYYY.MM.N`) when rules change.

## Releasing (maintainers)

1. Bump `metadata.version` in `SKILL.md` (and `rules_version` if rules changed).
2. Add a `CHANGELOG.md` section, with `### Legal` bullets for law changes.
3. `python3 -m unittest discover -s tests`
4. `git tag vX.Y.Z && git push --tags`. The release workflow publishes the manifest,
   and installed copies pick it up on their next push.

## Responding to watcher issues

The daily watcher opens a `legal-update` issue when an official page changes. Most
changes are unrelated (news, events). Close those with a short note. For real changes,
follow "Legal content" above.
