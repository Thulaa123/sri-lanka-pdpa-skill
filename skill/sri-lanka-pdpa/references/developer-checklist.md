# PDPA developer checklist

Use this for PR reviews and design docs. Tick what applies, write "N/A" with
a reason for the rest. These are engineering checks against Act No. 9 of
2022 as amended by Act No. 22 of 2025. Check [commencement and sources](legal-status.md)
and the [section summaries](act-overview.md) before asserting a legal duty.
Sections 2–3 and Parts I and III are scheduled for 1 January 2027.

## A. New or changed data collection

- [ ] Every new personal-data field has a written purpose (s.6) and a lawful basis (s.5, Sch. I).
- [ ] The field is necessary; a less revealing alternative was considered (s.7).
      e.g. year of birth instead of DOB, last 4 of NIC instead of full NIC.
- [ ] Check special categories against s.56 and record the Schedule II condition.
      Check the purpose of biometric processing. Protect financial identifiers
      without automatically classifying them as special.
- [ ] For children under 16, verify parent or legal guardian consent when
      relying on Schedule II(a). Document any other applicable condition.
- [ ] Privacy notice covers Schedule V, including transfers. Record the
      notice version and check timing for indirect collection and reuse (s.11).
- [ ] If consent is the basis: consent record stored (subject, purpose, notice version,
      timestamp, channel), and withdrawal is as easy as giving it (Sch. III, s.14).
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

## D. Data-subject rights (ss.13–19, Part II commencement **VERIFY**)

- [ ] Access/export (s.13), rectification (s.15), erasure (s.16), withdraw consent/object
      (s.14) can be fulfilled — self-service or via an admin tool.
- [ ] Prepare written decisions on requests under ss.13–16 and 18 without
      undue delay and within one month of receipt. Record extension reasons
      and notify before that month expires. Cap the total at three months (s.17).
- [ ] Default to free fulfilment. **VERIFY** any fee rule. Log refusals,
      give reasons unless disclosure is legally prohibited and explain DPA appeals.
- [ ] Provide a review path for solely automated decisions with actual or likely
      irreversible and continuous impacts on constitutional or other written-law
      rights and freedoms. Check s.18(2) exceptions. Retain minimal review evidence.

## E. Third parties and transfers (ss.21–22, 26)

- [ ] Every new SDK, API, vendor or cloud region receiving personal data is listed
      in the data map with its country.
- [ ] Identify direct processing abroad, recipients and sub-processors.
      For public authorities as defined in s.56, **VERIFY** any prescribed
      prohibition under s.26(4)–(5) before choosing a transfer route.
- [ ] Follow the [transfer checks](act-overview.md#cross-border-data-flows).
      Record applicable obligations, the qualifying s.26(2) instrument or
      specific s.26(3) ground and supporting evidence. **VERIFY** the operative
      status of Directives No. 1 of 2026.
- [ ] Review written processor agreements and instructions. Where directive 7
      applies, assign board oversight and annual reporting. Keep the instrument
      and applicable report available for written DPA requests.
- [ ] Analytics/advertising tags load only after consent where required.

## F. Marketing (s.27, Part IV commencement **VERIFY**)

- [ ] Marketing SMS/email/WhatsApp/calls only to people who opted in.
- [ ] Explain free opt-out at contact collection and in every promotion.
      Identify the message's nature and the party it represents. Honour opt-outs.

## G. Incidents (s.23)

- [ ] Security-relevant events are logged (auth, admin access, exports, bulk queries).
- [ ] You can answer "which users, which data, since when" for an incident.
- [ ] Escalate immediately. **VERIFY** final rules for DPA and affected-person
      notification triggers, timing, forms and content. Keep deadlines configurable.

## H. Accountability (ss.12, 20, 24–25)

- [ ] Records of processing / data map updated.
- [ ] Check DPO designation for ministries and government departments and
      assess core processing under s.20(1)(b). **VERIFY** thresholds and guidelines.
      Publish DPO contact details and provide them to the DPA where applicable.
- [ ] Check s.24(1) triggers before processing. Seek DPO assistance for the
      DPIA, document mitigation and check s.25(7) consultation. Repeat the DPIA
      for method, technology or process changes. Prepare for written DPA requests.
