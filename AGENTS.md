# Working on this repository (for coding agents)

This repo *is* the sri-lanka-pdpa skill. If you're changing it:

- The skill lives in `skill/sri-lanka-pdpa/`. `SKILL.md` must keep its YAML frontmatter
  (`name`, `description`, `metadata.version`, `metadata.reviewed`).
- Scripts are **standard-library Python 3.9+ only**. No third-party dependencies.
- Never present an unverified legal claim as fact. Use the **VERIFY** marker and
  update `references/legal-status.md`.
- Every rule change needs tests in `tests/test_skill.py`. Run
  `python3 -m unittest discover -s tests` before finishing.
- Don't put real NICs, phone numbers or emails anywhere, including tests. Assemble
  synthetic values at runtime as the existing tests do.
