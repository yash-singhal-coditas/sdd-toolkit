---
id: tasks
title: Task Plan
status: DRAFT
version: 0.1.0
owner_role: planner
depends_on: [stories, design, api, data, test-plan]
approved_by: null
approved_at: null
---
<!-- Guidance: tasks are small (<= ~half day), single owner, list exact Files. Waves = longest dependency depth; tasks in a wave are independent and parallelisable (no shared Files). Each TASK implements >=1 AC/NFR or `infra`. Include test-first work inside the task. -->
# Task Plan

## Tasks
### TASK-001: {{SHORT_TITLE}}
- Implements: AC-001-01, AC-001-02
- Depends on: none
- Wave: 1
- Owner: backend
- Complexity: low
- Files: {{src/api/todos.ts, src/api/todos.test.ts}}
- Status: todo

### TASK-002: {{INFRA_OR_SCAFFOLD}}
- Implements: infra
- Depends on: none
- Wave: 1
- Owner: devops
- Complexity: medium
- Files: {{Dockerfile, .github/workflows/ci.yml}}
- Status: todo

## Dependency Graph (DAG)
```mermaid
graph TD
  TASK-001 --> TASK-003
  TASK-002 --> TASK-003
```

## Waves
| Wave | Tasks | Can run in parallel | Gate to next wave |
|---|---|---|---|
| 1 | TASK-001, TASK-002 | yes | tests green, merged |
| 2 | TASK-003 | — | tests green, merged |

## Estimates & Milestones
| Milestone | Waves | Target date |
|---|---|---|
| {{MILESTONE}} | 1-2 | {{DATE}} |

## Open Questions
- None
## Assumptions
- {{ASSUMPTION}}
