---
id: {{MOD_SLUG}}/test-plan
title: {{MODULE_NAME}} — Test Plan
status: DRAFT
version: 0.1.0
owner_role: qa
depends_on: [{{MOD_SLUG}}/stories, {{MOD_SLUG}}/design, {{MOD_SLUG}}/api]
approved_by: null
approved_at: null
---
<!-- Guidance: every AC needs >=1 TEST; every TEST verifies >=1 AC/NFR; tests carry AC/TEST ID in name or tag. Tools: confirm vs stack ADR. -->
# {{MODULE_NAME}} — Test Plan

## Strategy
Pyramid: unit (~70%) > integration (~15%) > contract (~5%) > e2e (~8%). TDD. AC coverage 100%.
| Type | Tooling | Runs in |
|---|---|---|
| unit / integration | {{stack runner, real DB container}} | every commit |
| contract | {{OpenAPI validator / Pact}} (incl. cross-module consumers) | every commit |
| e2e | Playwright | PR + nightly |
| a11y | axe (@axe-core/playwright) | PR |
| perf smoke | k6 or autocannon | nightly / pre-release |
| security | dependency audit + SAST ({{tool}}) | every PR |

## Environments
| Env | Purpose | Data |
|---|---|---|
| local / ci / staging | dev / automated / e2e+perf | synthetic |

## Test Data
- Synthetic only; seed: {{SCRIPT}}; factories: {{LOCATION}}; reset: {{METHOD}}.

## Test Cases
### TEST-{{MOD}}-001: {{WHAT_IS_VERIFIED}}
- Verifies: AC-{{MOD}}-001-01
- Type: unit
- Location: {{tests/path}} (fill after build)

### TEST-{{MOD}}-002: {{E2E_SCENARIO}}
- Verifies: AC-{{MOD}}-001-02
- Type: e2e
- Location: {{tests/e2e/path}}

## Definition of Ready / Definition of Done
- Inherits project DoR/DoD (00-project/architecture.md); module additions: {{NONE or list}}

## Open Questions
- None
## Assumptions
- {{ASSUMPTION}}
