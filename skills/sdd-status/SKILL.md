---
name: sdd-status
description: "Show a cheap SDD project dashboard (phase, gates, task progress, open questions, traceability gaps). Use when the user asks for status, progress, \"where are we\" or runs /sdd-status; script-only, no agents."
allowed-tools: Bash(python3 *) Read
context: fork
model: haiku
---

# /sdd-status — dashboard (scripts only: no agents, no edits)

```bash
S="$HOME/.claude/sdd-kit/scripts"
test -f .sdd/state.json || { echo "NO_SDD_PROJECT"; exit 0; }
python3 "$S/state.py" summary
python3 "$S/gate.py" specs 2>&1 | tail -25
python3 "$S/gate.py" release 2>&1 | tail -15
python3 "$S/tasks.py" waves 2>&1 | tail -25
python3 "$S/trace.py" 2>&1 | tail -20
python3 "$S/check_markers.py" specs 2>&1 | tail -15
```
`NO_SDD_PROJECT`: say so, offer `/sdd-init`.

Print a dashboard of <=25 lines:
1. Header: project, size, phase, stack decided (yes/no).
2. Gates: specs / release status (approved by/at) and number of failing checks each (report mode only; never fix or approve).
3. Build progress: tasks done / in_progress / blocked / todo; current wave of total waves.
4. Open questions: open and deferred counts; docs containing `[NEEDS CLARIFICATION` or `[UNCONFIRMED]`.
5. Traceability gaps: REQ without US, US without AC, AC without TASK/TEST, undefined refs (top 5 IDs).
6. Next step, one line: init -> /sdd-init, discover, spec, design, plan, specs-review -> `/sdd-approve specs`, build, test, review, release, release-review -> `/sdd-approve release`, deploy, handover.
Gaps normal for the current phase (e.g. no TASKs before plan) are labelled "expected", not problems.
