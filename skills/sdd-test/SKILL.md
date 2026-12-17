---
name: sdd-test
description: "Test phase. Use after build to run all suites, verify 100% acceptance-criteria test coverage, and fan out unit/integration/contract gap-filling, Playwright e2e, accessibility, performance smoke and dependency audit; writes specs/reviews/test-report-<n>.md."
argument-hint: "[--no-e2e | --report-only]"
allowed-tools: Bash(python3 *) Bash(git *) Bash(npm *) Bash(npx *) Bash(pytest *) Bash(make *) Bash(.venv/*) Read Grep Glob Edit Write Agent AskUserQuestion
---

# /sdd-test — verify the build against the specs

`S="$HOME/.claude/sdd-kit/scripts"`. Contract/routing: `~/.claude/sdd-kit/CONTRACT.md`, `model-routing.md`. Test plan: `specs/07-test-plan.md` (large: `modules/*/test-plan.md`). Paths shown are the small layout; large projects: translate via the CONTRACT §2 path map.
Project-local tools only: use the `.venv` / `node_modules` tools (`npx`, `.venv` python); never install globally.

## 1. Deterministic baseline (no model)
```bash
S="$HOME/.claude/sdd-kit/scripts"
python3 "$S/state.py" get phase                        # expect test
python3 "$S/state.py" get build.setup_command          # run it if .venv / node_modules are missing
for k in test_command lint_command typecheck_command e2e_command; do python3 "$S/state.py" get build.$k; done   # run each non-null
python3 "$S/ac_tests.py"                               # AC coverage; list ACs without a test
python3 "$S/trace.py"
```
Unknown command → AskUserQuestion, then `state.py set build.<key> '"cmd"'`. Keep failing output in files; do not paste logs into prompts.

## 2. Fan out in ONE message (independent, parallel)
`--report-only` (re-test after review fixes): skip this fan-out; run section 3 on the changed scope only. Skip e2e/a11y if the project has no UI or `--no-e2e`.
```
Agent(subagent_type:"sdd-test-engineer", isolation:"worktree", description:"fill unit/integration/contract gaps",
  prompt:"Write missing unit, integration and contract tests so every AC has >=1 test named/tagged with its AC id. Follow TEST cases in specs/07-test-plan.md. Do not change production code; a bug found goes in BLOCKERS with the AC id. Project-local dependencies only. Commit on your branch. Return CONTRACT §7 report.
  AC GAPS: <ids from ac_tests.py>   SETUP CMD: <build.setup_command>   TEST CMD: <build.test_command>   OUT: specs/reviews/.tmp-tests.md")
Agent(subagent_type:"sdd-e2e-tester", isolation:"worktree", description:"Playwright e2e per UI AC + a11y (axe)",
  prompt:"Write Playwright e2e tests, one per UI acceptance criterion (id in test name), screenshots on failure, plus axe accessibility checks per screen per ~/.claude/sdd-kit/checklists/accessibility-checklist.md. If Chromium is available (cloud containers) NEVER run `playwright install`; otherwise only `PLAYWRIGHT_BROWSERS_PATH=0 npx playwright install chromium` (project-local) and only if BROWSERS says approved. Return CONTRACT §7 report.
  AC (UI): <ids>   E2E CMD: <build.e2e_command or none>   BASE URL: <from test plan>   BROWSERS: <available | approved | not approved>   OUT: specs/reviews/.tmp-e2e.md")
Agent(subagent_type:"sdd-perf-reviewer", description:"perf smoke per test plan",
  prompt:"Run the performance smoke defined in the test plan against the NFR numbers; report measured vs target. Do not edit production code. Return CONTRACT §7 report.
  NFRs: <NFR ids>   PLAN: specs/07-test-plan.md   OUT: specs/reviews/.tmp-perf.md")
```
Dependency audit (main thread, in parallel, project-local): `npm audit --omit=dev`; Python `.venv` audit tool (`pip-audit` only if in the venv — if missing, AskUserQuestion to add it to the venv, never global); `cargo audit` / `govulncheck ./...` if already present. SAST: run a project-local scanner if the stack pack or CI defines one (e.g. `semgrep` inside `.venv`, `eslint-plugin-security` via `npx`); none → record "SAST not run" (security review in /sdd-review still covers it). Note skipped tools in the report. On a laptop without browsers, ask once (AskUserQuestion) before any project-local browser install.

## 3. Merge, run, report
Merge each worktree branch into `sdd/build` (conflicts → back to that agent once). Re-run all suites + `ac_tests.py` (must be 100% AC coverage) + e2e command.
Write `specs/reviews/test-report-<n>.md` (n = next number) from the `.tmp-*.md` agent reports (then delete them): suite table (pass/fail/skipped), AC coverage %, a11y violations, perf vs NFR, audit findings by severity, flaky tests, gaps/N-A with reason.

## 4. Fix loop
Product-bug failures follow the `/sdd-bugfix` flow internally (link to AC, failing test exists, dev agent by Owner, model per runtime table), re-run. Max 2 attempts on sonnet, then `sdd-architect` (opus) diagnosis + opus retry, then ask the user. Missing/ambiguous requirement → AskUserQuestion; if it changes an APPROVED spec → `/sdd-change`.
Agent QUESTIONS → AskUserQuestion (≤4, options, recommended first) → `open-questions.md`.

## 5. Finish
All green + AC coverage 100% + no high/critical audit findings (or user-accepted risk logged in `risks.md`):
```bash
python3 "$S/metrics.py" add test ac_coverage_pct <n>
python3 "$S/state.py" phase review
python3 "$S/index.py"
```
Summary ≤10 lines (suites, coverage, a11y/perf/audit, report path). Recommend `/compact`, then `/sdd-review`.
