# Plan: SDD (Spec-Driven Development) toolkit for Claude Code: an "FDE in a box"

## Context
You want every project to follow strict Spec-Driven Development, the way a Forward-Deployed Engineer works: discovery → specs (.md) → your review and approval → build → test → review → release → deploy → hand-over. Claude plays every role (BA, PO, Architect, UX, FE/BE Dev, Data, QA unit/integration/browser, Reviewer, Security, DevOps/SRE, Tech Writer).

Hard rules:
- **No assumptions.** Claude asks you instead of guessing.
- **Nothing is built until you approve the specs.** Nothing is deployed until you approve the release.
- **Multiple models, Opus at most.** Haiku, Sonnet and Opus are routed per task, and that includes the work that comes up at runtime.
- **Fast.** Independent work runs in parallel.
- **Cheap.** Prompt caching, small contexts and scripts instead of model calls, without lowering quality.
- **Nothing missed.** A coverage checklist (section 8) is enforced by the gates.

Decisions from your answers:
- Install **user-level** in `~/.claude` so it works in any project.
- **Stack-agnostic.** The stack is asked per project and recorded as an ADR.
- Markdown in the repo is the source of truth. Jira/Confluence, GitHub (PRs and Actions) and Postman are optional syncs, chosen per project.
- **Gates** are at the specs and at the deploy. Build, test and review run on their own in between.

Platform facts were checked against the current Claude Code docs, not taken from memory:
- Skill frontmatter supports `model`, `effort`, `context: fork`, `agent`, `allowed-tools`, `disable-model-invocation`, `hooks` and `${CLAUDE_SKILL_DIR}`.
- Agent frontmatter supports `model`, `effort`, `tools`, `disallowedTools`, `isolation: worktree`, `maxTurns`, `skills`, `memory`, `background` and `experimental.cacheTtl`.
- Subagents **cannot** use AskUserQuestion. All interviews therefore run in the main thread.
- PreToolUse hooks block a tool call with exit code 2.

This container is wiped after the session. The source therefore lives in `/home/user/sdd-toolkit/`, and `install.sh` copies it into `~/.claude/`. It runs here for testing and on your laptop for real use. I can also push it to a GitHub repo you name.

## 0. Additions requested during build
- **Isolated dependencies, never global.** Python always uses a project `.venv`; Node uses local `node_modules` and `npx`. Never `npm i -g`, `pip --user` or `sudo pip`. Enforced three ways:
  - rule 8 in the contract;
  - instructions in the dev agents;
  - a new `isolation-guard.sh` hook that blocks global installs.
- **Source documents as input.** `/sdd-discover <transcript.docx|pdf|txt>`:
  - converts the file to text and stores it in `specs/sources/`;
  - the BA agent extracts facts with citations;
  - every garbled word, contradiction or undecided item becomes a Q-### for you; nothing is silently corrected.
- **Windows support.** Your path `C:\Training session\Assesment 2` is on Windows. Hooks run in Git Bash, with a Python launcher fallback (`python3`, then `python`, then `py -3`), a jq-free settings merge, `install.ps1`, and Windows path normalisation in the hooks.
- **Test case.** The `Dabba_discovery_call.docx` transcript is the end-to-end test input. The shared kit installs to `~/.claude/sdd-kit/` rather than `skills/_shared`, so it is not mistaken for a skill.

