---
id: test-plan
title: Test Plan
status: DRAFT
version: 0.1.0
owner_role: qa
depends_on: [stories, design, api]
approved_by: null
approved_at: null
---
<!-- Guidance: every AC needs >=1 TEST; every TEST verifies >=1 AC/NFR. Tests carry the AC/TEST ID in name or tag. Tools below are defaults; confirm vs stack ADR. -->
# Test Plan

## Strategy
Test pyramid: many unit, fewer integration/contract, few e2e. Test-first (TDD). AC coverage target 100% (`ac_tests.py`).
| Type | Share | Tooling (confirm in stack ADR) | Runs in |
|---|---|---|---|
| unit | ~70% | {{stack runner}} | every commit |
| integration | ~15% | {{runner + real DB container}} | every commit |
| contract | ~5% | {{OpenAPI validator / Pact}} | every commit |
| e2e (browser) | ~8% | Playwright | PR + nightly |
| a11y | in e2e | axe (@axe-core/playwright) | PR |
| performance smoke | few | k6 or autocannon | nightly / pre-release |
| security | scans | dependency audit + SAST ({{tool}}) | every PR |

## Environments
| Env | Purpose | Data | Deployed by |
|---|---|---|---|
| local | dev | seed | dev |
| ci | automated tests | ephemeral | pipeline |
| staging | e2e/perf/UAT | masked copy or synthetic | pipeline |

## Test Data
- Synthetic only; no production PII. Seed: {{SCRIPT}}. Factories/fixtures: {{LOCATION}}. Reset between tests: {{METHOD}}.

## Test Cases
### TEST-001: {{WHAT_IS_VERIFIED}}
- Verifies: AC-001-01
- Type: unit
- Location: {{tests/path}} (fill after build)

### TEST-002: {{E2E_SCENARIO}}
- Verifies: AC-001-02
- Type: e2e
- Location: {{tests/e2e/path}}

### TEST-003: {{NFR_CHECK}}
- Verifies: NFR-001
- Type: perf
- Location: {{tests/perf/path}}

## Non-Functional Testing
- Performance: smoke thresholds {{p95, error rate}} · Security: dependency audit (no high/critical), SAST, secrets scan · Accessibility: zero axe serious/critical.

## Definition of Ready / Definition of Done
<!-- Full lists: ~/.claude/sdd-kit/checklists/dor-dod.md. Tailor here. -->
- DoR (task): spec linked, AC clear, deps done, files listed.
- DoD (task): tests written first and green, lint/typecheck clean, scope check passes, docs updated.
- DoD (story): all AC tests pass, review done, a11y/security checks clean.
- DoD (release): see 09-release.md and release-checklist.

## Defect Management
- Severity levels {{S1-S4}} · Exit criteria: no open S1/S2.

## Open Questions
- None
## Assumptions
- {{ASSUMPTION}}
