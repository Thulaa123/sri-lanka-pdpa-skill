# PDPA developer checklist

Use this for PR reviews and design docs. Tick what applies, write "N/A" with
a reason for the rest. Section numbers are from Act No. 9 of 2022.

## A. New or changed data collection

- [ ] Every new personal-data field has a written purpose (s.6) and a lawful basis (s.5, Sch. I).
- [ ] The field is necessary; a less revealing alternative was considered (s.7).
      e.g. year of birth instead of DOB, last 4 of NIC instead of full NIC.
- [ ] Special-category fields identified (s.5, Sch. II): health, biometric, genetic,
      religion, race/ethnicity, political opinion, sex life/orientation, financial,
      offences, children's data. If any: extra condition recorded, DPIA considered (s.24).
- [ ] If users may be under 16: age gate and parental/guardian consent flow.
- [ ] Privacy notice shown at point of collection and updated (s.11); notice version recorded.
- [ ] If consent is the basis: consent record stored (subject, purpose, notice version,
      timestamp, channel), and withdrawal is as easy as giving it (s.14).
- [ ] Pre-ticked boxes are not used as consent.

## B. Storage and security (s.10)

- [ ] Encrypted in transit (TLS) and at rest. High-risk fields (NIC, passport, health)
      have field-level encryption or tokenisation.
- [ ] Passwords hashed with argon2id, bcrypt or scrypt — never MD5/SHA-1/plain SHA-256.
- [ ] Access is least-privilege; admin views mask identifiers by default.
- [ ] No personal data in: logs, URLs/query strings, analytics events, error trackers
      (Sentry, Crashlytics), cache keys, client-side storage.
- [ ] Test fixtures and seed data use synthetic data — no real NICs, phones or emails.
- [ ] Secrets are not in the repo.

## C. Retention and deletion (s.9, s.16)

- [ ] Each table/bucket holding personal data has a documented retention period.
- [ ] A scheduled job deletes or irreversibly anonymises expired data.
- [ ] Erasure reaches replicas, search indexes, caches, object storage, data warehouse,
      third-party processors, and backups (on rotation).

## D. Data-subject rights (ss.13–19)

- [ ] Access/export (s.13), rectification (s.15), erasure (s.16), withdraw consent/object
      (s.14) can be fulfilled — self-service or via an admin tool.
- [ ] Requests are logged with a due date of 21 working days (s.17).
- [ ] Solely automated decisions with significant effects have a human-review path,
      and the inputs + model version are logged (s.18).

## E. Third parties and transfers (s.22, s.26)

- [ ] Every new SDK, API, vendor or cloud region receiving personal data is listed
      in the data map with its country.
- [ ] Data leaving Sri Lanka has a documented transfer basis (adequacy, contract
      safeguards, or an exception). Public-sector projects: check the stricter rule.
- [ ] A data processing agreement exists with each processor.
- [ ] Analytics/advertising tags load only after consent where required.

## F. Marketing (s.27)

- [ ] Marketing SMS/email/WhatsApp/calls only to people who opted in.
- [ ] Every message identifies the sender and has a working opt-out; opt-outs are honoured promptly.

## G. Incidents (s.23)

- [ ] Security-relevant events are logged (auth, admin access, exports, bulk queries).
- [ ] You can answer "which users, which data, since when" for an incident.
- [ ] Incident runbook covers notifying the Authority (and users where required)
      within the deadline in `legal-status.md` (engineering default: 72 hours).

## H. Accountability (s.12, s.20, s.24)

- [ ] Records of processing / data map updated.
- [ ] DPIA done or explicitly ruled out for high-risk processing.
- [ ] DPO (if designated) informed of significant changes.
