---
id: requirements
title: Requirements
status: DRAFT
version: 0.1.0
owner_role: ba
depends_on: [vision]
approved_by: null
approved_at: null
---
# Requirements

## Functional Requirements
### REQ-001: Create todo
The system shall let a user create a todo.

### REQ-002: Delete todo
The system shall let a user delete a todo.

## Performance
### NFR-001: Create latency
p95 below 300 ms.
## Scalability
Up to 1k users.
## Availability
99.9% monthly.
## Security
OWASP ASVS L1.
## Privacy
No PII beyond email.
## Accessibility
WCAG 2.1 AA.
## Internationalization
English only.
## Browser and Device Compatibility
Latest two evergreen browsers.
## Retention
Todos kept until deleted.
## Audit
Create and delete are logged.

## Open Questions
- None
## Assumptions
- [CONFIRMED 2026-01-01] Scope as agreed with the user.
