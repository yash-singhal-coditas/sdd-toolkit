---
id: ADR-{{NNN}}
title: {{DECISION_TITLE}}
status: DRAFT
version: 0.1.0
owner_role: architect
depends_on: [design]
approved_by: null
approved_at: null
---
<!-- Guidance: file name decisions/ADR-{{NNN}}-{{slug}}.md. MADR style. Offer >=2 real options with trade-offs; the user decides (never pick silently). Stack/hosting/DB/auth each need an ADR. -->
# ADR-{{NNN}}: {{DECISION_TITLE}}

## Context
{{FORCES, REQ/NFR IDs driving this, constraints}}

## Decision Drivers
- {{DRIVER}} (e.g. NFR-001 latency, team skills, budget)

## Considered Options
1. {{OPTION_A}}
2. {{OPTION_B}}
3. {{OPTION_C}}

## Options Analysis
| Option | Pros | Cons | Cost / risk |
|---|---|---|---|
| {{OPTION_A}} | {{PROS}} | {{CONS}} | {{COST}} |

## Decision
Chosen: **{{OPTION}}** — because {{REASON}}. Confirmed by {{USER}} on {{YYYY-MM-DD}}.

## Consequences
- Positive: {{GOOD}}
- Negative / trade-offs: {{BAD}}
- Follow-ups: {{TASKS/ADRs}}

## Open Questions
- None
## Assumptions
- {{ASSUMPTION}}
