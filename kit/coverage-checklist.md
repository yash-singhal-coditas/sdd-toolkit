# Coverage checklist

Each item has a key. `scripts/coverage.py <area>` checks that a heading containing the item's **heading keyword(s)**
exists in the listed doc (small layout path / large layout path). An item may be marked not applicable only with a line
`N/A: <key> — <reason confirmed by user>` in the same doc; the reason must be confirmed (no `[UNCONFIRMED]`).

Format below: `key | heading keyword(s) (any of, case-insensitive) | small doc | large doc`

## discovery
- goal | Goal, Objective | 00-vision.md | 00-project/vision.md
- kpis | KPI, Success Metric | 00-vision.md | 00-project/vision.md
- personas | Persona, User | 00-vision.md | 00-project/vision.md
- stakeholders | Stakeholder | 00-vision.md | 00-project/vision.md
- scope | In Scope, Scope | 00-vision.md | 00-project/vision.md
- out_of_scope | Out of Scope | 00-vision.md | 00-project/vision.md
- constraints | Constraint | 00-vision.md | 00-project/vision.md
- budget_timeline | Timeline, Budget | 00-vision.md | 00-project/vision.md
- compliance | Compliance, Regulatory | 00-vision.md | 00-project/vision.md
- existing_systems | Existing System, Current State | 00-vision.md | 00-project/vision.md

## requirements
- functional | Functional Requirement | 01-requirements.md | modules/*/requirements.md
- performance | Performance | 01-requirements.md | 00-project/nfr.md
- scalability | Scalability | 01-requirements.md | 00-project/nfr.md
- availability | Availability, SLA | 01-requirements.md | 00-project/nfr.md
- security | Security | 01-requirements.md | 00-project/nfr.md
- privacy | Privacy, Data Protection | 01-requirements.md | 00-project/nfr.md
- accessibility | Accessibility | 01-requirements.md | 00-project/nfr.md
- i18n | Internationali, Localization, i18n | 01-requirements.md | 00-project/nfr.md
- compatibility | Browser, Device, Compatibility | 01-requirements.md | 00-project/nfr.md
- retention | Retention | 01-requirements.md | 00-project/nfr.md
- audit | Audit | 01-requirements.md | 00-project/nfr.md

## design
- c4 | Context, Container | 03-design.md | 00-project/architecture.md
- adr | Decision | 03-design.md | 00-project/architecture.md
- data_model | Data Model, Entities | 05-data.md | modules/*/data.md
- migrations | Migration | 05-data.md | modules/*/data.md
- api_contract | Endpoint, API Contract | 04-api.md | modules/*/api.md
- error_model | Error | 04-api.md | modules/*/api.md
- authn_authz | Authentication, Authorization | 03-design.md | 00-project/architecture.md
- integrations | Integration | 03-design.md | 00-project/architecture.md
- ux_flows | Flow | 06-ux.md | modules/*/ux.md
- ux_states | State | 06-ux.md | modules/*/ux.md
- threat_model | Threat Model, STRIDE | 03-design.md | 00-project/architecture.md
- observability | Observability, Logging, Monitoring | 03-design.md | 00-project/architecture.md
- cost | Cost | 03-design.md | 00-project/architecture.md

## plan
- task_dag | Task | 08-tasks.md | modules/*/tasks.md
- risks | Risk | risks.md | 00-project/risks.md
- dor_dod | Definition of Done | 07-test-plan.md | 00-project/architecture.md
- test_strategy | Strategy | 07-test-plan.md | modules/*/test-plan.md
- test_data | Test Data | 07-test-plan.md | modules/*/test-plan.md
- environments | Environment | 07-test-plan.md | modules/*/test-plan.md

## release
- ci | CI, Pipeline | 09-release.md | 00-project/release.md
- iac | Infrastructure | 09-release.md | 00-project/release.md
- envs | Environment | 09-release.md | 00-project/release.md
- secrets | Secret | 09-release.md | 00-project/release.md
- migration_rollback | Rollback | 09-release.md | 00-project/release.md
- release_notes | Release Notes | 09-release.md | 00-project/release.md
- versioning | Version | 09-release.md | 00-project/release.md
- monitoring | Monitoring, Alert | 09-release.md | 00-project/release.md
- runbook | Runbook, Troubleshoot | 10-runbook.md | 00-project/runbook.md

## Gate mapping
- `specs` gate checks areas: discovery, requirements, design, plan
- `release` gate checks area: release

## Non-doc checks (by phase skills, not coverage.py)
- build: TDD (test first), lint, format, type-check, config via env, no secrets in code (`git grep` patterns), feature flags if specified
- test: unit, integration, contract, e2e browser, a11y, perf smoke, dependency + SAST scan, AC coverage = 100% (`ac_tests.py`)
- review: spec conformance, code quality, security, performance, docs updated
- deploy: approval recorded, post-deploy smoke, rollback verified/documented, outcome logged in state + CHANGELOG
- handover: README, architecture summary, runbook, known limitations, next-backlog
