---
id: {{MOD_SLUG}}/data
title: {{MODULE_NAME}} — Data Model
status: DRAFT
version: 0.1.0
owner_role: data
depends_on: [{{MOD_SLUG}}/design, {{MOD_SLUG}}/requirements]
approved_by: null
approved_at: null
---
<!-- Guidance: module owns its tables; no cross-module joins (use API/events). Classify PII. ASK about volumes and retention. -->
# {{MODULE_NAME}} — Data Model

## Entities
| Entity | Purpose | Key attributes | PII? | Source REQ |
|---|---|---|---|---|
| {{ENTITY}} | {{PURPOSE}} | id, {{ATTR}}: {{type}} | yes/no | REQ-{{MOD}}-001 |

## Entity Relationship Diagram
```mermaid
erDiagram
  {{ENTITY_A}} ||--o{ {{ENTITY_B}} : has
```

## Constraints & Indexes
| Table | Index / constraint | Columns | Reason |
|---|---|---|---|
| {{TABLE}} | unique/btree | {{COLS}} | {{WHY}} |

## Migrations
| # | Change | Reversible | Backfill |
|---|---|---|---|
| 0001 | initial schema | yes | none |
- Existing-data migration (brownfield): {{MAPPING, validation, cutover}}

## PII Classification
| Field | Class | Encryption | Masked in logs |
|---|---|---|---|
| {{FIELD}} | {{CLASS}} | {{HOW}} | yes |

## Data Retention & Deletion
| Data | Retention | After expiry |
|---|---|---|
| {{DATA}} | {{PERIOD}} | {{delete/anonymise/archive}} |

## Open Questions
- None
## Assumptions
- {{ASSUMPTION}}
