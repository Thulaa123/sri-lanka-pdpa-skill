# Personal Data Protection Act, No. 9 of 2022 — overview for developers

Section numbers refer to the [principal Act](https://dpa.gov.lk/acts/Data%20Protection%20Act%20SL%20-%20English%20%282%29.pdf)
as amended by [Act No. 22 of 2025](https://www.parliament.lk/uploads/acts/gbills/english/6384.pdf).
This describes the enacted text and suggests engineering controls. Check
[operative dates and open questions](legal-status.md) before stating a current duty.

## Key definitions (s.56)

| Term | Meaning (simplified) |
|---|---|
| Personal data | Information that can directly or indirectly identify a person, living or deceased. Examples include names, ID numbers, financial or location data and online identifiers. |
| Special categories | Racial or ethnic origin, political opinions, religious or philosophical beliefs, genetic data, biometrics used for unique identification, health, sex life or sexual orientation, offences, criminal proceedings and convictions, and children's personal data. Financial data can identify a person but is not a special category by itself. |
| Child | A person under **16** years of age. Amendment s.14 leaves this definition intact. |
| Controller | The person/body that decides the purposes and means of processing (alone or jointly). |
| Processor | A separate person or entity processing personal data on behalf of a controller. Internal departments and employees acting for their employer are excluded. |
| Processing | Any operation on personal data — collecting, storing, using, disclosing, transferring, erasing, etc. |
| Consent | A free, specific, informed and unambiguous agreement expressed by written declaration or affirmative action. |
| Personal data breach | An act or omission leading to accidental or unlawful destruction, loss, alteration, unauthorised disclosure of, or access to, personal data. |
| Public authority | A Ministry, Department, Provincial Council, local authority or provincial Ministry or Department. Excludes public corporations and companies incorporated under the Companies Act No. 7 of 2007 (amendment s.14). |

## Scope and priority (ss.2–3, scheduled for 1 January 2027)

Check whether processing occurs wholly or partly in Sri Lanka, or the
controller or processor meets any of these conditions under s.2(1).

- Domiciled or ordinarily resident in Sri Lanka.
- Incorporated or established under Sri Lankan law.
- Offers goods or services to people in Sri Lanka or specifically monitors
  their behaviour there.

Section 2(3) excludes non-personal data and an individual's purely personal,
domestic or household use. Section 3 gives the PDPA priority in a conflict
and allows consistent processing under other written law for public authorities.
**VERIFY** any claimed exemption and its legal basis, including the conditions
and commencement of s.40 (Part VII).

## Part I — Processing of personal data (scheduled for 1 January 2027)

| Section | Obligation | Engineering consequence |
|---|---|---|
| s.5, Schedules I–IV | Record the applicable conditions for each purpose. Schedule I covers consent, contractual necessity, legal obligations, emergencies, public tasks and balanced legitimate interests. Check Schedule II for special categories, III for consent and IV for criminal investigations. | For a child, consent under Schedule II(a) comes from a parent or legal guardian. Check alternatives under II(b)–(h) on their own terms. |
| s.6 | Specify explicit, legitimate purposes and prevent incompatible reuse. Section 6(2) covers certain archiving, research and statistics subject to s.10. | Review compatibility, lawful basis and notice before reusing data for analytics or training. |
| s.7 | Keep data adequate, relevant and proportionate to the need. | Challenge every new field. |
| s.8 | Take reasonable steps to erase or correct inaccurate or outdated data without undue delay. | Provide profile edit screens and sync corrections to processors. |
| s.9 | Limit identification to the time needed for the purpose. Longer retention for public-interest archiving, scientific or historical research or statistics is subject to s.10. | Document retention and schedule deletion or anonymisation. |
| s.10 | Use appropriate technical and organisational measures to maintain integrity and confidentiality. | Consider encryption, access controls, secrets management, audit logs, backups and testing. |
| s.11, Schedule V | Provide accessible written or electronic information about processing and Part II request decisions. | Cover purposes, basis, categories, contacts, recipients, transfers, retention, rights and applicable automated decisions. Check items 1–6 for direct collection, new purposes, indirect sources, timing and exceptions. |
| s.12(1) | Controllers implement a Data Protection Management Programme. Amendment ss.3 and 11 move guideline powers to s.51A. | Maintain records, safeguards, oversight, complaint and breach processes and periodic reviews. Include rights workflows under s.12(1)(h) even while Part II timing is unresolved. |

## Part II — Rights of data subjects (commencement **VERIFY**)

Build these workflows for readiness. No Part II start date was found in the
[Orders reviewed](legal-status.md). Read ss.17–19 with amendment ss.4–6.

| Section | Handling a written request |
|---|---|
| s.13 | Provide access, processing confirmation and Schedule V information, subject to s.17. A JSON export is an implementation choice. |
| s.14 | Allow withdrawal of consent without undoing past lawful processing. Support requests to stop further processing on the grounds in Schedule I(e)–(f) or II(f). |
| ss.15–16 | Handle corrections and completion without undue delay. Check erasure grounds, retention duties and any s.17 refusal grounds before deleting. |
| s.17(1)–(1C) | For ss.13–16 and 18, communicate grant or refusal in writing without undue delay and within **one month of receipt**. For assigned reasons, extend by up to two more months (three months total from receipt). Notify the person **before** the first month expires. Give refusal reasons unless written law prohibits disclosure and explain the right to appeal to the DPA. |
| s.17(2)–(6) | Record refusal grounds and supply the record on written DPA request. Support identity checks and authorised representatives. Fulfil requests free unless DPA rules allow a fee. |
| s.18 | Support review requests for solely automated decisions with an actual or likely **irreversible and continuous** impact on rights and freedoms under the Constitution or written law. Check s.18(2) exceptions and the special-category proviso before relying on one. |
| s.19 | The data subject can appeal the listed refusals to the DPA, including refusal to review an automated decision. Track the DPA decision and implementation. **VERIFY** prescribed procedures and periods. |

## Part III — Controllers and processors (scheduled for 1 January 2027)

### Data Protection Officer (ss.20 and 56, amendment ss.7 and 14)

- Section 20(1)(a) covers a Ministry or government department processing
  personal data, with an exception for the judiciary acting judicially.
  Public corporations no longer qualify by that status alone.
- For controllers and processors, also test core activities under s.20(1)(b).
  Check regular and systematic monitoring or special-category processing
  at the prescribed scale and magnitude, or categories posing risk of harm
  to PDPA rights identified by DPA guidelines. **VERIFY** thresholds,
  qualifications and guidelines before deciding.
- An external DPO can perform s.20(5) functions. Publish contact details
  and communicate them to the DPA. The DPO advises on compliance and impact
  assessments, supports training and cooperates with the DPA. For public
  bodies see [Circular 01/2026, paras. 3.1–3.5](https://dpa.gov.lk/media/DPA_Circular_012026_E.pdf).

### Processing safeguards

| Section | What to prepare |
|---|---|
| ss.21–22 | Select capable processors bound by contract or written law covering s.21(1)(b). Keep written instructions, confidentiality, audit support and return or erasure procedures. Track sub-processors and their obligations. |
| s.23 | Plan for controller notification to the DPA and, where required, affected people. **VERIFY** final rules on circumstances, timing, form and content. |
| s.24 (amendment s.8) | Before systematic and extensive evaluation (including profiling), systematic monitoring of public areas or telecom networks, or other activities determined by rules, conduct a data protection impact assessment (DPIA). Document safeguards and repeat on methodology, technology or process changes. Seek DPO assistance. The former qualification “where designated” was removed. **VERIFY** the process if no DPO is appointed. Submit the DPIA and related information on written DPA request. |
| s.25 (amendment s.9) | Mitigate likely harm identified by the DPIA to rights under the PDPA before processing. The amendment repealed s.25(2)–(6), including the residual-risk consultation process and the deeming provision for certain Schedule II safeguards. Section 25(7) retains DPA consultation for the specified s.24(1) processing relating to national security, public order and public health. |

### Cross-border data flows

Use [amendment s.10](https://www.parliament.lk/uploads/acts/gbills/english/6384.pdf#page=9)
and [Directives No. 1 of 2026](https://dpa.gov.lk/media/Personal%20Data%20Protection%20%28Instruments%20for%20Cross-Border%20Data%20Flows%29%20Directives%20No.%201%20of%202026.pdf).
The DPA issued the text dated 18 December 2026 under s.26(2) read with
ss.32(s) and 33(c). **VERIFY** separate operative status in the
[tracker](legal-status.md). Section 26 is in Part III.

1. **Map actual movement.** Section 56 covers personal data moving out
   of Sri Lanka for processing in another territory or country. Record
   destination, purpose, onward flows and roles. Distinguish direct processing
   abroad (directive 6, applicable role obligations continue) from transfers
   to a controller, processor or sub-processor abroad (directive 3).
2. **Check restrictions first.** For a public authority, s.26(4)–(5)
   prohibits flows of categories prescribed by the Minister under the
   statutory request and consultation process. **VERIFY** applicable
   regulations. Directive 10 preserves these limits and other obligations.
   The amendment replaced the former public-authority localisation
   default and country adequacy mechanism (amendment ss.10, 13–14).
3. **Document the route.** Under s.26(1), controllers and processors
   must ensure compliance with Parts I and II and ss.20–25 as applicable.
   For s.26(2), secure enforceable recipient commitments protecting rights
   and remedies using one qualifying instrument below. If relying on
   s.26(3), check the precise exception with counsel. Examples include
   explicit consent after disclosure of possible risks, necessity for a
   contract between the subject and controller, and transit only through
   Sri Lanka. See also [DPA FAQ N.1–4](https://dpa.gov.lk/faqs).
4. **Keep evidence.** For further processing by a recipient potentially
   outside s.2(1), the transferor's board or equivalent must ensure compliance
   steps and receive an annual report (directive 7). Supply copies of the
   applicable instrument and any such report on written DPA request (directive 9).

| Instrument under directives 2–5 and 11 | Evidence for the transfer |
|---|---|
| Binding corporate rules | Both parties belong to the group under common control and are bound by the relevant rules. |
| Agreement | Both parties entered into a qualifying agreement covering this processing. |
| Code of conduct | The recipient undertakes to comply with a code subject to mandatory expert monitoring. |
| Binding certification scheme | The recipient is certified under a qualifying scheme. Check directive 4 and its Schedule for coverage. |
| Cross-border processing impact assessment | The transferor assesses destination law, enforcement and the recipient's binding commitments together. Document why they reasonably safeguard PDPA rights and remedies. This is a separate test from s.24. |

For the first four instruments, directive 4 requires binding, enforceable
written obligations matching the recipient's role and express rights that
data subjects can enforce for the processing of their data.
Directive 8 includes written, binding and enforceable agreements for relevant
processor and sub-processor flows. Check these obligations even when using
another instrument. Its reference to Part II does not appoint a Part II date.

## Part IV — Solicited messages (s.27, commencement **VERIFY**)

Design for Schedule III consent before covered promotions. Explain how to
opt out free at contact collection and with each message. Identify the
message's nature and the controller or third party on whose behalf it is
sent. Check the scope and internet-ad exception in s.27(6).

## Authority and penalties

The DPA is established under Part V (ss.28–35). **VERIFY** commencement
of Part VII before citing penalties as operative. Section 38(1) sets a
maximum of LKR 10 million per failure to comply with a **s.35 directive**.
After a prior penalty, s.38(2) adds twice the penalty imposed for the
second and each subsequent non-compliance. See s.38(6) for potential
liability of directors, responsible officers and partners and the defences
of lack of knowledge or due care and diligence. For the repeat-penalty
calculation, use s.38(2) directly. The [DPA FAQ O.2](https://dpa.gov.lk/faqs)
refers to the previous fine, which differs from the statutory wording.
