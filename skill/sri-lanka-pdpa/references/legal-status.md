# Legal status tracker

**Last reviewed:** 2026-12-08 · **Skill version:** 0.1.0 · **Rules version:** 2026.12.0

This file is the part of the skill that changes when the law changes. The
project's source watcher checks the official sites below every day and opens an
issue when something changes. Maintainers then update this file and cut a release,
and installed copies pick it up through `scripts/update.py`.

## Instruments

| Instrument | Status as known | Confidence |
|---|---|---|
| Personal Data Protection Act, No. 9 of 2022 | Certified 19 March 2022. Principal Act. | Confirmed |
| Personal Data Protection (Amendment) Act | An amendment has been in the legislative process to revise provisions incl. DPO criteria, cross-border transfers and timelines. | **VERIFY** — confirm number, year, certification date and changed sections. |
| Data Protection Authority of Sri Lanka | Established under Part V of the Act. | Confirmed |
| Rules / regulations / guidelines issued by the Authority (Gazette) | Expected to cover breach notification timelines and forms, DPO registration, fees, cross-border safeguards, etc. | **VERIFY** — list each gazette with number and date. |

## Operative dates

The Act brings its Parts into force on different dates set by gazette notification.
Dates have previously been postponed.

| Part | Subject | Operative date | Confidence |
|---|---|---|---|
| Part V | Data Protection Authority | In force | Confirmed |
| Parts I–IV, VI+ | Obligations, rights, controllers & processors, unsolicited messages, enforcement | **VERIFY** — check the latest gazette | **VERIFY** |

> Agents: if a user asks "is the PDPA in force yet?", say what this table says,
> flag that it may be out of date, and point to the official sources. Advise
> building to the Act's standards either way — it is good engineering practice and
> clients/partners increasingly require it.

## Open VERIFY items

Maintainers: resolve these from official texts and record the citation.

1. Amendment Act number, certification date and list of amended sections.
2. Operative dates for Parts I–IV and VI onwards.
3. Breach notification deadline and notification form (rules under s.23).
4. Whether the amendment changed the definition of "child" (under 16).
5. Amended DPO designation criteria (s.20).
6. Amended cross-border transfer regime (s.26) and any adequacy list.
7. Current penalty amounts and whether they have been revised.
8. Any registration requirement for controllers with the Authority, and fees.

## Official sources (watched daily)

These are the sources the project's source watcher monitors, configured in
`sources.json` at the repo root:

- Data Protection Authority of Sri Lanka — https://www.dpa.gov.lk/
- Parliament of Sri Lanka, Acts & Bills — https://www.parliament.lk/
- Department of Government Printing, Gazettes — https://documents.gov.lk/
- Legal Draftsman's Department — https://www.ldd.gov.lk/

## Change log (legal content)

| Date | Change | Source |
|---|---|---|
| 2026-12-08 | Initial version. | Act No. 9 of 2022 |
