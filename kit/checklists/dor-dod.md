# Definition of Ready / Definition of Done

## DoR — Task (before a dev agent starts)
- [ ] Specs gate APPROVED; TASK has Implements, Depends on, Wave, Owner, Complexity, Files, Status
- [ ] All `Depends on` tasks are `done` and merged
- [ ] Linked AC are unambiguous Gherkin; no `[NEEDS CLARIFICATION` in referenced docs
- [ ] API/data/UX docs for the task exist and are APPROVED
- [ ] Stack ADR decided; build commands set in `.sdd/state.json`
- [ ] Files list does not overlap with other tasks in the same wave

## DoR — Story
- [ ] Traces to >=1 REQ/NFR; Priority set; >=1 AC incl. a negative case
- [ ] Open questions for the story answered

## DoD — Task
- [ ] Tests written first, then green; test names carry AC/TEST IDs
- [ ] Lint, format, typecheck pass
- [ ] Only files in the task's `Files` changed (`scope_check.py`)
- [ ] No secrets in code; config via env; no PII in logs
- [ ] Docs/comments updated where behaviour is non-obvious
- [ ] `Status` set to `done` via `tasks.py`

## DoD — Story
- [ ] All AC have passing tests (unit/integration/e2e as planned)
- [ ] a11y check clean (axe) for UI stories; error/empty/loading states implemented
- [ ] Reviewed: spec conformance + code quality
- [ ] Security-relevant stories passed security review

## DoD — Release
- [ ] `ac_tests.py` = 100%; all suites green on staging
- [ ] Dependency audit and SAST: no high/critical open
- [ ] Perf smoke within NFR thresholds; a11y clean
- [ ] Migrations + rollback tested; runbook and release notes done
- [ ] CHANGELOG + version updated; release gate APPROVED by the user
- [ ] Post-deploy smoke defined; monitoring/alerts live
