---
id: runbook
title: Operations Runbook
status: DRAFT
version: 0.1.0
owner_role: devops
depends_on: [release, architecture]
approved_by: null
approved_at: null
---
<!-- Guidance: written for an on-call engineer who did not build the system. Commands must be copy-pasteable. ASK: who is on call, escalation, SLAs, support hours. -->
# Operations Runbook

## Service Overview
- Purpose: {{PURPOSE}} · Architecture: see 00-project/architecture.md · Dependencies: {{LIST}} · Criticality: {{TIER}}

## Ownership & Escalation
| Level | Who | Contact | When |
|---|---|---|---|
| L1 | {{ON_CALL}} | {{CHANNEL}} | first response {{SLA}} |
| L2 | {{ENGINEER}} | {{CONTACT}} | unresolved {{N}} min |
| L3 | {{VENDOR/ARCHITECT}} | {{CONTACT}} | |

## Routine Operations
| Task | Command / steps | Frequency |
|---|---|---|
| deploy | {{CMD}} | per release |
| scale | {{CMD}} | on demand |
| rotate secrets | {{STEPS}} | {{PERIOD}} |
| backup / restore test | {{STEPS}} | {{PERIOD}} |

## Alerts & Response
| Alert | Meaning | First action | Escalate if |
|---|---|---|---|
| {{ALERT}} | {{MEANING}} | {{ACTION}} | {{CONDITION}} |

## Troubleshooting
### {{SYMPTOM}}
- Check: {{LOGS/QUERY/DASHBOARD}} · Likely cause: {{CAUSE}} · Fix: {{STEPS}}

## Rollback Steps
1. {{STEP}} (mirror of 00-project/release.md Migration & Rollback)
2. Verify: {{SMOKE}}

## Incident Management
- Severity levels, comms channel, status page, post-incident review within {{N}} days.

## Logs, Dashboards & Access
- Logs: {{LOCATION/QUERY}} · Dashboards: {{URL}} · Access request: {{PROCESS}}

## Disaster Recovery
- RPO/RTO: {{X}}/{{Y}} · Procedure: {{STEPS}} · Last drill: {{DATE}}

## Open Questions
- None
## Assumptions
- {{ASSUMPTION}}
