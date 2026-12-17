---
name: sdd-bugfix
description: "Defect flow. Use for a reported bug or a failing test that is a product defect: reproduce, link to the AC/REQ it violates (or raise a spec gap), write a failing test tagged with the AC id, fix via the right dev agent, run full tests, and log it in the CHANGELOG."
argument-hint: "<bug description or issue link>"
allowed-tools: Bash(python3 *) Bash(git *) Bash(npm *) Bash(npx *) Bash(pytest *) Bash(make *) Bash(.venv/*) Read Grep Glob Edit Agent AskUserQuestion
---

# /sdd-bugfix — defect to verified fix

`S="$HOME/.claude/sdd-kit/scripts"`. Does NOT reset gates unless a spec must change. Project-local dependencies only (`build.setup_command`; never global installs). Paths shown are the small layout; large projects: translate via the CONTRACT §2 path map.

## 1. Intake and reproduce
```bash
S="$HOME/.claude/sdd-kit/scripts"
python3 "$S/state.py" get phase        # remember RETURN_PHASE
python3 "$S/state.py" phase bugfix
python3 "$S/state.py" get gates.specs.status
for k in setup_command test_command lint_command typecheck_command; do python3 "$S/state.py" get build.$k; done
```
From `$ARGUMENTS` get expected vs actual, steps, environment, version. Missing info → AskUserQuestion (≤4, options, recommended first); never guess. Reproduce yourself (run tests/app) or `Agent(subagent_type:"sdd-explorer", prompt:"Locate code paths for the reported behaviour; read-only; return file:line list and likely cause. BUG: <text>   OUT: .sdd/bugfix-scan.md")`. Cannot reproduce → ask for more data.

## 2. Link to the spec
`python3 "$S/trace.py"` + grep `specs/` → the AC/REQ/NFR violated.
- Spec covers it, behaviour wrong → code defect, continue.
- Spec silent, ambiguous or wrong → **spec gap**: AskUserQuestion, then route to `/sdd-change` (do not fix first); return here after re-approval.

## 3. Failing test first, then fix
Delegate by Owner (backend→`sdd-backend-dev`, frontend→`sdd-frontend-dev`, data→`sdd-data-engineer`, devops→`sdd-devops`, test-only→`sdd-test-engineer`). Model: sonnet; **opus** if root cause unknown after one investigation or area is auth/payments/crypto/PII/permissions; haiku only for trivial text/config. Failed twice on sonnet → opus, then ask the user.
```
Agent(subagent_type:"sdd-backend-dev", isolation:"worktree", description:"bugfix <slug>",
  prompt:"Fix one defect with strict TDD: (1) write a test that fails for this bug, named/tagged with the AC id (e.g. test('AC-001-02 rejects empty title')), confirm it fails; (2) minimal fix; (3) run the full test, lint and typecheck commands; (4) commit on your worktree branch. Project-local dependencies only. Stay within files implied by the bug; anything else is a BLOCKER. Return CONTRACT §7 report; questions in QUESTIONS.
  BUG: <summary>   AC: AC-001-02   SUSPECTS: <file:line>
  SETUP CMD: <cmd>  TEST CMD: <cmd>   LINT: <cmd>   TYPES: <cmd>")
```
Several independent bugs → several Agent calls in ONE message (≤6).

## 4. Verify and merge
```bash
git merge --no-ff <bugfix-branch>        # into sdd/build (or the integration branch)
python3 "$S/scope_check.py" <TASK-###>     # if a task id applies; else review git diff --name-only
python3 "$S/ac_tests.py"                   # the AC must now have a test
```
Run the full test, lint, typecheck commands from state. Red → same agent once with output; second failure → `sdd-architect` (opus) diagnosis + opus retry; third → ask the user.

## 5. Record and finish
Append to `specs/CHANGELOG.md` under Fixed: date, summary, AC/REQ id, commit. New TEST case → define in test plan with `Verifies:` (new ID). Agent QUESTIONS → AskUserQuestion → `open-questions.md`.
```bash
python3 "$S/metrics.py" add bugfix count 1
python3 "$S/trace.py" --write
python3 "$S/state.py" phase <RETURN_PHASE>
python3 "$S/index.py"
```
Summary ≤10 lines (cause, AC, files, tests). Recommend `/compact`.
