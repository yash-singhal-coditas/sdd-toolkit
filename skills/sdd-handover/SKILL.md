---
name: sdd-handover
description: "Handover phase. Use after deploy to verify the handover checklist and have the scribe write README, architecture summary, runbook completeness, known limitations and next-backlog from the specs, then close the project."
argument-hint: ""
allowed-tools: Bash(python3 *) Bash(git *) Read Grep Glob Edit Write Agent AskUserQuestion
---

# /sdd-handover — close out and document

`S="$HOME/.claude/sdd-kit/scripts"`. Checklist: `~/.claude/sdd-kit/checklists/handover-checklist.md` (every item is required). Paths shown are the small layout; large projects: translate via the CONTRACT §2 path map.

## 1. Preconditions (no model)
```bash
S="$HOME/.claude/sdd-kit/scripts"
python3 "$S/state.py" get phase                   # expect handover
python3 "$S/state.py" get deploy.last             # successful deploy recorded; else ask whether to hand over undeployed
python3 "$S/trace.py" --write && python3 "$S/ac_tests.py"
python3 "$S/tasks.py" waves                       # unbuilt tasks
python3 "$S/check_markers.py"
```

## 2. Write docs (ONE message, parallel; haiku scribe, no invention)
```
Agent(subagent_type:"sdd-scribe", description:"README + architecture summary",
  prompt:"Write/update README.md (what it is, quickstart incl. the project-local setup command (venv / npm ci), build/test/run commands from state build.* and the runbook, env vars by NAME only, layout, link to specs/INDEX.md) and docs/architecture-summary.md (C4 context/container condensed, key ADRs with links, data and API overview, integrations). Source ONLY from specs/, ADRs, package/config files and code. Anything not found -> [NEEDS CLARIFICATION: ...] and list in QUESTIONS. Return CONTRACT §7 report.
  SPECS: specs/INDEX.md specs/03-design.md specs/09-release.md   OUT: README.md docs/architecture-summary.md")
Agent(subagent_type:"sdd-scribe", description:"limitations + next backlog + runbook gaps",
  prompt:"Write docs/known-limitations.md (from specs/risks.md, accepted review findings in specs/reviews/*, out-of-scope items, open minor/nit findings) and docs/next-backlog.md (unbuilt or deferred stories, Should/Could priorities, deferred Q-###, deferred findings; each with US/AC id and priority). List sections the runbook (specs/10-runbook.md; large: 00-project/runbook.md) lacks vs the handover checklist as RUNBOOK GAPS in your report; do not invent content.
  SPECS: specs/02-stories.md specs/risks.md specs/reviews/ specs/open-questions.md   OUT: docs/known-limitations.md docs/next-backlog.md")
```
Runbook gaps: fill via `sdd-devops` (sonnet) from known facts only; unknown = AskUserQuestion.

## 3. Verify checklist
Walk every handover-checklist item: README, architecture summary, runbook completeness, known limitations, next backlog, ops checklist (alerts, owners/on-call, backups, rotation), access/secrets ownership, CHANGELOG links. Facts only the user has (owners, on-call, contacts) → AskUserQuestion (≤4, options, recommended first); record in `open-questions.md` and the docs.
```bash
python3 "$S/check_markers.py" README.md docs/ specs/10-runbook.md
python3 "$S/frontmatter.py" check
```
Unresolved markers: ask, or list in the summary; never leave them silent.

## 4. Finish
```bash
python3 "$S/metrics.py" add handover completed 1
python3 "$S/state.py" phase done
python3 "$S/index.py"
```
Append "Handover completed" to `specs/CHANGELOG.md`. Summary ≤10 lines (docs written, open items, next-backlog count). Mention `/sdd-change` and `/sdd-bugfix` for further work. Recommend `/compact`.
