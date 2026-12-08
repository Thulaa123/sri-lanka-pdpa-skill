# Code patterns

Short, language-agnostic patterns with examples. Adapt to the project's stack;
don't paste them blindly.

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
if (!(await consent.has(userId, "marketing_sms"))) return; // s.27
```

## 2. Masking Sri Lankan identifiers

```ts
// Old NIC: 9 digits + V/X; new NIC: 12 digits
export function maskNic(nic: string): string {
  const s = nic.trim();
  return s.length <= 4 ? "****" : "*".repeat(s.length - 4) + s.slice(-4);
}
export function maskLkMobile(p: string): string {
  const d = p.replace(/\D/g, "");          // 94771234567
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

Bad: `GET /api/users?nic=199012345678` — ends up in access logs, proxies, browser history.
Good: `POST /api/users/lookup` with the NIC in the JSON body, or look up by opaque ID.

## 5. Retention job (s.9)

```sql
-- documented policy: inactive accounts anonymised after 24 months (example value — the
-- organisation must decide the actual period)
UPDATE users
   SET name = NULL, email = NULL, phone = NULL, nic = NULL,
       anonymised_at = now()
 WHERE last_active_at < now() - interval '24 months'
   AND anonymised_at IS NULL;
```

Run it on a schedule, log counts (not contents), and alert if it fails.

## 6. Data-subject request endpoints (ss.13–17)

```
GET    /me/data            -> export everything about the caller (JSON)       s.13
PATCH  /me                 -> correct profile fields                         s.15
POST   /me/erasure         -> queue erasure job, return request id           s.16
POST   /me/consents        -> grant/withdraw per purpose                     s.14
POST   /me/decision-review -> request human review of an automated decision  s.18
```

Back them with a `dsr_requests` table holding `type`, `status`, `received_at`,
`due_at` (received + 21 working days, skipping Sri Lankan public holidays),
`closed_at` and `refusal_reason`.

## 7. Analytics only after consent (s.5, s.26)

```html
<script>
  window.addEventListener("consent:analytics", () => {
    const s = document.createElement("script");
    s.src = "https://www.googletagmanager.com/gtag/js?id=G-XXXX";
    document.head.appendChild(s);
  });
</script>
```

Note that most analytics vendors process data outside Sri Lanka, so this is also a cross-border transfer.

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
- If under 16: collect a guardian contact, send a verification, and hold the account
  in a limited state until the guardian consents.
- No profiling or targeted advertising to children.

## 10. Breach readiness (s.23)

- Audit log for admin reads/exports: who, what record set, when, from where.
- A query to list affected users for a time window and data type.
- A runbook in the repo (`docs/incident-response.md`) with Authority contact steps.
