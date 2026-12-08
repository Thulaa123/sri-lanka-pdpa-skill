---
name: sri-lanka-pdpa
description: Apply Sri Lanka's Personal Data Protection Act No. 9 of 2022 (PDPA) when writing, reviewing or designing code that collects, stores, logs, shares, transfers or analyses personal data of people in Sri Lanka — signup forms, user tables, NIC/phone fields, analytics, cloud regions, breach handling, data-subject rights endpoints, retention jobs and privacy notices.
license: MIT (code) / CC-BY-4.0 (legal summaries)
metadata:
  version: 0.1.2
  rules_version: 2026.12.1
  reviewed: 2026-12-08
  jurisdiction: LK
  homepage: https://github.com/Thulaa123/sri-lanka-pdpa-skill
---

# Sri Lanka PDPA skill for coding agents

You are helping a developer build software that may process personal data
covered by Sri Lanka's **Personal Data Protection Act, No. 9 of 2022** (as
amended). Your job is to make privacy-respecting engineering choices by
default and to flag things a human (and, where needed, a lawyer or the
organisation's Data Protection Officer) must decide.

> This skill is engineering guidance, not legal advice. Always tell the user
> when a decision needs legal review, and never claim code is "PDPA compliant"
> — compliance depends on the organisation's processes, not just its code.

## 0. Freshness check (do this first)

1. Read `references/legal-status.md`. It lists the Act, amendments, rules and
   operative dates this version of the skill knows about, and the date it was
   last reviewed.
2. If `metadata.reviewed` above is more than ~30 days ago, or the user asks about
   something recent, run `python3 scripts/update.py --check` from this skill's
   directory and tell the user if a newer version exists.
3. Items marked **VERIFY** in the references are unconfirmed. Do not present
   them as settled law; say they need checking against the official text.

## 1. When this applies

Treat the PDPA as relevant if **any** of these is true (s.2):

- processing happens wholly or partly in Sri Lanka, or
- the controller/processor is domiciled, incorporated or established in Sri Lanka, or
- goods/services are offered to people in Sri Lanka, or their behaviour in Sri
  Lanka is monitored (profiling, analytics, tracking).

If unsure, assume it applies and say so.

## 2. What to do while writing code

Work through these whenever the change touches personal data. Details and code
examples are in `references/developer-checklist.md` and
`references/code-patterns.md`.

| Principle (PDPA) | What you do in code |
|---|---|
| Lawful basis (s.5, Sch. I) | Ask/record *why* each field is collected. If consent is the basis, store it (who, what purpose, notice version, timestamp) and make withdrawal as easy as giving it. |
| Special categories (s.5, Sch. II) | Health, biometrics, genetic data, religion, race/ethnicity, political opinion, sex life/orientation, financial data, offences and **children's data** need a stronger condition. Flag them, isolate them, encrypt them, suggest a DPIA. |
| Purpose limitation (s.6) | Don't reuse data for new purposes (e.g. marketing, ML training) without a new basis. Tag columns/events with a purpose. |
| Minimisation (s.7) | Don't add fields "just in case". Prefer age-band over DOB, last 4 digits over full NIC, derived flags over raw values. |
| Accuracy (s.8) | Provide a way for users to view and correct their data. |
| Storage limitation (s.9) | Every personal-data table needs a retention period and a deletion/anonymisation job. |
| Integrity & confidentiality (s.10) | Encrypt in transit and at rest, least-privilege access, no personal data in logs, URLs, analytics events or error trackers; strong password hashing (argon2id/bcrypt/scrypt). |
| Transparency (s.11) | Privacy notice at collection time, in plain language; Sinhala/Tamil/English where users need it. |
| Accountability (s.12) | Keep a record of processing (data map), document decisions in code comments/ADRs. |
| Data-subject rights (ss.13–18) | Build endpoints/flows for access, rectification, erasure, withdrawal of consent/objection, and human review of automated decisions. Responses are due within **21 working days** (s.17). |
| Breach notification (s.23) | Log security events, keep an incident runbook, make it possible to tell *which* users were affected and *when*. |
| DPIA (s.24) | Recommend one for profiling, large-scale special-category data, systematic monitoring, new tech like face recognition. |
| Cross-border transfers (s.26) | Sri Lanka has no major public-cloud region, so most cloud hosting is a cross-border transfer. Surface region choices and third-party SDKs to the user. |
| Direct marketing (s.27) | Marketing SMS/email/calls need prior consent and a working opt-out. |

## 3. Sri Lanka–specific identifiers

- **NIC (National Identity Card)**: old format `#########V/X` (9 digits + letter),
  new format 12 digits starting with the birth year. NICs encode date of birth
  and gender, so a NIC alone is more revealing than it looks. Treat as high-risk:
  mask in UIs (`*******1234V`), never log, never put in URLs, never use real ones
  in fixtures.
- **Mobile numbers**: `+94 7X XXX XXXX`. Personal data; also the main channel for
  marketing (s.27).
- **Passport, driving licence, EPF/ETF numbers, bank accounts**: treat like NIC.
- **Address + Grama Niladhari division** can identify individuals in small
  communities — treat as personal data.

## 4. Run the checker

If the repo has the hook installed, it runs on every `git push`. You can run it
yourself before proposing a commit:

```bash
python3 <skill-dir>/scripts/pdpa_check.py --staged      # staged changes
python3 <skill-dir>/scripts/pdpa_check.py --all         # whole repo
python3 <skill-dir>/scripts/pdpa_check.py --range origin/main..HEAD
```

Fix **error** findings before pushing. For **warning**/**info** findings, fix
them or explain to the user why they're fine. A justified exception can be
suppressed on the same line with `pdpa-ignore: RULE-ID <reason>` — always
include the reason.

## 5. How to talk to the user

- Name the section (e.g. "PDPA s.26, cross-border transfer") so they can look it up.
- Separate *engineering fixes you made* from *decisions they must make*
  (lawful basis, retention period, transfer safeguards, DPO, DPIA).
- If something is uncertain or marked VERIFY, say so plainly.

## References

- `references/act-overview.md` — section-by-section summary of the Act
- `references/developer-checklist.md` — checklist for PRs and design reviews
- `references/code-patterns.md` — concrete patterns (consent records, masking, retention, DSR endpoints, logging redaction)
- `references/legal-status.md` — amendments, rules, operative dates, VERIFY items, official sources
- `data/rules.json` — machine-readable rules used by the checker
