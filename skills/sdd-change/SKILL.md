---
name: sdd-change
description: "Change request flow. Use when a requirement is new or changed at any phase, or a review/test finding or agent question would alter an APPROVED spec. Runs impact analysis, updates specs, bumps versions, reopens the specs gate for re-approval, and rebuilds only affected tasks."
argument-hint: "<change description>"
allowed-tools: Bash(python3 *) Bash(git *) Read Grep Glob Edit Write Agent AskUserQuestion
---

# /sdd-change — controlled spec change

`S="$HOME/.claude/sdd-kit/scripts"`. Main thread only (interview). Remember the phase you came from. Paths shown are the small layout; large projects: translate via the CONTRACT §2 path map.

## 1. Capture
```bash
S="$HOME/.claude/sdd-kit/scripts"
python3 "$S/state.py" get phase        # save as RETURN_PHASE (if already change/bugfix, ask)
ls specs/changes                      # next CR-### number (never reuse); ignore error if absent
```
Source: `$ARGUMENTS`, or the finding/question that triggered this. Ask clarifying questions (AskUserQuestion, ≤4 per call, concrete options, recommended first): what changes, why, MoSCoW priority, deadline, effect on scope/budget, anything to remove. No assumptions; unclear → keep asking.

## 2. Impact analysis (scripts first)
```bash
python3 "$S/trace.py" --impact <ID,...>  # everything linked to the IDs named in the request
python3 "$S/state.py" get project.size
```
From `specs/traceability.md` (generated) list affected REQ/NFR/US/AC/TASK/TEST and docs (requirements, stories, design, api, data, ux, test-plan, tasks, release/runbook), plus built code (`git grep` AC ids / task Files). If design, data model, API or security is touched:
`Agent(subagent_type:"sdd-architect", model:"opus", prompt:"Assess design impact of the change: ADRs/components/API/data/threat-model sections to change, risks, effort. Write only the impact note. Return CONTRACT §7 report. FILES: specs/03-design.md specs/04-api.md specs/05-data.md  OUT: specs/changes/CR-###-impact.md  CHANGE: <CR text>")`.
Classify: **minor** (clarification/extension, same scope) or **major** (scope change, epics added/removed, NFR shifts).

## 3. Show impact summary and get OK
Print affected IDs by type, docs, already `done` tasks that must be rebuilt, effort/cost estimate, version bumps. AskUserQuestion: Proceed (recommended) / Revise request / Cancel. Nothing is edited before OK.

## 4. Apply (after OK)
Specs gate not yet APPROVED (phase before `specs-review`): just update the docs via the owning agents (step 2 below), re-run the checks of step 7, and return to RETURN_PHASE — no gate reset, no CR file needed beyond a CHANGELOG line.
1. `python3 "$S/state.py" phase change`.
2. Update specs through owning agents, in parallel when independent (paths + CR text at END of prompt): requirements/stories → `sdd-product-owner`; design/api/data → `sdd-architect`; ux → `sdd-ux-designer`; tasks/test-plan → `sdd-planner`. New IDs only; removed items become `(REMOVED)` headings (never renumber).
3. Bump versions and set affected docs IN_REVIEW: `python3 "$S/frontmatter.py" bump <minor|major> <paths>` then `python3 "$S/frontmatter.py" set-status IN_REVIEW <paths>`.
4. Reset gate: `python3 "$S/state.py" set gates.specs.status '"PENDING"'`, and set `approved_by`/`approved_at` to null. Never set APPROVED.
5. Write `specs/changes/CR-###.md`: request, reason, requester, impact summary, affected IDs, version bumps, tasks to rebuild, return phase. Append a CHANGELOG entry referencing CR-###.
6. Tasks needing rework: `tasks.py set-status TASK-### todo`; unaffected stay `done`.
7. Verify: `python3 "$S/trace.py" --write && python3 "$S/check_markers.py" && python3 "$S/frontmatter.py" check && python3 "$S/gate.py" specs` (report; fix mechanical issues). Agent QUESTIONS → AskUserQuestion → `open-questions.md`.

## 5. Finish
```bash
python3 "$S/state.py" phase specs-review
python3 "$S/index.py"
python3 "$S/metrics.py" add change count 1
```
Tell the user which docs to review and to run **`/sdd-approve specs`** (only the user approves). After re-approval resume at RETURN_PHASE: `/sdd-build` rebuilds only `todo` tasks; test/review run on affected scope. Summary ≤10 lines; recommend `/compact`.
