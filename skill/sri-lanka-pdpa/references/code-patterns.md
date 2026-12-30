# Code patterns

Short, language-agnostic patterns with examples. Adapt to the project's stack;
don't paste them blindly. These examples support the [Act as amended](act-overview.md).
Check [operative dates and final rules](legal-status.md) before enabling
statutory deadlines or describing a workflow as mandatory.

## 1. Consent record (s.5, s.14)

Store consent as an append-only event, not a boolean on the user row.

```sql
CREATE TABLE consent_events (
  id              BIGSERIAL PRIMARY KEY,
  subject_id      UUID        NOT NULL,
  purpose         TEXT        NOT NULL,   -- 'marketing_sms', 'analytics', ...
  granted         BOOLEAN     NOT NULL,   -- false = withdrawal
  notice_version  TEXT        NOT NULL,   -- which privacy notice they saw
  channel         TEXT        NOT NULL,   -- 'web_signup', 'app_settings', ...
  language        TEXT,                   -- 'si', 'ta', 'en'
  created_at      TIMESTAMPTZ NOT NULL DEFAULT now()
);
-- current state = latest event per (subject_id, purpose)
```

Check consent at the point of use, not only at signup:

```ts
if (!(await consent.has(userId, "marketing_sms"))) return; // s.27 readiness, Part IV date VERIFY
```

## 2. Masking Sri Lankan identifiers

```ts
// Old NIC: 9 digits + V/X; new NIC: 12 digits
export function maskNic(nic: string): string {
  const s = nic.trim();
  return s.length <= 4 ? "****" : "*".repeat(s.length - 4) + s.slice(-4);
}
export function maskLkMobile(p: string): string {
  const d = p.replace(/\D/g, "");
  return d.length >= 4 ? `+94 ** *** ${d.slice(-4)}` : "****";
}
```

Validate NICs without storing more than needed. If you only need age
verification, derive "is over 18" at input time and drop the NIC.

## 3. Keep personal data out of logs (s.10)

```python
import logging, re
NIC = re.compile(r"\b(\d{9}[VvXx]|(19|20)\d{10})\b")
PHONE = re.compile(r"(\+94|0)7\d{8}\b")
EMAIL = re.compile(r"[\w.+-]+@[\w-]+\.[\w.]+")

class RedactPII(logging.Filter):
    def filter(self, record):
        msg = record.getMessage()
        for rx, tag in ((NIC, "[NIC]"), (PHONE, "[PHONE]"), (EMAIL, "[EMAIL]")):
            msg = rx.sub(tag, msg)
        record.msg, record.args = msg, ()
        return True

logging.getLogger().addFilter(RedactPII())
```

Log stable internal IDs (`user_id=9f3c…`) instead of names, emails or NICs.
Configure error trackers (e.g. Sentry `beforeSend`, `sendDefaultPii: false`) to scrub too.

## 4. No personal data in URLs (s.10)

Bad: `GET /api/users?nic=<identifier>` — ends up in access logs, proxies, browser history.
Good: `POST /api/users/lookup` with the NIC in the JSON body, or look up by opaque ID.

## 5. Retention job (s.9)

```sql
-- Example only. Choose the retention period by purpose and check holds first.
UPDATE users
   SET name = NULL, email = NULL, phone = NULL, nic = NULL,
       identifiers_cleared_at = now()
 WHERE last_active_at < now() - interval '24 months'
   AND identifiers_cleared_at IS NULL;
```

Run it on a schedule, log counts and alert if it fails. Under s.56, only
call the result anonymous if remaining fields and linked records can no
longer identify the person. Clearing these four fields alone cannot guarantee that.

## 6. Data-subject request endpoints (ss.13–19)

**VERIFY** Part II commencement. Prepare these flows under s.12(1)(h)
and check identity and authority before disclosing or changing records.

```
GET    /me/data            -> access, confirmation and Schedule V details    s.13
PATCH  /me                 -> correct profile fields                         s.15
POST   /me/erasure         -> assess grounds and holds before deletion       s.16
POST   /me/consents        -> grant/withdraw per purpose                     ss.5, 14
POST   /me/objections      -> assess request to stop further processing      s.14(2)
POST   /me/decision-review -> request human review of an automated decision  s.18
```

Track `received_at`, `initial_due_at`, `extension_reason`, `extension_notified_at`,
`due_at`, `decision_sent_at` and `refusal_reason`. Under amended s.17, plan
for a written grant or refusal without undue delay and within one month
of receipt for written requests under ss.13–16 and 18. Use month-based
calculations. Only extend for recorded reasons, notify before the initial
deadline and cap any extension at two further months (three months in all
from receipt). On refusal, explain the DPA appeal route and give reasons
unless written law prohibits disclosure. Default to no fee.

## 7. Consent-based analytics (ss.5, 11, 26)

```html
<script>
  window.addEventListener("consent:analytics", () => {
    const s = document.createElement("script");
    s.src = "https://www.googletagmanager.com/gtag/js?id=G-XXXX";
    document.head.appendChild(s);
  });
</script>
```

Also handle withdrawal. Trace the SDK's actual destinations, including
onward processing. For data moving out of Sri Lanka, record the recipient,
role, purpose and [s.26 assessment](act-overview.md#cross-border-data-flows).
An analytics opt-in alone does not establish explicit consent after risk
disclosure under s.26(3)(a).

## 8. Password storage (s.10)

```python
from argon2 import PasswordHasher
ph = PasswordHasher()           # argon2id with sane defaults
hash_ = ph.hash(password)
ph.verify(hash_, attempt)
```

Never MD5, SHA-1, or unsalted SHA-256 for passwords.

## 9. Children (Sch. II)

- Ask for age before collecting anything else if the service could attract under-16s.
- Record the applicable Schedule II condition. If relying on II(a), verify
  a parent or legal guardian's consent before the covered processing.
- As an engineering safeguard, disable profiling and targeted ads for children.

## 10. Breach readiness (s.23)

- Audit log for admin reads/exports: who, what record set, when, from where.
- A query to list affected users for a time window and data type.
- A runbook in the repo (`docs/incident-response.md`) with Authority contact steps.
- Immediate escalation and configurable notification timers. **VERIFY** final
  s.23 rules before configuring a legal deadline from any consultation text.