## 1. Toolkit layout
```
sdd-toolkit/
  skills/
    sdd/            /sdd            orchestrator: reads .sdd/state.json, shows phase, next step, routes
    sdd-init/       /sdd-init       intake, greenfield/brownfield, sizing (small vs modular), integrations, env inventory
    sdd-discover/   /sdd-discover   BA interview (main thread, AskUserQuestion), stakeholders, goals, constraints, compliance
    sdd-spec/       /sdd-spec       PO: epics, stories, Gherkin AC, NFRs, priorities (MoSCoW), out-of-scope
    sdd-design/     /sdd-design     Architect + UX + Data: architecture (C4), ADRs, data model, API contract (OpenAPI),
                                    UX flows/wireframes (text/mermaid), threat model (STRIDE), observability, cost estimate
    sdd-plan/       /sdd-plan       tasks with deps & parallel groups, test plan, DoR/DoD, risk register, milestones
    sdd-approve/    /sdd-approve    runs gate scripts and audit, then flips status to APPROVED (only on your command)
    sdd-build/      /sdd-build      runs the task DAG: parallel waves of FE/BE/Data dev agents in git worktrees, TDD, merge
    sdd-test/       /sdd-test       unit, integration, contract, e2e (Playwright), a11y, perf smoke; AC coverage report
    sdd-review/     /sdd-review     parallel fan-out: spec-conformance, code quality, security, performance, a11y
    sdd-release/    /sdd-release    CI/CD, IaC, env/secrets plan, migrations, release notes, rollback, runbook → deploy gate
    sdd-deploy/     /sdd-deploy     runs only after release is APPROVED; post-deploy smoke tests; records the outcome
    sdd-change/     /sdd-change     change request: impact analysis → spec update → version bump → re-approval
    sdd-bugfix/     /sdd-bugfix     defect: reproduce → failing test → fix → trace back to its AC
    sdd-sync/       /sdd-sync       jira | confluence | github | postman (only approved artifacts)
    sdd-status/     /sdd-status     dashboard: phase, open questions, traceability gaps, gate results
    sdd-handover/   /sdd-handover   README, runbook, architecture summary, known limits, ops checklist
    _shared/        templates/ checklists/ model-routing.md coverage-checklist.md stacks/ scripts/
  agents/           17 subagents (section 2)
  hooks/            gate-guard.sh  deploy-guard.sh  session-context.sh  subagent-stop-check.sh
  install.sh  uninstall.sh  README.md  IMPROVEMENTS.md  tests/ (fixtures + script/hook tests)
```
- Heavy skills (`sdd-review`, `sdd-status`, the audit inside `sdd-approve`) use `context: fork` with a cheap agent. Their output stays out of your main context.
- Interview skills (`sdd-discover`, `sdd-init`, `sdd-change`) stay in the main thread so they can ask you questions.
- Each SKILL.md is kept to about 150 lines or fewer. Templates and checklists are loaded only for the phase that needs them.

## 2. Agents, models and effort (never above Opus)
| Agent | Model / effort | Role | Parallel / isolation |
|---|---|---|---|
| sdd-architect | opus / high | architecture, ADRs, data and API design, threat model, escalations | — |
| sdd-reviewer | opus / high | spec-conformance and design review, final sign-off | — |
| sdd-ba-analyst | sonnet / medium | interview notes → requirements; finds gaps and contradictions → questions | — |
| sdd-product-owner | sonnet / medium | stories, Gherkin AC, NFRs, prioritisation | — |
| sdd-ux-designer | sonnet / medium | user flows, screen specs, a11y requirements | parallel with architect |
| sdd-planner | sonnet / medium | task DAG, parallel groups, estimates, test plan | — |
| sdd-backend-dev | sonnet / medium | one task, TDD, stays in the task's scope | worktree, parallel |
| sdd-frontend-dev | sonnet / medium | one task, TDD, stays in the task's scope | worktree, parallel |
| sdd-data-engineer | sonnet / medium | schema, migrations, seed data, ETL | worktree, parallel |
| sdd-test-engineer | sonnet / medium | unit, integration and contract tests from AC | parallel |
| sdd-e2e-tester | sonnet / medium | Playwright browser tests, screenshots per AC | parallel |
| sdd-security-reviewer | sonnet / high | OWASP, secrets, dependencies, authN/authZ | parallel review |
| sdd-perf-reviewer | sonnet / medium | N+1 queries, complexity, bundle size, load smoke | parallel review |
| sdd-devops | sonnet / medium | Docker, GitHub Actions, IaC, deploy and rollback scripts | — |
| sdd-explorer | haiku / low | read-only scan of an existing codebase; short summary | parallel |
| sdd-spec-auditor | haiku / low | lints specs: markers, IDs, sections, traceability | — |
| sdd-scribe | haiku / low | changelog, release notes, sync payloads (Jira/Confluence/Postman) | parallel |

**Runtime routing.** This covers tasks that come up while the build is running. `model-routing.md` holds a decision table that the orchestrator applies through the Agent `model` parameter:

| Kind of task | Model |
|---|---|
| Mechanical work: rename, format, docs, lookups | haiku |
| Normal feature code or tests | sonnet |
| Cross-module design, unclear bug, security-critical code, or a task flagged `complexity: high` by the planner | opus |
| A task that has failed twice on Sonnet | escalated once to opus |

Every agent has `maxTurns`, a minimal `tools` list, and `Agent` removed from its tools. Only the orchestrator fans out, which prevents runaway nesting.

