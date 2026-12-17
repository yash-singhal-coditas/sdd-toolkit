---
id: data
title: Data Model
status: DRAFT
version: 0.1.0
owner_role: data
depends_on: [design, requirements]
approved_by: null
approved_at: null
---
<!-- Guidance: entities derive from REQ/US. Classify every attribute holding personal data. ASK about volumes, retention law, existing data to migrate. -->
# Data Model

## Entities
| Entity | Purpose | Key attributes | PII? | Source REQ |
|---|---|---|---|---|
| {{ENTITY}} | {{PURPOSE}} | id, {{ATTR}}: {{type}}, created_at | yes/no | REQ-001 |

## Entity Relationship Diagram
```mermaid
erDiagram
  USER ||--o{ {{ENTITY}} : owns
  {{ENTITY}} { uuid id PK
    string {{attr}}
    timestamp created_at }
```

## Constraints & Indexes
| Table | Constraint / Index | Columns | Reason (query/AC) |
|---|---|---|---|
| {{TABLE}} | unique / btree | {{COLS}} | {{WHY}} |

## Migrations
<!-- Tool chosen in stack ADR. Each migration reversible or has a documented forward-fix. -->
- Tool: {{TOOL}} · Naming: `NNNN_<desc>`
| # | Change | Reversible | Data backfill |
|---|---|---|---|
| 0001 | initial schema | yes | none |
- Existing-data migration (brownfield): {{SOURCE -> TARGET, mapping, validation, cutover}}

## PII Classification
| Field | Class (public/internal/confidential/PII/sensitive) | Encryption | Masking in logs |
|---|---|---|---|
| {{FIELD}} | {{CLASS}} | {{at rest/field-level}} | {{yes}} |

## Data Retention & Deletion
| Data | Retention | After expiry | Legal basis |
|---|---|---|---|
| {{DATA}} | {{PERIOD}} | delete/anonymise/archive | {{BASIS}} |

## Backup & Recovery
- Backups: {{frequency}} · RPO {{X}} · RTO {{Y}} · Restore tested: {{when}}

## Seed & Reference Data
- {{LIST}}

## Open Questions
- None
## Assumptions
- {{ASSUMPTION}}
