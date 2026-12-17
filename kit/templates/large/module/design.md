---
id: {{MOD_SLUG}}/design
title: {{MODULE_NAME}} — Design
status: DRAFT
version: 0.1.0
owner_role: architect
depends_on: [{{MOD_SLUG}}/requirements, {{MOD_SLUG}}/stories, architecture]
approved_by: null
approved_at: null
---
<!-- Guidance: refine 00-project/architecture.md for this module; do not contradict it (propose an ADR if needed). Keep short. -->
# {{MODULE_NAME}} — Design

## Context & Container View
```mermaid
flowchart LR
  {{CALLER}} --> {{MODULE_COMPONENT}} --> {{DEPENDENCY}}
```

## Components
| Component | Responsibility | Implements |
|---|---|---|
| {{COMPONENT}} | {{RESP}} | REQ-{{MOD}}-001 |

## Key Flows (sequence)
```mermaid
sequenceDiagram
  Client->>{{COMPONENT}}: {{REQUEST}}
  {{COMPONENT}}->>{{DB}}: {{QUERY}}
```

## Decisions
| ADR | Decision | Status |
|---|---|---|
| ADR-{{NNN}} | {{MODULE_DECISION}} | proposed |

## Authentication & Authorization
- Roles and permissions specific to this module: {{MATRIX}}

## Integrations (cross-module and external)
| Counterpart | Direction | Contract | Failure handling |
|---|---|---|---|
| {{MODULE/SYSTEM}} | in/out | {{API/event}} | {{POLICY}} |

## Threat Model (STRIDE)
| Threat | STRIDE | Asset | Mitigation |
|---|---|---|---|
| {{THREAT}} | S/T/R/I/D/E | {{ASSET}} | {{MITIGATION}} |

## Observability (Logging, Monitoring, Tracing, Alerts)
- Module logs/metrics/alerts: {{LIST}}

## Cost Estimate (module delta)
| Item | Monthly |
|---|---|
| {{ITEM}} | {{COST}} |

## Open Questions
- None
## Assumptions
- {{ASSUMPTION}}