## 3. Speed: parallel execution design
- **Spec phase.** UX designer and architect drafts run in parallel. Security threat-modelling runs in parallel with API and data design.
- **Plan.** The planner outputs `tasks.md` with `depends_on` and `wave:` numbers. `sdd-build` runs each wave as concurrent dev agents (`isolation: worktree`), then merges and runs tests before the next wave starts. Conflicts go back to the owning agent.
- **Test and review.** Test types and review dimensions are fanned out in parallel, one agent each, and their results are combined into one report.
- **Large projects.** Modules are built in parallel streams.
- **Optional Workflow scripts.** I'll ship saved workflow scripts in `~/.claude/workflows/` (`sdd-build-wave`, `sdd-review-all`) for deterministic fan-out. They only run when you ask for them, because they use more tokens.
- Settings tune `CLAUDE_CODE_MAX_CONCURRENT_SUBAGENTS`. Defaults stay sensible.

## 4. "No assumptions": enforcement
- Agents never guess. They write `[NEEDS CLARIFICATION: …]` markers and add the question to `open-questions.md`.
- The main thread batches open questions into AskUserQuestion rounds of at most 4.
- Every doc has `Open Questions` and `Assumptions (unconfirmed)` sections. The gate fails while any marker or unconfirmed assumption remains.
- Stable IDs link the work end to end: `REQ → US → AC → TASK → TEST`. `traceability.md` is generated by a script. The gate fails on orphans, on an AC without a test, or on a task without an AC.
- Brownfield projects: facts read from the code are marked `observed`. Intent is always confirmed with you.

## 5. Project spec layout (chosen in `/sdd-init` after asking you)
Sizing questions cover: number of business areas, user roles, integrations, team size, expected lifetime. I propose small or modular and you confirm.

**Small project:**
```
specs/ INDEX.md 00-vision.md 01-requirements.md 02-stories.md 03-design.md 04-api.md 05-data.md
       06-ux.md 07-test-plan.md 08-tasks.md 09-release.md 10-runbook.md
       decisions/ADR-NNN-*.md open-questions.md glossary.md risks.md traceability.md CHANGELOG.md
.sdd/state.json  .sdd/metrics.json
```

**Large project** (module-wise; agents load only the module they need):
```
specs/ INDEX.md
  00-project/ vision.md nfr.md architecture.md ux-system.md glossary.md risks.md decisions/ release.md runbook.md
  modules/<module>/ requirements.md stories.md design.md api.md data.md ux.md test-plan.md tasks.md
  traceability.md CHANGELOG.md
```

Every doc has front-matter:
```
id, status (DRAFT | IN_REVIEW | APPROVED | SUPERSEDED), version, owner_role, approved_by, approved_at, depends_on
```
A change to an approved doc must go through `/sdd-change`.

## 6. Hooks (merged into `~/.claude/settings.json`; inactive in projects without `.sdd/`)
| Hook | Event | What it does |
|---|---|---|
| `gate-guard.sh` | PreToolUse, `Edit\|Write\|MultiEdit\|NotebookEdit` | Blocks writes outside `specs/`, `.sdd/` and `docs/` until the specs are APPROVED (exit 2, with the reason). |
| `deploy-guard.sh` | PreToolUse, `Bash` | Blocks deploy-like commands until the release is APPROVED: `terraform apply`, `kubectl apply`, `helm upgrade`, `gh workflow run *deploy*`, `vercel --prod`, `aws … deploy`, `docker push`, `git push` to a protected branch. |
| `session-context.sh` | SessionStart (startup, resume, compact) | Injects a 5-line phase summary, so resuming costs little. |
| `subagent-stop-check.sh` | SubagentStop, dev agents | Blocks completion if the agent's tests fail or its files are outside the task scope. |

## 7. Cost and token optimisation
- **Cache-friendly prompts.** Agent and skill prompts are static, with no dates or dynamic text near the top. Dynamic content goes last.
- **Fixed model per session.** One model and effort is chosen at session start; `/model` switches would recompute the whole cache.
- **Cache TTL.** `ENABLE_PROMPT_CACHING_1H=1` is suggested for long build waves. Agents that run often (dev, test) get `experimental.cacheTtl: 1h`.
- **Small contexts.**
  - `specs/INDEX.md` and module scoping, so an agent loads only what it needs.
  - Subagents get file paths, not pasted content, and return summaries of 200 words or fewer.
  - `omitClaudeMd: true` for Haiku utility agents.
