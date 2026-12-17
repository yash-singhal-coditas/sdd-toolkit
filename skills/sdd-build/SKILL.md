---
name: sdd-build
description: "Build phase. Use to implement the approved task DAG wave by wave with parallel dev agents in git worktrees (TDD), merge, and verify. Also builds fix tasks from review/test. Requires the specs gate APPROVED."
argument-hint: "[wave N | TASK-### | --sequential]"
allowed-tools: Bash(python3 *) Bash(git *) Bash(npm *) Bash(npx *) Bash(pytest *) Bash(make *) Bash(.venv/*) Read Grep Glob Edit Agent AskUserQuestion
---

# /sdd-build — implement the approved specs

Contract: `~/.claude/sdd-kit/CONTRACT.md`. Routing: `~/.claude/sdd-kit/model-routing.md`. Shorthand: `S="$HOME/.claude/sdd-kit/scripts"`. Paths shown are the small layout; large projects: translate via the CONTRACT §2 path map.
Dependencies are ALWAYS project-local (.venv / node_modules). Never `pip install` outside a venv, never `npm i -g`, never brew/apt without asking.

## 1. Preconditions (scripts, no model)
```bash
S="$HOME/.claude/sdd-kit/scripts"
python3 "$S/state.py" get gates.specs.status      # must print APPROVED, else STOP: "Run /sdd-approve specs first."
python3 "$S/trace.py"                              # orphans -> stop, report
git rev-parse --is-inside-work-tree || git init   # ensure repo
git status --porcelain                            # must be empty; else ask user: commit / stash / abort
python3 "$S/state.py" get build.base_branch
git switch -c sdd/build || git switch sdd/build   # integration branch
python3 "$S/state.py" get build.setup_command       # null -> AskUserQuestion (venv / npm ci / uv), then state.py set build.setup_command '"cmd"'
python3 "$S/state.py" get build.test_command        # also lint/typecheck/e2e; null -> ask, then state.py set build.<key> '"cmd"'
```
Run `build.setup_command` ONCE before wave 1 (creates `.venv` / runs `npm ci`); ensure `.venv/` and `node_modules/` are in `.gitignore`. Windows (Git Bash): venv tools live in `.venv/Scripts/`; use the commands as stored in state. Any command still unknown = ask (no guessing). `python3 "$S/state.py" phase build` if not already.

## 2. Plan the wave
`python3 "$S/tasks.py" waves` → current wave (arg `wave N`, else `tasks.py next`; arg `TASK-###` = that task only). Skip `done` tasks.
Arg `--sequential`: one task at a time, no worktree fan-out (lower cost).

Per task pick **agent by Owner**: backend→`sdd-backend-dev`, frontend→`sdd-frontend-dev`, data→`sdd-data-engineer`, devops→`sdd-devops`, test→`sdd-test-engineer`.
Pick **model** by the runtime table (first match): auth/payments/crypto/PII/permissions/multi-module contracts, or `Complexity: high` → `opus`; mechanical rename/format/docs → `haiku`; else omit (agent default, sonnet).
Mark started: `python3 "$S/tasks.py" set-status TASK-### in_progress`.

## 3. Launch the wave — ONE message, all tasks in parallel (max 6 per message; batch larger waves)
Each call (static text first, dynamic data LAST):
```
Agent(
  subagent_type: "sdd-backend-dev",      # per Owner
  model: "opus",                         # only if routing says so
  isolation: "worktree",
  description: "TASK-003 <title>",
  prompt: "Implement exactly one task using TDD (failing test first, tests carry AC ids in names); config via env vars, no secrets in code, feature flags only if the spec says so. Stay inside the task's Files list; anything else is a BLOCKER. Use only project-local dependencies (run SETUP CMD in your worktree if deps are missing; never install globally). Commit on your worktree branch. Read ~/.claude/sdd-kit/CONTRACT.md §1,§3,§7 and the spec files named below; do not paste docs. Return the CONTRACT §7 report; questions go in QUESTIONS (you cannot ask the user).
  TASK: TASK-003
  SPEC FILES: specs/08-tasks.md, specs/02-stories.md, specs/04-api.md
  SETUP CMD: <build.setup_command>  TEST CMD: <build.test_command>  LINT: <build.lint_command>  TYPES: <build.typecheck_command>
  BASE BRANCH: sdd/build")
)
```
Never launch tasks from different waves together, nor two tasks that edit the same file.

## 4. After the wave — per finished task (deterministic first)
1. Agent QUESTIONS → AskUserQuestion (≤4, options, recommended first); record in `open-questions.md`. If the answer changes an APPROVED spec → stop that task, route to `/sdd-change`.
2. `python3 "$S/scope_check.py" TASK-###` on the task's branch; out-of-scope = failure.
3. `git switch sdd/build && git merge --no-ff <task-branch>`; conflicts = failure.
4. Run test, lint, typecheck commands from `state build.*`. Red = failure. Secret check (portable, no `-P`): `git grep -nIE 'AKIA[0-9A-Z]{16}|BEGIN [A-Z ]*PRIVATE KEY|ghp_[A-Za-z0-9]{36}|xox[baprs]-' -- . ':!*.lock'` must print nothing.
5. Success → `tasks.py set-status TASK-### done`. Failure → retry ladder.

### Retry ladder (per task)
1. First failure: re-launch the SAME agent role once with the failure output (last 60 lines) at the end of the prompt.
2. Second failure: `Agent(subagent_type:"sdd-architect", model:"opus")` for diagnosis (root cause + fix plan, file paths only; OUT `.sdd/escalations/TASK-###.md`), then retry the dev agent with `model:"opus"` and that path at the end of the prompt.
3. Third failure: `tasks.py set-status TASK-### blocked`, stop, AskUserQuestion (fix guidance / split task / change spec via /sdd-change / skip).

## 5. Loop and metrics
After each wave: `python3 "$S/state.py" set build.current_wave <N>`, commit the status edits on `sdd/build` (`git add specs .sdd && git commit -m "sdd: wave <N> done"`); next wave. Dev agents never edit task status (parallel worktrees would conflict) — only this skill runs `tasks.py set-status`. Track tasks done, retries, escalations:
`python3 "$S/metrics.py" add build tasks_done <n>` · `... retries <n>` · `... escalations <n>`; optionally `... cost_usd <n>` from `/cost`.

## 6. Finish
```bash
python3 "$S/tasks.py" waves                    # all done?
python3 "$S/trace.py" --write
git status --porcelain                        # clean
python3 "$S/state.py" phase test
python3 "$S/index.py"
```
Summary ≤10 lines: waves, tasks done/blocked, retries, escalations, open questions. Recommend `/compact`, then `/sdd-test`.
Only if the user asks for a deterministic workflow fan-out: mention optional `~/.claude/workflows/sdd-build-wave.js`.
