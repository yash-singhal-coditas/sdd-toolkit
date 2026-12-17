---
name: sdd-spec
description: "Write user stories and Gherkin acceptance criteria from the requirements. Use after /sdd-discover (phase spec) to produce epics, US and AC and verify REQ to US to AC traceability."
argument-hint: "[module-slug]"
allowed-tools: Bash(python3 *) Read Write Edit Glob Grep AskUserQuestion Agent
---

# /sdd-spec — stories and acceptance criteria

Prereq: `python3 ~/.claude/sdd-kit/scripts/state.py get phase` is `spec`. Read `.sdd/state.json`. Contract: `~/.claude/sdd-kit/CONTRACT.md` sections 3, 4, 10. Paths shown are the small layout; large projects: translate via the CONTRACT §2 path map.
Inputs: small `specs/01-requirements.md`; large `specs/modules/<slug>/requirements.md` + `specs/00-project/nfr.md`. Outputs: `specs/02-stories.md` or `specs/modules/<slug>/stories.md`.

## 1. Pre-check (script)
```bash
python3 ~/.claude/sdd-kit/scripts/check_markers.py specs
python3 ~/.claude/sdd-kit/scripts/frontmatter.py check
```
Open P1 markers in requirements: stop, send the user back to `/sdd-discover`.

## 2. Delegate stories (ONE message; one call per module for large, parallel)
```
Agent(subagent_type="sdd-product-owner", description="Write stories+AC <module>",
  prompt="Role: Product Owner. Task: group REQs into epics; write >=1 US per REQ with `- Traces:` (>=1 REQ/NFR) and `- Priority:` (MoSCoW); each US gets >=1 Gherkin AC (one behaviour per AC; include negative, edge, auth-failure, empty, limit cases). Cover each NFR by a US, or note it for tasks/tests. Headings define IDs (CONTRACT section 3). No assumptions: [NEEDS CLARIFICATION] + Q entries, returned as QUESTIONS. Never APPROVED.
  Read: <requirements path>, <specs/00-project/nfr.md>, <vision path>, specs/glossary.md
  Write: <stories path>
  ID scope: <US-/AC- | US-<CODE>-/AC-<CODE>->")
```

## 3. Question loop
On QUESTIONS: collect, P1 first, AskUserQuestion (<=4 per call, recommended first), record in `open-questions.md` (`Status: answered`, `Answer`, `Answered: <ISO date>`), replace markers, re-delegate affected docs. Loop until no P1 remain.

## 4. Verify (scripts)
```bash
S=~/.claude/sdd-kit/scripts
python3 "$S/trace.py"; python3 "$S/check_markers.py" specs; python3 "$S/frontmatter.py" check
```
Gaps (REQ without US, US without AC, undefined refs): re-delegate to sdd-product-owner with the failing IDs at the END of the prompt. Repeat until no REQ/US/AC-stage orphans (TASK/TEST orphans are expected until `/sdd-plan`).

## 5. Finish
`python3 "$S/frontmatter.py" set-status IN_REVIEW <stories docs>`; `python3 "$S/state.py" phase design`; `python3 "$S/index.py"`.
Print <=10 lines: epic/US/AC counts per module, deferred questions, next `/sdd-design`. Recommend `/compact`.