- **Scripts instead of model calls.** Python and bash checks cost 0 tokens: markers, IDs, traceability, front-matter status, AC coverage, changed-files-in-scope.
- **Cheapest model that can do the job,** via the routing table, with the escalation rule so quality holds.
- **Compaction at phase boundaries.** Phases suggest `/compact`, and `state.json` makes a fresh session cheap. `autoCompactWindow` is set on the long-running agents.
- **Spend tracking.** `/usage` and `/cost` are logged into `.sdd/metrics.json` at each gate, so the routing can be tuned later.

## 8. Coverage checklist (`coverage-checklist.md`; gates check it)
| Area | What must be covered |
|---|---|
| Discovery | business goal, KPIs, users/personas, stakeholders, scope and out-of-scope, constraints, budget, timeline, compliance (GDPR/PII/HIPAA as applicable), existing systems |
| Requirements | functional; NFRs: performance, scalability, availability/SLA, security, privacy, a11y (WCAG), i18n, browser/device support, data retention, audit logging |
| Design | C4 context/container; ADRs; data model and migrations; API contract and error model; authN/authZ; integrations; UX flows and states (empty/loading/error); threat model; observability (logs, metrics, traces, alerts); cost estimate |
| Plan | task DAG; estimates; risks and mitigations; DoR/DoD; test strategy (pyramid, test data, environments) |
| Build | TDD; lint/format; type checks; config via env; no secrets in code; feature flags if needed |
| Test | unit; integration; contract; e2e browser; a11y; performance smoke; security scan (deps, SAST); AC coverage = 100% |
| Review | spec conformance; code quality; security; performance; docs updated |
| Release | CI pipeline; IaC; environments (dev/stage/prod); secrets management; DB migration and rollback plan; release notes; versioning; monitoring and alerts; runbook |
| Deploy | approval recorded; smoke tests after deploy; rollback verified; outcome logged |
| Hand-over | README; architecture summary; ops runbook; known limits; backlog of next items |

## 9. How you use it (README.md)
1. `/sdd-init` → `/sdd-discover` (interview) → `/sdd-spec` → `/sdd-design` → `/sdd-plan`
2. You review the .md files. I revise them from your comments.
3. `/sdd-approve specs`
4. `/sdd-build` → `/sdd-test` → `/sdd-review` (automatic loop, parallel waves)
5. `/sdd-release` → you review → `/sdd-approve release` → `/sdd-deploy` → `/sdd-handover`

`/sdd` tells you where you are at any time. `/sdd-change` handles new requirements, `/sdd-bugfix` handles defects, and `/sdd-sync` pushes to Jira, Confluence, GitHub or Postman.

## 10. Improvements recommended (IMPROVEMENTS.md)
- Package it as a **plugin with a Coditas marketplace repo**, for versioned team rollout.
- Add a **`claude plugin eval` suite** with sample projects to catch regressions when skills change.
- Add **stack packs** (`_shared/stacks/*.md`), loaded only after the stack ADR.
- Add **agent teams** (experimental) for very large builds once they are stable.
- Use **memory** (`memory: project`) for reviewer and architect, so lessons persist across sessions.

## Implementation steps (done in parallel to finish fast)
1. **Wave A** (me): orchestrator `sdd` SKILL.md, `model-routing.md`, `coverage-checklist.md`, front-matter schema, `state.json` schema. These are the shared contract.
2. **Wave B** (4 Sonnet agents in parallel, each given the contract files):
   - agent 1: templates and checklists
   - agent 2: the 17 agent files
   - agent 3: the phase skills
   - agent 4: Python/bash scripts and hooks, plus their tests
3. **Wave C** (me plus 1 Opus reviewer agent): consistency review across all files (names, IDs, paths, model fields) and fixes.
4. `install.sh` and `uninstall.sh` (jq merge into `settings.json`, backup first, never overwrite), README.md and IMPROVEMENTS.md.

## Verification
- `install.sh` runs into `~/.claude`. I check that skills and agents load with no frontmatter errors (`claude -p` listing, `/doctor`).
- Script tests run on fixtures (a clean spec, one with markers, one with orphan IDs, one with an AC that has no test). Each gate must pass or fail correctly.
- Hook tests: sample PreToolUse and SubagentStop JSON is piped into each hook, covering both the allow and the block case.
- End-to-end dry run on `/home/user/sdd-demo` (a small todo API plus UI):
  - init through plan runs headless with scripted answers;
  - code edits must be blocked before approval and allowed after;
  - one parallel build wave runs in worktrees;
  - Playwright e2e tests run;
  - the deploy command must be blocked until the release is approved.
- I give you the toolkit folder and the demo specs to review, and push to a GitHub repo if you want.
