---
id: vision
title: Vision
status: DRAFT
version: 0.1.0
owner_role: ba
depends_on: []
approved_by: null
approved_at: null
---
<!-- Guidance: fill every section from the discovery interview. Never invent; if unknown, write a NEEDS CLARIFICATION marker (CONTRACT §1) + a Q-### in open-questions.md and ASK the user. Delete guidance comments before review. -->
# {{PROJECT_NAME}} — Vision

## Goals & Objectives
<!-- Business goal in 1-3 sentences, then measurable objectives. ASK: why now? what problem, for whom? -->
- Goal: {{BUSINESS_GOAL}}
- Objectives: {{OBJECTIVE_1}}; {{OBJECTIVE_2}}

## KPIs & Success Metrics
<!-- Baseline -> target -> measured how/when. ASK for baseline if unknown. -->
| KPI | Baseline | Target | Measured by | When |
|---|---|---|---|---|
| {{KPI}} | {{BASELINE}} | {{TARGET}} | {{SOURCE}} | {{DATE}} |

## Personas & Users
<!-- One row per user role. ASK: who uses it, how many, skill level, devices. -->
| Persona | Description | Goals | Volume | Devices |
|---|---|---|---|---|
| {{PERSONA}} | {{DESC}} | {{GOALS}} | {{COUNT}} | {{DEVICES}} |

## Stakeholders
| Name / Role | Interest | Influence | Approver of |
|---|---|---|---|
| {{NAME}} | {{INTEREST}} | {{H/M/L}} | {{specs / release / budget}} |

## In Scope
- {{CAPABILITY}}

## Out of Scope
<!-- Explicit exclusions confirmed by user; prevents scope creep. -->
- {{EXCLUDED_ITEM}} — reason: {{REASON}}

## Constraints
<!-- Technical, organisational, legal, tooling, staffing. -->
| Type | Constraint | Source |
|---|---|---|
| {{tech/org/legal}} | {{CONSTRAINT}} | {{WHO}} |

## Timeline & Budget
<!-- ASK for hard dates (launch, events, contracts) and budget ceiling incl. run costs. -->
- Milestones: {{MILESTONE}} — {{DATE}}
- Budget: {{BUDGET}} (build) / {{RUN_BUDGET}} (monthly run)

## Compliance & Regulatory
<!-- GDPR, PII, HIPAA, PCI, SOC2, local law, accessibility law. If none, state "N/A: compliance — <reason confirmed by user>". -->
- {{REGULATION}}: {{IMPACT}}

## Existing Systems & Current State
<!-- Systems to integrate/replace, data sources, current process. Brownfield facts read from code: tag (observed). -->
| System | Role | Owner | Integration need |
|---|---|---|---|
| {{SYSTEM}} | {{ROLE}} | {{OWNER}} | {{NEED}} |

## Module Map
<!-- Propose business-area modules; user confirms. Module code = 2-6 uppercase letters used in IDs. -->
| Module slug | Code | Scope | Owner | Depends on |
|---|---|---|---|---|
| {{module-slug}} | {{MOD}} | {{SCOPE}} | {{OWNER}} | {{MODULES}} |

## Open Questions
- None
## Assumptions
<!-- One per line: prefix with the UNCONFIRMED tag in square brackets (agent guess) or CONFIRMED tag + date (user confirmed). -->
- {{ASSUMPTION}}
