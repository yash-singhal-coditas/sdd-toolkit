---
id: architecture
title: Project Architecture
status: DRAFT
version: 0.1.0
owner_role: architect
depends_on: [vision, nfr]
approved_by: null
approved_at: null
---
<!-- Guidance: C4 in mermaid. Stack is chosen via ADR (decisions/); never assume a stack - ASK, offer options with trade-offs. -->
# Project Architecture

## Context (C4 Level 1)
```mermaid
C4Context
  Person(user, "{{PERSONA}}")
  System(sys, "{{PROJECT_NAME}}")
  System_Ext(ext, "{{EXTERNAL_SYSTEM}}")
  Rel(user, sys, "uses")
  Rel(sys, ext, "calls")
```

## Container (C4 Level 2)
```mermaid
C4Container
  Container(web, "{{WEB_APP}}", "{{TECH}}")
  Container(api, "{{API}}", "{{TECH}}")
  ContainerDb(db, "{{DB}}", "{{TECH}}")
  Rel(web, api, "HTTPS/JSON")
  Rel(api, db, "SQL")
```

## Components
| Component | Container | Responsibility | Implements |
|---|---|---|---|
| {{COMPONENT}} | {{CONTAINER}} | {{RESP}} | REQ-001 |

## Decisions
<!-- One line per ADR; details in decisions/ADR-###-slug.md. Stack, hosting, DB, auth approach each need an ADR. -->
| ADR | Decision | Status |
|---|---|---|
| ADR-001 | {{STACK_DECISION}} | proposed |

## Authentication & Authorization
<!-- ASK: IdP/SSO, MFA, session/token model, roles/permissions matrix. -->
- AuthN: {{METHOD}}
- AuthZ model: {{RBAC/ABAC}}
| Role | Permissions |
|---|---|
| {{ROLE}} | {{PERMS}} |

## Integrations
| System | Direction | Protocol | Auth | Failure handling (timeout/retry/circuit) |
|---|---|---|---|---|
| {{SYSTEM}} | in/out | {{REST/queue}} | {{KEY/OAuth}} | {{POLICY}} |

## Threat Model (STRIDE)
<!-- Per trust boundary / asset. Each threat needs a mitigation and, where testable, an NFR/AC. -->
| Threat | STRIDE | Asset / boundary | Mitigation |
|---|---|---|---|
| {{THREAT}} | S/T/R/I/D/E | {{ASSET}} | {{MITIGATION}} |

## Observability (Logging, Monitoring, Tracing, Alerts)
- Logging: {{structured JSON, levels, correlation id, no PII}}
- Metrics: {{RED/USE metrics, business metrics}}
- Tracing: {{tool}}
- Alerts: {{condition -> severity -> channel}}

## Cost Estimate
<!-- Run-cost per month by component/environment; assumptions and volumes must be user-confirmed. -->
| Item | Unit cost | Volume | Monthly |
|---|---|---|---|
| {{ITEM}} | {{COST}} | {{VOL}} | {{TOTAL}} |

## Module Boundaries & Contracts
<!-- Modules own their data; cross-module calls only via documented API/events. Each module's design.md refines this. -->
| Module | Responsibility | Exposes | Consumes |
|---|---|---|---|
| {{MOD}} | {{RESP}} | {{API/events}} | {{OTHER_MODULES}} |

## Definition of Ready / Definition of Done
<!-- Project-wide; full lists in ~/.claude/sdd-kit/checklists/dor-dod.md. Modules may tighten, not loosen. -->
- DoR (task): spec linked, AC clear, deps done, Files listed.
- DoD (task): tests first and green, lint/typecheck clean, scope check passes, docs updated.
- DoD (story/module/release): all AC tests pass, review + security + a11y clean, release checklist done.

## Open Questions
- None
## Assumptions
- {{ASSUMPTION}}
