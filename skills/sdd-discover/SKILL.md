---
name: sdd-discover
description: "Run requirements discovery as a BA interview. Use after /sdd-init (phase discover) to capture vision, scope, personas, constraints and draft requirements (REQ/NFR) with the user; accepts source documents (discovery-call transcripts, notes) and loops until no P1 questions remain."
argument-hint: "[source docs: .docx .pdf .txt .md ...] [module-slug]"
allowed-tools: Bash(python3 *) Bash(pandoc *) Bash(pdftotext *) Read Write Edit Glob Grep AskUserQuestion Agent
---

# /sdd-discover — BA interview and requirements draft

Prereq: `python3 ~/.claude/sdd-kit/scripts/state.py get phase` is `discover` (else tell the user, stop). Read `.sdd/state.json` (size/modules). Paths shown are the small layout; large projects: translate via the CONTRACT §2 path map.
Question bank: `~/.claude/sdd-kit/checklists/discovery-question-bank.md` (options + P1/P2/P3). Coverage: `~/.claude/sdd-kit/coverage-checklist.md`.
Vision doc: small `specs/00-vision.md`; large `specs/00-project/vision.md`. No GNU-only shell flags (Windows Git Bash).

## 0. Source documents (arguments that are file paths)
Skip if `specs/sources/<name>.facts.md` already exists. Else convert to `specs/sources/<name>.txt`: .txt/.md copy; .docx `pandoc -t plain` if available else python `zipfile` + strip tags of `word/document.xml`; .pdf `pdftotext -layout` if available. Then (one call per source, ONE message):
```
Agent(subagent_type="sdd-ba-analyst", description="Extract facts from <name>",
  prompt="Role: BA. Task: extract every fact to specs/sources/<name>.facts.md, each with citation [src: <file> @ <timestamp/section>]. List ambiguities, contradictions and likely transcription errors as Q-### (2-4 options each, P1/P2/P3), in a Questions section; never silently correct. Return them as QUESTIONS.
  Read: specs/sources/<name>.txt
  Write: specs/sources/<name>.facts.md")
```
For every `specs/sources/*.facts.md` (new, or produced by /sdd-init) copy its Questions not yet logged into `open-questions.md` as Q-### entries (CONTRACT §4 format, renumbered to the next free Q id; keep the `[src: …]` citation and priority). Source facts are evidence, not truth: confirm key facts with the user in ONE batch (goal, scope, users, constraints) before copying into docs.

## 1. Interview loop (main thread)
1. Read the vision doc, `open-questions.md`, glossary, facts files, (brownfield) `specs/sources/codebase-scan.md`.
2. Ask order: source-derived Q-### (P1 first), then bank questions. Skip bank questions already answered by cited facts or docs. Max 4 per AskUserQuestion call, concrete options, recommended first, "Not sure -> log as question" allowed.
   Brownfield: for each `(observed)` fact, confirm and ask the intent/why.
3. Write answers into the vision doc under headings the checklist expects: Goals, KPIs/Success Metrics, Personas/Users, Stakeholders, Scope, Out of Scope, Constraints, Timeline/Budget, Compliance/Regulatory, Existing Systems. Not applicable -> `N/A: <key> — <reason confirmed by user>`. Keep citations from sources.
4. Unsure answers -> `[NEEDS CLARIFICATION: ...]` + Q entry (open).
5. Repeat until all discovery P1 questions are answered or explicitly deferred by the user.
```bash
python3 ~/.claude/sdd-kit/scripts/coverage.py discovery
```
Fix gaps by asking, not guessing.

## 2. Draft requirements (delegate)
Small: one agent. Large: one per module plus one for project NFRs, all in ONE message.
```
Agent(subagent_type="sdd-ba-analyst", description="Draft requirements",
  prompt="Role: BA. Task: draft functional requirements (REQ), then NFR with numeric targets (performance, scalability, availability/SLA, security, privacy, accessibility, i18n, compatibility, retention, audit). Follow CONTRACT sections 3, 4, 10; cite sources where facts come from files. No assumptions: [NEEDS CLARIFICATION] + Q entries, returned as QUESTIONS. Never set APPROVED.
  Read: <vision path>, <specs/sources/*.facts.md>, specs/open-questions.md, specs/glossary.md [, specs/sources/codebase-scan.md]
  Write: <specs/01-requirements.md | specs/modules/<slug>/requirements.md | specs/00-project/nfr.md>
  ID scope: <REQ- | REQ-<CODE>- | NFR->")
```

## 3. Question loop (whenever an agent returns QUESTIONS)
1. Collect Q entries, P1 first (P1 blocks scope/design; P2 affects detail; P3 nice to know).
2. AskUserQuestion, <=4 per call, recommended first.
3. In `open-questions.md`: `Status: answered`, `Answer: <text>`, `Answered: <today ISO>`. Replace matching `[NEEDS CLARIFICATION: ...]` markers in docs with the answer (or add `[CONFIRMED <date>]` assumptions).
4. If answers change content, re-delegate that doc to sdd-ba-analyst with answered Q ids LAST in the prompt. Loop until no P1 remain.

## 4. Finish
```bash
S=~/.claude/sdd-kit/scripts
python3 "$S/coverage.py" discovery; python3 "$S/coverage.py" requirements
python3 "$S/check_markers.py" specs; python3 "$S/frontmatter.py" check
```
Fix failures or ask. When clean (deferred Qs only if the user said so): `python3 "$S/frontmatter.py" set-status IN_REVIEW <vision, requirements, nfr docs>` (never APPROVED), `python3 "$S/state.py" phase spec`, `python3 "$S/index.py"`.
Print <=10 lines: docs written, REQ/NFR counts, deferred questions, next `/sdd-spec`. Recommend `/compact`.
