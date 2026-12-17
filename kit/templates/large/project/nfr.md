---
id: nfr
title: Project-wide Non-Functional Requirements
status: DRAFT
version: 0.1.0
owner_role: ba
depends_on: [vision]
approved_by: null
approved_at: null
---
<!-- Guidance: NFRs apply across modules; module docs trace to them. IDs are project-level (NFR-001, no module code). Numbers, not adjectives. ASK for every target. -->
# Non-Functional Requirements

## Performance
### NFR-001: {{PERF_TITLE}}
The system shall respond to {{OPERATION}} within p95 < {{N}} ms at {{LOAD}}.
## Scalability
### NFR-002: {{SCALE_TITLE}}
The system shall support {{N}} concurrent users / {{N}} records with {{GROWTH}} growth.
## Availability & SLA
### NFR-003: {{AVAIL_TITLE}}
The system shall meet {{99.9}}% monthly availability; RPO {{X}}, RTO {{Y}}.
## Security
### NFR-004: {{SEC_TITLE}}
The system shall {{SECURITY_REQUIREMENT}}.
## Privacy & Data Protection
### NFR-005: {{PRIVACY_TITLE}}
The system shall {{PII_HANDLING / consent / erasure}}.
## Accessibility
### NFR-006: {{A11Y_TITLE}}
The UI shall conform to WCAG 2.2 AA (confirm level with user).
## Internationalization & Localization
### NFR-007: {{I18N_TITLE}}
The system shall support locales {{LIST}}, formats {{date/currency}}.
## Browser, Device & Compatibility
### NFR-008: {{COMPAT_TITLE}}
The UI shall support {{browsers+versions}} and {{devices}}.
## Data Retention
### NFR-009: {{RETENTION_TITLE}}
The system shall retain {{DATA}} for {{PERIOD}} then {{delete/archive}}.
## Audit Logging
### NFR-010: {{AUDIT_TITLE}}
The system shall record {{EVENTS}} with actor, time, outcome; retained {{PERIOD}}.

<!-- Module-specific NFRs: define them here (still project-level IDs) and tag "Applies to: {{MOD}}". If an area is N/A write: "N/A: <key> — <reason confirmed by user>". -->

## Open Questions
- None
## Assumptions
- {{ASSUMPTION}}
