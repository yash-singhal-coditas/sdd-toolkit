---
name: sdd-review
description: "Review phase. Use after tests pass to run parallel spec-conformance, code-quality, security, performance and accessibility reviews, merge them into specs/reviews/review-<n>.md with severities, and loop fix tasks until no blocker/major remains."
argument-hint: "[--changed-only | <paths>]"
allowed-tools: Bash(python3 *) Bash(git *) Read Grep Glob Edit Write Agent AskUserQuestion
---

# /sdd-review — independent multi-angle review

`S="$HOME/.claude/sdd-kit/scripts"`. Checklists: `~/.claude/sdd-kit/checklists/` (review, security, performance, accessibility). Paths shown are the small layout; large projects: translate via the CONTRACT §2 path map.

## 1. Prepare (no model)
```bash
S="$HOME/.claude/sdd-kit/scripts"
python3 "$S/state.py" get phase            # expect review
python3 "$S/ac_tests.py" && python3 "$S/trace.py"
git diff --stat <base_branch>...sdd/build    # scope of change
```
Re-review rounds (`--changed-only`): only files from fix tasks (`git diff --name-only <last-review-commit>`).

## 2. Fan out in ONE message (all parallel, read-only)
```
Agent(subagent_type:"sdd-reviewer", model:"opus", description:"spec conformance + quality",
  prompt:"Review for (1) spec conformance: every AC/REQ/NFR implemented as written, nothing built that is not specified; (2) design conformance with ADRs; (3) code quality; (4) docs updated. Use ~/.claude/sdd-kit/checklists/review-checklist.md. Write findings as a table: ID | Severity(blocker|major|minor|nit) | AC/REQ | file:line | finding | fix. Do not edit code. Return CONTRACT §7 report.
  SPECS: specs/INDEX.md   DIFF: <git diff cmd or path list>   OUT: specs/reviews/.tmp-conformance.md")
Agent(subagent_type:"sdd-security-reviewer", description:"security review",
  prompt:"OWASP Top 10, authN/authZ, secrets (git grep patterns), input validation, dependency risk, threat-model coverage per ~/.claude/sdd-kit/checklists/security-checklist.md. Same findings table. Do not edit code.
  SPECS: specs/03-design.md   DIFF: <...>   OUT: specs/reviews/.tmp-security.md")
Agent(subagent_type:"sdd-perf-reviewer", description:"performance review",
  prompt:"N+1 queries, complexity, caching, bundle size, NFR numbers per ~/.claude/sdd-kit/checklists/performance-checklist.md. Same findings table. Do not edit code.
  NFRS: <ids>   DIFF: <...>   OUT: specs/reviews/.tmp-perf.md")
Agent(subagent_type:"sdd-e2e-tester", description:"accessibility review (UI only)",
  prompt:"Audit accessibility (axe via Playwright, keyboard, contrast, ARIA) against WCAG per the accessibility checklist and specs/06-ux.md. Chromium is preinstalled in cloud; never run `playwright install` there. Same findings table. Do not edit product code.
  SCREENS: <from ux doc>   OUT: specs/reviews/.tmp-a11y.md")
```
Omit the a11y agent when no UI.

## 3. Merge into `specs/reviews/review-<n>.md`
Combine the `.tmp-*.md` files (then delete them): summary, severity counts (blocker/major/minor/nit), per-dimension findings, decision. Use `sdd-scribe` (haiku) for the merge only if long.

## 4. Fix loop
Each blocker/major → fix task `TASK-###` in `specs/08-tasks.md` (large: module tasks.md): `Implements:` the violated AC/NFR, `Wave:` next wave number, Owner/Complexity/Files, Status `todo` (via `sdd-planner` or directly; never reuse IDs). Run `/sdd-build` for them (Skill tool), `/sdd-test --report-only` for the changed scope, then re-review changed scope only. Max 3 rounds, then AskUserQuestion (accept risk → `risks.md`, or continue).
Minor/nit: list in report; fix only if cheap or ask the user.
A finding that requires changing an APPROVED spec → AskUserQuestion, then `/sdd-change`. Agent QUESTIONS → AskUserQuestion (≤4, recommended first) → `open-questions.md`.

## 5. Finish
No blocker/major open (or user-accepted and logged):
```bash
python3 "$S/trace.py" --write
python3 "$S/metrics.py" add review blockers <n>   # and majors
python3 "$S/state.py" phase release
python3 "$S/index.py"
```
Summary ≤10 lines (severity counts, rounds, report path). Recommend `/compact`, then `/sdd-release`.
