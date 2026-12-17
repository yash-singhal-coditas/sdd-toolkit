---
id: stories
title: Stories & Acceptance Criteria
status: DRAFT
version: 0.1.0
owner_role: po
depends_on: [requirements]
approved_by: null
approved_at: null
---
<!-- Guidance: every REQ must be traced by >=1 US; every US needs >=1 AC; one behaviour per AC; include negative/edge cases (validation, auth failure, empty, limits). MoSCoW priority. -->
# Stories & Acceptance Criteria

## Epics
| Epic | Goal | Stories |
|---|---|---|
| {{EPIC}} | {{GOAL}} | US-001 |

## Stories
### US-001: {{SHORT_TITLE}}
As a {{PERSONA}}, I want {{CAPABILITY}} so that {{BENEFIT}}.
- Traces: REQ-001, NFR-001
- Priority: Must

#### AC-001-01: {{HAPPY_PATH}}
```gherkin
Given {{PRECONDITION}}
When {{ACTION}}
Then {{OBSERVABLE_RESULT}}
```

#### AC-001-02: {{NEGATIVE_OR_EDGE_CASE}}
```gherkin
Given {{PRECONDITION}}
When {{INVALID_ACTION}}
Then {{ERROR_BEHAVIOUR}}
```

## Priority Summary (MoSCoW)
| Must | Should | Could | Won't (this release) |
|---|---|---|---|
| US-001 | | | |

## Open Questions
- None
## Assumptions
- {{ASSUMPTION}}
