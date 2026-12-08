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

Releases are automatic. To ship a change to everyone:

1. Bump `metadata.version` in `SKILL.md` (and `rules_version` in `rules.json` if rules changed).
2. Add a `## [X.Y.Z]` section to `CHANGELOG.md`, with `### Legal` bullets for law changes.
   Those bullets are shown to every developer when their copy updates.
3. Merge to `main`.

Once **CI** passes on all operating systems, the **Release** workflow runs the tests, tags `vX.Y.Z`, moves the `v0` tag, and
publishes the release. Installed copies pick it up on their next `git push`, and
**Website** redeploys the site with the new version. If `skill/` changes without a
version bump, the Release run shows a warning, because those changes won't reach
installed copies.

| Workflow | Runs when | Does |
|---|---|---|
| CI | every push and PR | tests on Linux, macOS, Windows; Python 3.9–3.13 |
| Release | after CI passes on main | tag + GitHub release when the version in SKILL.md is new |
| Website | `site/`, rules or version change on main | deploys GitHub Pages |
| Watch official PDPA sources | daily | opens a `legal-update` issue when an official page changes |

## Responding to watcher issues

The daily watcher opens a `legal-update` issue when an official page changes. Most
changes are unrelated (news, events). Close those with a short note. For real changes,
follow "Legal content" above.
