---
name: sdd-plan
description: "Create the task DAG, test plan and risk register, validate the plan with scripts, and prepare specs for user review. Use after /sdd-design (phase plan); ends with the specs gate dry-run and review instructions."
argument-hint: "[module-slug]"
allowed-tools: Bash(python3 *) Read Write Edit Glob Grep AskUserQuestion Agent
---

# /sdd-plan — tasks, test plan, risks, review readiness

Prereq: phase is `plan`. Contract: `~/.claude/sdd-kit/CONTRACT.md` (task fields in section 3). Outputs — small: `07-test-plan.md 08-tasks.md risks.md`; large: `modules/<slug>/{test-plan,tasks}.md`, `00-project/risks.md`. Paths shown are the small layout; large projects: translate via the CONTRACT §2 path map.

## 1. Delegate planning (ONE message; parallel per module for large)
```
Agent(subagent_type="sdd-planner", description="Plan <module>",
  prompt="Role: planner. Task: (1) TASK-### DAG covering every AC and relevant NFR, each with Implements/Depends on/Wave/Owner/Complexity/Files/Status=todo; tasks sharing a file never share a wave; infra tasks `Implements: infra`; include a task for project-local dependency setup (.venv / node_modules, never global; see build.setup_command in state). (2) test plan: strategy, environments, test data, Definition of Done, TEST-### per AC (Verifies, Type). (3) RISK-### register. Mark auth/payments/PII/crypto tasks Complexity: high. No assumptions: [NEEDS CLARIFICATION] + QUESTIONS. Never APPROVED.
  Read: <stories>, <design/api/data/ux docs>, <nfr>, .sdd/state.json
  Write: <tasks path>, <test-plan path>, <risks path>
  ID scope: <TASK-/TEST-/RISK- | TASK-<CODE>-/TEST-<CODE>->")
```
On QUESTIONS: P1 first, AskUserQuestion (<=4 per call, recommended first), record in `open-questions.md` (`Status: answered`, `Answer`, `Answered: <date>`), replace markers, re-delegate, loop until no P1 remain.

## 2. Script validation
```bash
S=~/.claude/sdd-kit/scripts
python3 "$S/tasks.py" waves      # no cycles; no same-file conflicts inside a wave
python3 "$S/trace.py" --write
python3 "$S/coverage.py" plan
```
On failure re-delegate to sdd-planner with the exact failing IDs/files at the END of the prompt; repeat.

## 3. Dry-run the gate, then qualitative audit
```bash
python3 "$S/gate.py" specs       # report only; never approve here
```
Resolve remaining non-script failures, then:
```
Agent(subagent_type="sdd-spec-auditor", model="haiku", description="Qualitative spec audit",
  prompt="Role: auditor. Task: scripts already passed; list vague NFRs, untestable AC, contradictions between docs, missing negative cases, ambiguous terms. Do not edit specs. Return CONTRACT section 7 report.
  Read: specs/INDEX.md and the docs it lists
  Write: .sdd/audit.md")
```
Fix findings (owning agent per CONTRACT section 6, or ask the user for decisions). Re-run `gate.py specs` until only the user's approval remains.

## 4. Finish
```bash
python3 "$S/frontmatter.py" set-status IN_REVIEW <all spec docs in scope>   # never APPROVED
python3 "$S/state.py" phase specs-review
python3 "$S/index.py"
```
Tell the user (<=10 lines): every file to review (paths from `specs/INDEX.md`), how to comment ("tell me changes in chat, or edit the files directly; I will apply them and re-run the checks; then run `/sdd-approve specs`"), counts (REQ/US/AC/TASK/TEST, waves), audit result, deferred questions. Recommend `/compact`.
