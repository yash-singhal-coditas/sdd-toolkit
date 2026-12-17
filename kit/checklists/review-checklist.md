# Review checklist (spec conformance, code, tests, docs)

## Spec conformance
- [ ] Every AC in scope is implemented as written; no behaviour beyond the specs (gold-plating = finding)
- [ ] API matches 04-api.md (paths, schemas, status codes, error model, auth)
- [ ] Data model/migrations match 05-data.md; PII classification respected
- [ ] UI covers flows and all states (empty/loading/error/success) from 06-ux.md
- [ ] Decisions in ADRs followed; deviations raised as change requests
- [ ] Traceability intact (`trace.py` clean)

## Code quality
- [ ] Readable, small functions, clear naming; no dead code or commented-out code
- [ ] No duplication that should be shared; no premature abstraction
- [ ] Errors handled explicitly; no swallowed exceptions; meaningful messages
- [ ] Config via env; no hard-coded URLs, secrets or magic numbers
- [ ] Input validated at boundaries; output encoded
- [ ] Concurrency, idempotency and transaction boundaries considered
- [ ] Logging structured, no PII/secrets, correlation id present
- [ ] Dependencies justified, pinned, licence-compatible

## Tests
- [ ] Test-first evident; tests assert behaviour not implementation
- [ ] Each AC has a test with its ID; negative and edge cases covered
- [ ] No flaky waits/sleeps; deterministic data; tests independent
- [ ] Integration tests use real dependencies where practical

## Documentation
- [ ] README/run instructions current; env vars documented
- [ ] OpenAPI/API docs, runbook, CHANGELOG updated
- [ ] ADR added for any new significant decision

## Verdict
- Findings by severity: blocker / major / minor / nit — blockers must be fixed before the release gate.
