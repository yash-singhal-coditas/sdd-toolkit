---
id: release
title: Release & Deployment Plan
status: DRAFT
version: 0.1.0
owner_role: devops
depends_on: [architecture, nfr]
approved_by: null
approved_at: null
---
<!-- Guidance: nothing here is executed until the release gate is APPROVED. ASK: hosting/cloud, CI system, environments, secret store, deploy strategy, change windows. -->
# Release & Deployment Plan (project-wide)

## CI/Pipeline
| Stage | Steps | Fails build on |
|---|---|---|
| validate | lint, format, typecheck | any error |
| test | unit, integration, contract | any failure |
| security | dependency audit, SAST, secrets scan | high/critical |
| build | {{artifact/image}}, tag with version + sha | error |
| e2e | Playwright + axe on staging | failure |
| deploy | {{strategy}} (manual approval for prod) | smoke fail |

## Infrastructure (IaC)
- Tool: {{Terraform/Pulumi/CDK/none}} · Provider/hosting: {{HOSTING}} · State storage: {{LOCATION}}
| Resource | Purpose | Env-specific sizing |
|---|---|---|
| {{RESOURCE}} | {{PURPOSE}} | {{DEV/STG/PROD}} |

## Environments
| Env | URL | Branch/trigger | Approval | Data |
|---|---|---|---|---|
| dev | {{URL}} | PR/main | none | synthetic |
| staging | {{URL}} | main | none | masked/synthetic |
| prod | {{URL}} | tag | required | real |

## Secrets & Configuration
- Store: {{vault/cloud secret manager/CI secrets}} · Config via env vars only · Rotation: {{POLICY}}
| Name | Used by | Environments | Owner | Rotation |
|---|---|---|---|---|
| {{SECRET_NAME}} | {{SERVICE}} | all | {{OWNER}} | {{90d}} |

## Deployment Strategy
- {{rolling | blue-green | canary}} · Feature flags: {{yes/no}} · Change window: {{WINDOW}}

## Migration & Rollback Plan
1. Pre-deploy: backup/snapshot, migration dry-run on staging.
2. Migrations: backward-compatible (expand/contract); {{ORDER vs app deploy}}.
3. Rollback trigger: {{criteria e.g. error rate > X% for Y min}}.
4. Rollback steps: redeploy previous version `{{CMD}}`; DB: {{down-migration | forward-fix}}.
5. Rollback verified in staging: {{date/yes-no}}.

## Versioning
- SemVer `MAJOR.MINOR.PATCH`; git tag `v{{X.Y.Z}}`; image tag = version + sha; changelog = CHANGELOG.md.

## Release Notes
<!-- Draft per release (scribe fills). Audience: {{users/ops}}. -->
### v{{X.Y.Z}} — {{DATE}}
- Added: {{ITEM}} · Changed: {{ITEM}} · Fixed: {{ITEM}} · Known issues: {{ITEM}} · Upgrade notes: {{ITEM}}

## Monitoring & Alerts
| Signal | Threshold | Severity | Notify | Runbook section |
|---|---|---|---|---|
| error rate | > {{X}}% 5 min | page | {{CHANNEL}} | 00-project/runbook.md#{{anchor}} |
| latency p95 | > {{X}} ms | ticket | {{CHANNEL}} | |
| uptime check | fail 2x | page | {{CHANNEL}} | |

## Module Rollout Order
<!-- Which modules ship when; cross-module contract/migration ordering. -->
| Order | Module | Depends on | Flag |
|---|---|---|---|
| 1 | {{MOD}} | none | {{FLAG}} |

## Post-Deploy Smoke Tests
- {{health endpoint, login, one critical journey}} — pass criteria {{CRITERIA}}

## Go-Live Checklist
- See `~/.claude/sdd-kit/checklists/release-checklist.md`; approvals: {{WHO}}.

## Open Questions
- None
## Assumptions
- {{ASSUMPTION}}
