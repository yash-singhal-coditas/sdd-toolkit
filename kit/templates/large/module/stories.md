---
id: {{MOD_SLUG}}/stories
title: {{MODULE_NAME}} — Stories & Acceptance Criteria
status: DRAFT
version: 0.1.0
owner_role: po
depends_on: [{{MOD_SLUG}}/requirements]
approved_by: null
approved_at: null
---
<!-- Guidance: every REQ traced by >=1 US; every US >=1 AC; one behaviour per AC; include negative/edge cases. MoSCoW. -->
# {{MODULE_NAME}} — Stories & Acceptance Criteria

## Epics
| Epic | Goal | Stories |
|---|---|---|
| {{EPIC}} | {{GOAL}} | US-{{MOD}}-001 |

## Stories
### US-{{MOD}}-001: {{SHORT_TITLE}}
As a {{PERSONA}}, I want {{CAPABILITY}} so that {{BENEFIT}}.
- Traces: REQ-{{MOD}}-001, NFR-001
- Priority: Must

#### AC-{{MOD}}-001-01: {{HAPPY_PATH}}
```gherkin
Given {{PRECONDITION}}
When {{ACTION}}
Then {{OBSERVABLE_RESULT}}
```

#### AC-{{MOD}}-001-02: {{NEGATIVE_OR_EDGE_CASE}}
```gherkin
Given {{PRECONDITION}}
When {{INVALID_ACTION}}
Then {{ERROR_BEHAVIOUR}}
```

## Priority Summary (MoSCoW)
| Must | Should | Could | Won't |
|---|---|---|---|
| US-{{MOD}}-001 | | | |

## Open Questions
- None
## Assumptions
- {{ASSUMPTION}}
