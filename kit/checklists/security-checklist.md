# Security checklist

## OWASP Top 10 (2021)
- [ ] A01 Broken access control: authZ on every endpoint/object (no IDOR), deny by default, CORS strict
- [ ] A02 Cryptographic failures: TLS everywhere, strong password hashing (argon2/bcrypt/scrypt), no custom crypto, secrets not in repo
- [ ] A03 Injection: parameterised queries/ORM, output encoding, no shell/eval with user input
- [ ] A04 Insecure design: threat model (STRIDE) reflected in code; abuse cases tested
- [ ] A05 Security misconfiguration: no default creds/debug in prod, hardened headers, least-privilege infra
- [ ] A06 Vulnerable/outdated components: dependency audit clean (no high/critical), lockfile committed
- [ ] A07 Identification & auth failures: MFA where required, lockout/rate limit, secure session/token handling, password reset safe
- [ ] A08 Software & data integrity: signed/pinned CI actions and images, no unsafe deserialisation, verified updates
- [ ] A09 Logging & monitoring failures: auth/admin events logged, alerts defined, logs tamper-resistant
- [ ] A10 SSRF: allow-list outbound URLs, block internal ranges/metadata endpoints

## OWASP API Security Top 10 (2023)
- [ ] API1 Object-level authorization · API2 Broken authentication · API3 Object property-level authorization (no mass assignment / excessive data exposure)
- [ ] API4 Unrestricted resource consumption (rate limit, pagination caps, payload size limits)
- [ ] API5 Function-level authorization · API6 Sensitive business flows protected (anti-automation)
- [ ] API7 SSRF · API8 Security misconfiguration · API9 Improper inventory (no shadow/old versions) · API10 Unsafe consumption of third-party APIs

## Cross-cutting
- [ ] Secrets: none in code/history (`git grep` + secret scan); stored in secret manager; rotated
- [ ] Dependencies: audit in CI; automated update PRs; licence check
- [ ] Input validation: schema validation server-side, size/type limits, file-upload checks (type, size, scan, no exec)
- [ ] Logging of PII: masked/omitted; no tokens/passwords in logs or errors
- [ ] Headers: HSTS, CSP, X-Content-Type-Options, frame-ancestors/X-Frame-Options, Referrer-Policy, Permissions-Policy
- [ ] CORS: explicit origins, no wildcard with credentials
- [ ] Cookies: HttpOnly, Secure, SameSite; CSRF protection for cookie auth
- [ ] Rate limiting and brute-force protection on auth and costly endpoints
- [ ] Error responses leak no stack traces/internals
- [ ] Data: encryption at rest for PII, backups encrypted, retention enforced
- [ ] Infra: least-privilege IAM, no public buckets/DBs, network segmentation, container runs non-root
- [ ] SAST run and triaged; DAST/pen-test per compliance requirement
