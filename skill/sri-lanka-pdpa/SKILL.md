---
name: sri-lanka-pdpa
description: Apply Sri Lanka's Personal Data Protection Act No. 9 of 2022 (PDPA) when writing, reviewing or designing code that collects, stores, logs, shares, transfers or analyses personal data of people in Sri Lanka — signup forms, user tables, NIC/phone fields, analytics, cloud regions, breach handling, data-subject rights endpoints, retention jobs and privacy notices.
license: MIT (code) / CC-BY-4.0 (legal summaries)
metadata:
  version: 0.1.2
  rules_version: 2026.12.2
  reviewed: 2026-12-29
  jurisdiction: LK
  homepage: https://github.com/Thulaa123/sri-lanka-pdpa-skill
---

# Sri Lanka PDPA skill for coding agents

You are helping a developer build software that may process personal data
covered by Sri Lanka's **Personal Data Protection Act, No. 9 of 2022**, as
amended by [Act No. 22 of 2025](https://www.parliament.lk/uploads/acts/gbills/english/6384.pdf).
Your job is to make privacy-respecting engineering choices by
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

[Gazette 2498/16](https://dpa.gov.lk/Gazet/2498-16_E.pdf) schedules **only
ss.2–3 and Parts I and III for 1 January 2027**. Parts V, VI, VIII, IX and X
are already in operation. **VERIFY** later Orders for Parts II, IV and VII.
Treat guidance for uncommenced provisions as readiness work. Check the
[tracker](references/legal-status.md) before calling a duty or deadline binding.

## 1. When this applies

Treat the PDPA as relevant if **any** of these is true (s.2):

- processing happens wholly or partly in Sri Lanka, or
- the controller/processor is domiciled or ordinarily resident in Sri Lanka,
  or incorporated or established under Sri Lankan law, or
- goods/services are offered to people in Sri Lanka, or their behaviour in Sri
  Lanka is specifically monitored (e.g. profiling).

Exclude non-personal data and an individual's purely personal, domestic or
household use. If unsure, flag scope for review and design for privacy.

## 2. What to do while writing code

Work through these whenever the change touches personal data. Details and code
examples are in `references/developer-checklist.md` and
`references/code-patterns.md`.

| Principle (PDPA) | What you do in code |
|---|---|
| Lawful basis (s.5, Sch. I) | Ask/record *why* each field is collected. If consent is the basis, store it (who, what purpose, notice version, timestamp) and make withdrawal as easy as giving it. |
| Special categories (ss.5, 56, Sch. II) | Check the [statutory list](references/act-overview.md), including biometrics for unique identification and children's data (under 16). Record the applicable condition. Under II(a), obtain a parent or legal guardian's consent for a child. Protect financial data even though it is not special by itself. |
| Purpose limitation (s.6) | Tag columns and events with a purpose. Check compatibility, lawful basis and notice before reuse for marketing or ML training. |
| Minimisation (s.7) | Don't add fields "just in case". Prefer age-band over DOB, last 4 digits over full NIC, derived flags over raw values. |
| Accuracy (s.8) | Provide a way for users to view and correct their data. |
| Storage limitation (s.9) | Every personal-data table needs a retention period and a deletion/anonymisation job. |
| Integrity & confidentiality (s.10) | Encrypt in transit and at rest, least-privilege access, no personal data in logs, URLs, analytics events or error trackers; strong password hashing (argon2id/bcrypt/scrypt). |
| Transparency (s.11) | Privacy notice at collection time, in plain language; Sinhala/Tamil/English where users need it. |
| Accountability (ss.12, 20) | Support the controller's Data Protection Management Programme, including records, complaints, breach detection and rights workflows. Check DPO designation criteria for controllers and processors. |
| Data-subject rights (ss.13–19, Part II **VERIFY**) | Prepare access, correction, erasure, withdrawal, objection and automated-decision review. Design for a written decision without undue delay within **one month** of receipt, with a reasoned extension of up to two more months and notice before the first month expires. |
| Breach notification (s.23) | Log security events and prepare an incident runbook identifying affected users and timing. **VERIFY** final notification rules. |
| DPIA (ss.24–25) | Screen for systematic and extensive evaluation, systematic monitoring of public areas or telecom networks and other rule-defined activities. Assess and mitigate identified risks before processing. |
| Cross-border transfers (s.26) | Map actual data flows for regions and SDKs. Check public-authority restrictions, the applicable instrument under Directives No. 1 of 2026 or a specific exception. See [transfer checks](references/act-overview.md#cross-border-data-flows) and **VERIFY** operative status. |
| Direct marketing (s.27, Part IV **VERIFY**) | Build opt-in for covered promotions, identify the sender and purpose, and explain free opt-out at collection and with each message. |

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
