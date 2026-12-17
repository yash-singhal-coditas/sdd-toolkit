---
id: {{MOD_SLUG}}/tasks
title: {{MODULE_NAME}} — Task Plan
status: DRAFT
version: 0.1.0
owner_role: planner
depends_on: [{{MOD_SLUG}}/stories, {{MOD_SLUG}}/design, {{MOD_SLUG}}/api, {{MOD_SLUG}}/data, {{MOD_SLUG}}/test-plan]
approved_by: null
approved_at: null
---
<!-- Guidance: small tasks, single owner, exact Files, no shared Files within a wave. Cross-module dependencies reference TASK-<OTHER_MOD>-### ids. Each TASK implements >=1 AC/NFR or `infra`. -->
# {{MODULE_NAME}} — Task Plan

## Tasks
### TASK-{{MOD}}-001: {{SHORT_TITLE}}
- Implements: AC-{{MOD}}-001-01, AC-{{MOD}}-001-02
- Depends on: none
- Wave: 1
- Owner: backend
- Complexity: low
- Files: {{FILE_LIST}}
- Status: todo

### TASK-{{MOD}}-002: {{DATA_OR_INFRA_TASK}}
- Implements: infra
- Depends on: TASK-{{MOD}}-001
- Wave: 2
- Owner: data
- Complexity: medium
- Files: {{migrations/0001_init.sql}}
- Status: todo

## Dependency Graph (DAG)
```mermaid
graph TD
  TASK-{{MOD}}-001 --> TASK-{{MOD}}-002
```

## Waves
| Wave | Tasks | Parallel | Gate to next wave |
|---|---|---|---|
| 1 | TASK-{{MOD}}-001 | yes | tests green, merged |
| 2 | TASK-{{MOD}}-002 | — | tests green, merged |

## Open Questions
- None
## Assumptions
- {{ASSUMPTION}}
