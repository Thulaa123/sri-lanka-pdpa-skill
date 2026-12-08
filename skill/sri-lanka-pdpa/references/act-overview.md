# Personal Data Protection Act, No. 9 of 2022 — overview for developers

Plain-language summary, organised the way developers meet the obligations.
Section numbers refer to the Act as originally certified (19 March 2022).
Amendments can renumber or change provisions — check `legal-status.md`.

Confidence markers:
- no marker — consistent with the published text as understood when this was written
- **VERIFY** — unconfirmed or likely to have changed; check the official text before relying on it

## Key definitions (s.56)

| Term | Meaning (simplified) |
|---|---|
| Personal data | Any information relating to an identified or identifiable natural person — name, ID number, financial data, location data, online identifier, or factors specific to their physical, physiological, genetic, psychological, economic, cultural or social identity. |
| Special categories | Data revealing racial or ethnic origin, political opinions, religious or philosophical beliefs, financial data, health data, genetic data, biometric data, data on sex life or sexual orientation, data on offences/criminal proceedings, and personal data of a child. |
| Child | A person under **16** years of age. **VERIFY** whether the amendment changed this. |
| Controller | The person/body that decides the purposes and means of processing (alone or jointly). |
| Processor | Processes personal data on behalf of a controller (e.g. your SaaS vendor, or you, when you build for a client). |
| Processing | Any operation on personal data — collecting, storing, using, disclosing, transferring, erasing, etc. |
| Consent | Freely given, specific, informed and unambiguous indication of agreement, by statement or clear affirmative action. |
| Personal data breach | A breach of security leading to accidental or unlawful destruction, loss, alteration, unauthorised disclosure of, or access to, personal data. |

## Scope (s.2)

Applies to processing:
- wholly or partly within Sri Lanka; or
- by a controller/processor domiciled/ordinarily resident, incorporated or established in Sri Lanka; or
- where goods/services are offered to data subjects in Sri Lanka (including via online platforms), or their behaviour in Sri Lanka is specifically monitored.

Purely personal/household processing is excluded. Some processing for national
security, public order, journalism/art/literature, research and statistics has
exemptions or modifications — **VERIFY** exact scope before relying on one.

## Part I — Obligations of controllers

| Section | Obligation | Engineering consequence |
|---|---|---|
| s.5 + Schedule I | Process only on a lawful condition: consent; contract; legal obligation; vital interests; public interest/official authority; legitimate interests (balanced against the data subject's rights). | Record the lawful basis per purpose. Don't default to consent when another basis fits better, but where consent is used, capture and honour it. |
| s.5 + Schedule II | Special categories need an additional condition (e.g. explicit consent, employment law, vital interests, medical purposes, legal claims). Children's data needs parental/guardian consent. | Isolate special-category data, encrypt, restrict access, age-gate, add parental-consent flows. |
| s.6 | Purpose limitation — specified, explicit, legitimate purposes; no incompatible further processing. | Tag data by purpose; block reuse in analytics/ML without a new basis. |
| s.7 | Data minimisation — adequate, relevant, limited to what is necessary. | Challenge every new field. |
| s.8 | Accuracy — accurate and kept up to date; erase/rectify inaccurate data without delay. | Profile edit screens; sync corrections to processors. |
| s.9 | Storage limitation — kept in identifiable form only as long as necessary (longer only for archiving/research/statistics with safeguards). | Retention policy per table + scheduled deletion/anonymisation. |
| s.10 | Integrity and confidentiality — appropriate technical and organisational measures (encryption, pseudonymisation, access control, resilience, regular testing). | Encryption, RBAC, secrets management, audit logs, backups, pen-testing. |
| s.11 | Transparency — provide information about processing (Schedule V-style information: identity of controller, purposes, recipients, transfers, retention, rights, contact details) in clear, plain language. | Privacy notice at point of collection; layered notices in-app. |
| s.12 | Accountability — implement a data protection management programme, policies and documentation. | Records of processing, DPIA records, ADRs. |

## Part II — Rights of data subjects

| Section | Right | Build |
|---|---|---|
| s.13 | Access — confirmation of processing and a copy of the data. | Export endpoint (machine-readable JSON/CSV). |
| s.14 | Withdraw consent / object to processing. | Consent toggle; stop processing quickly; propagate to processors. |
| s.15 | Rectification or completion. | Editable profile; correction request flow. |
| s.16 | Erasure (in specified circumstances). | Hard delete or irreversible anonymisation across DB, search index, caches, object storage, backups (on rotation), processors. |
| s.17 | Controller must respond within **21 working days**, informing the data subject if refused with reasons. | Track requests with SLA timers. |
| s.18 | Not to be subject to decisions based solely on automated processing that produce legal or similarly significant effects, subject to exceptions; right to request review. | Human-review path for credit scoring, hiring filters, fraud bans, etc. Log the inputs and model version for each decision. |
| s.19 | Appeal to the Data Protection Authority if refused. | Mention in refusal messages. |

## Part III — Controllers and processors

| Section | Obligation | Notes |
|---|---|---|
| s.20 | Designate a **Data Protection Officer** where processing is by a public authority, or core activities involve large-scale regular/systematic monitoring or large-scale special categories. | **VERIFY** amended criteria. |
| s.22 | Processors must act only on documented instructions, keep confidentiality, assist the controller. | Data processing agreements with vendors. |
| s.23 | **Personal data breach notification** to the Authority (and in some cases data subjects), in the manner and time set by rules. | Timeline is set by rules — see `legal-status.md`. Engineering default until confirmed: be able to notify within **72 hours** of discovery. |
| s.24 | **Data Protection Impact Assessment** before processing likely to result in high risk (systematic profiling, large-scale special categories, systematic monitoring of public areas, new technologies). | |
| s.25 | Prior consultation with the Authority where a DPIA shows high residual risk. | **VERIFY** |
| s.26 | **Cross-border data flow** — public authorities: generally within Sri Lanka unless the Authority and relevant regulator classify otherwise; others: to adequate third countries, or with appropriate safeguards (binding instruments/contracts), or under listed exceptions (consent, contract, vital interests, etc.). | **VERIFY** — reported to be revised by the amendment. Practically: document every region/vendor that receives personal data. |

## Part IV — Unsolicited messages (s.27)

Using personal data to send direct-marketing messages (SMS, email, phone,
automated calls, messaging apps) requires prior consent, clear identification of
the sender, and an easy way to opt out.

## Part V onwards — The Authority, enforcement, penalties

- The **Data Protection Authority of Sri Lanka** supervises compliance, issues
  rules, guidelines and directives, and can investigate.
- Administrative penalties of up to **LKR 10 million per non-compliance**, with
  repeated non-compliance attracting an additional penalty (up to twice the
  amount). **VERIFY** current amounts.
- Directors/officers may be personally liable in some cases. **VERIFY**

## Official sources

See `legal-status.md` for links. Always cite the official text for anything
that matters.
