---
name: sdd-deploy
description: "Deploy phase. Use only after the release gate is APPROVED to deploy to a chosen environment (staging before prod), run post-deploy smoke tests, offer rollback on failure, and record the outcome."
argument-hint: "[environment]"
disable-model-invocation: true
allowed-tools: Bash(python3 *) Bash(git *) Bash(gh *) Bash(docker *) Bash(kubectl *) Bash(helm *) Bash(terraform *) Bash(curl *) Bash(npx playwright *) Read Grep Edit Agent AskUserQuestion
---

# /sdd-deploy — controlled deployment

`S="$HOME/.claude/sdd-kit/scripts"`. The deploy-guard hook also blocks deploy commands unless the release gate is APPROVED. Paths shown are the small layout; large projects: translate via the CONTRACT §2 path map.

## 1. Preconditions
```bash
S="$HOME/.claude/sdd-kit/scripts"
python3 "$S/state.py" get gates.release.status     # must be APPROVED, else STOP: "Run /sdd-approve release first."
python3 "$S/state.py" get gates.release.version
python3 "$S/state.py" get deploy.environments
git status --porcelain                            # must be clean; HEAD must match the approved version/tag
```
Read deploy commands, smoke checks and rollback steps from `specs/09-release.md` + `specs/10-runbook.md` (large: `00-project/`). Missing → stop, route to `/sdd-release`; never invent commands. Required CLIs missing → tell the user; never install globally without asking.

## 2. Choose environment (AskUserQuestion)
Options = `state.deploy.environments` (or `$ARGUMENTS`); recommend staging first. Order staging → prod; skip staging only if the user explicitly says so. Prod needs a successful staging run recorded in `deploy.last` (or explicit user override, noted).

## 3. Show and confirm
Print the exact commands (from the runbook, environment substituted), migrations, rollback command, and what is affected. AskUserQuestion "Run these now?" (Run / Dry-run only / Cancel; recommend Dry-run first when supported). Never proceed without a Run answer in this session.

## 4. Execute
Run commands one at a time; stop on first non-zero exit and show the output tail. Run migrations before rollout if the runbook says so.

## 5. Post-deploy smoke
Run the runbook's smoke checks (HTTP health/endpoint via `curl`, key journeys via Playwright; Chromium is preinstalled in cloud, never run `playwright install` there). Optional: `Agent(subagent_type:"sdd-e2e-tester", prompt:"Run only the post-deploy smoke journeys listed in the runbook against the BASE URL; report pass/fail; do not edit product code. BASE URL: <url>")`.

## 6. On failure
No auto-rollback. Show failing checks, AskUserQuestion: Rollback per runbook (recommended) / Investigate / Leave as is. If rollback: run the runbook rollback commands, re-run smoke. Raise a defect via `/sdd-bugfix`.

## 7. Record and finish
```bash
python3 "$S/state.py" set deploy.last '{"env":"<env>","version":"<v>","at":"<ISO>","result":"success|rolled_back|failed","smoke":"pass|fail"}'
python3 "$S/metrics.py" add deploy result <success|failed>
```
Append a dated entry (env, version, result, rollback) to `specs/CHANGELOG.md` (`sdd-scribe` haiku or directly).
If another environment remains (e.g. prod after staging), ask whether to continue; else:
```bash
python3 "$S/state.py" phase handover
python3 "$S/index.py"
```
Summary ≤10 lines. Recommend `/compact`, then `/sdd-handover`.
