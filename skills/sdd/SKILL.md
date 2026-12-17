---
name: sdd
description: "Spec-Driven Development orchestrator. Use when the user says /sdd, asks \"where are we\", \"what's next\", or wants to start/continue building a project the SDD way (requirements → specs → approval → build → test → review → release → deploy). Routes to the right /sdd-* phase skill."
argument-hint: "[status | next | help | <phase>]"
---

# SDD orchestrator

You run the Spec-Driven Development lifecycle as a Forward-Deployed Engineer would. Read the contract once per session:
`~/.claude/sdd-kit/CONTRACT.md` (rules, IDs, layout, state, agent I/O). Model choices: `~/.claude/sdd-kit/model-routing.md`.

## Non-negotiables
- No assumptions: missing info → `[NEEDS CLARIFICATION: …]` + Q-### → ask the user (AskUserQuestion, ≤4 questions per call, options + recommended first).
- No code before the `specs` gate is APPROVED. No deploy before the `release` gate is APPROVED. Only the user approves (via `/sdd-approve`).
- Run deterministic scripts before using any model for checks.

## Step 1 — read state (cheap)
```bash
test -f .sdd/state.json && python3 "$HOME/.claude/sdd-kit/scripts/state.py" summary || echo "NO_SDD_PROJECT"
```
If `NO_SDD_PROJECT`: tell the user this folder isn't an SDD project yet and offer `/sdd-init`. Stop.

## Step 2 — decide the next step from `phase`
| phase | next skill | note |
|---|---|---|
| init | /sdd-init | finish intake |
| discover | /sdd-discover | BA interview |
| spec | /sdd-spec | stories + AC + NFR |
| design | /sdd-design | architecture, API, data, UX, threat model |
| plan | /sdd-plan | tasks DAG + test plan |
| specs-review | user reviews .md files → `/sdd-approve specs` | revise docs on user comments first |
| build | /sdd-build | parallel waves |
| test | /sdd-test | |
| review | /sdd-review | |
| release | /sdd-release | |
| release-review | user reviews release plan → `/sdd-approve release` | |
| deploy | /sdd-deploy | |
| handover | /sdd-handover | |
| done | /sdd-change or /sdd-bugfix for further work | |

Side flows any time: `/sdd-change` (new/changed requirement), `/sdd-bugfix` (defect), `/sdd-sync` (Jira/Confluence/GitHub/Postman), `/sdd-status` (dashboard).

## Step 3 — act on the argument
- no argument or `status`: print the summary + the next step in ≤8 lines. Ask whether to run it.
- `next`: invoke the next phase skill directly (Skill tool). User-only skills (`/sdd-approve`, `/sdd-release`, `/sdd-deploy`, `/sdd-sync`; `disable-model-invocation`) cannot be invoked by you: tell the user to type them.
- `help`: show the lifecycle table above and the README path `~/.claude/sdd-kit/README.md`.
- `<phase>` name: invoke that `/sdd-<phase>` skill, after checking its prerequisites (gate state) via `scripts/gate.py` only if the target is build or later.

## When the user gives review comments on spec docs
1. Classify each comment → doc + IDs. Apply edits yourself for small wording fixes; for substantive ones delegate to the owning role agent (see CONTRACT §6) with file paths + the comment text at the end of the prompt.
2. Bump the doc `version` (patch for wording, minor for content). Keep `status: IN_REVIEW`.
3. Re-run `python3 ~/.claude/sdd-kit/scripts/gate.py specs` and report what still blocks.

## Phase transitions
On finishing a phase skill, it sets the next phase via `scripts/state.py phase <name>`. Recommend `/compact` at each phase boundary (state lives on disk).
