---
name: sdd-design
description: "Produce architecture, API, data model, UX and threat model, and decide the tech stack with the user. Use after /sdd-spec (phase design); runs architect (opus) and UX designer in parallel and records the stack ADR, build commands and local setup command."
argument-hint: "[module-slug]"
allowed-tools: Bash(python3 *) Read Write Edit Glob Grep AskUserQuestion Agent
---

# /sdd-design — architecture, API, data, UX

Prereq: phase is `design`. Contract: `~/.claude/sdd-kit/CONTRACT.md`. Stack profiles: `~/.claude/sdd-kit/stacks/<stack>.md`. Paths shown are the small layout; large projects: translate via the CONTRACT §2 path map.
Docs — small: `03-design.md 04-api.md 05-data.md 06-ux.md decisions/`; large: `00-project/architecture.md ux-system.md`, `modules/<slug>/{design,api,data,ux}.md`.

## 1. Pre-check
```bash
python3 ~/.claude/sdd-kit/scripts/trace.py; python3 ~/.claude/sdd-kit/scripts/check_markers.py specs
python3 ~/.claude/sdd-kit/scripts/state.py get stack
```

## 2. Stack decision FIRST (if `stack.decided` is false)
```
Agent(subagent_type="sdd-architect", model="opus", description="Stack options",
  prompt="Role: architect. Task: propose 2-3 stack options (language/framework, datastore, hosting, CI) fitting NFRs, team, hosting constraints. Per option: fit, risks, cost, ops burden; mark one recommended. Draft ADR-001 as DRAFT/Proposed (do not decide). Return options as QUESTIONS with short labels. Do not ask the user.
  Read: <vision>, <requirements/nfr>, .sdd/state.json, ~/.claude/sdd-kit/stacks/
  Write: specs/decisions/ADR-001-stack.md (large: specs/00-project/decisions/)")
```
Present options via AskUserQuestion (recommended first). The user decides; update the ADR (Decision, Consequences, date). Read `~/.claude/sdd-kit/stacks/<stack>.md` (if present), propose build commands AND a project-local `setup_command` (e.g. `python -m venv .venv` + `.venv/bin/pip install -r requirements.txt` (Windows `.venv\Scripts\pip`), or `npm ci`; never global installs, CONTRACT rule 8). Confirm all with the user, then:
```bash
S=~/.claude/sdd-kit/scripts
python3 "$S/state.py" set stack '{"decided":true,"adr":"ADR-001","summary":"<one line>"}'
python3 "$S/state.py" set build.test_command '"<cmd>"'     # also lint_command, typecheck_command, e2e_command
python3 "$S/state.py" set build.setup_command '"<local-only cmd>"'
```
Ensure `.gitignore` has `.venv/` and `node_modules/`.

## 3. Delegate design (ONE message, parallel)
```
Agent(subagent_type="sdd-architect", model="opus", description="Architecture+API+data",
  prompt="Role: architect. Task: C4 context/container (mermaid), components, authN/authZ, integrations, observability, cost, STRIDE threat model, ADRs for significant decisions, API contract (endpoints, error model, versioning), data model + ERD, migrations, retention, PII classification. Per module for large; cross-module contracts in architecture.md. No assumptions: [NEEDS CLARIFICATION] + QUESTIONS. Never APPROVED.
  Read: <stories>, <requirements>, <nfr>, stack ADR
  Write: <03-design,04-api,05-data | architecture + modules/*/design,api,data>
  ID scope: ADR-")
Agent(subagent_type="sdd-ux-designer", description="UX flows and states",
  prompt="Role: UX. Task: flows per US, screens with empty/loading/error/success states, accessibility (level from NFR), i18n, ux-system (large). Reference US/AC IDs. No assumptions; return QUESTIONS.
  Read: <stories>, <vision personas>, <nfr>
  Write: <06-ux.md | 00-project/ux-system.md + modules/*/ux.md>")
```
Large: one architect call per module when big (parallel). No UI: confirm with the user, record `N/A: ux_flows — <reason>`, skip UX agent.

## 4. Question loop
Collect QUESTIONS, P1 first; AskUserQuestion (<=4 per call, recommended first); record in `open-questions.md` (`Status: answered`, `Answer`, `Answered: <ISO date>`); replace markers; re-delegate affected docs; loop until no P1 remain.

## 5. Finish
```bash
python3 "$S/coverage.py" design; python3 "$S/check_markers.py" specs; python3 "$S/frontmatter.py" check
```
Fix gaps (re-delegate with failing keys last). Then `frontmatter.py set-status IN_REVIEW <design docs>`, `python3 "$S/state.py" phase plan`, `python3 "$S/index.py"`.
Print <=10 lines: stack, setup command, docs, ADR count, deferred Qs, next `/sdd-plan`. Recommend `/compact`.
