# Release checklist

## Pre-deploy
- [ ] Specs gate APPROVED; release gate checks pass (`gate.py release`); user approval recorded in `/sdd-approve release`
- [ ] All tests green on release candidate (unit, integration, contract, e2e, a11y, perf smoke); AC coverage 100%
- [ ] Dependency audit + SAST: no high/critical; secrets scan clean
- [ ] Version bumped (SemVer), CHANGELOG and release notes written, git tag prepared
- [ ] Config/secrets present in target environment; feature flags set
- [ ] DB migrations reviewed, run on staging with production-like data; backup/snapshot taken
- [ ] Rollback plan written and rehearsed on staging; owner and trigger criteria agreed
- [ ] Monitoring, dashboards and alerts live; on-call informed; change window confirmed
- [ ] Stakeholders/users notified if downtime or behaviour change

## Deploy
- [ ] Deploy via pipeline (not by hand) with recorded artifact version and sha
- [ ] Migrations applied in planned order; deployment strategy followed (rolling/blue-green/canary)
- [ ] Watch error rate, latency, saturation during rollout

## Post-deploy smoke
- [ ] Health endpoint OK; login + one critical journey per module pass
- [ ] Key metrics within baseline for 15–30 min; no new alerts
- [ ] Integrations verified (outbound/inbound)

## Rollback (if triggered)
- [ ] Trigger met -> redeploy previous version -> revert/forward-fix DB -> re-run smoke -> notify -> open post-incident review

## Close-out
- [ ] Outcome logged in `.sdd/state.json` (`deploy.last`) and CHANGELOG; release notes published
- [ ] Known issues recorded; handover checklist started
