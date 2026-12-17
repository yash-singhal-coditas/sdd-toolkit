# SDD Toolkit for Claude Code: an "FDE in a box"

This toolkit makes Claude Code work Spec-Driven: **discover → specify → you approve → build → test → review → release → you approve → deploy → hand over**.

- **Every role is covered.** Claude acts as BA, PO, Architect, UX, FE/BE/Data developer, QA (unit, integration, contract, browser), Security, Performance, DevOps, Reviewer and Tech Writer.
- **Models are routed per task.** Haiku, Sonnet and Opus are used, never anything above Opus.
- **Independent work runs in parallel.**
- **Hooks enforce the gates.** Code is blocked before the specs are approved; deploys are blocked before the release is approved.

## Install
Requirements: Claude Code, Python 3.9+, git. `jq` is optional.

| OS | Command |
|---|---|
| macOS / Linux / Git Bash | `bash install.sh` |
| Windows PowerShell | `powershell -ExecutionPolicy Bypass -File install.ps1` (needs Git for Windows) |

`install.sh` copies the toolkit into `~/.claude/`:

| Path | Contents |
|---|---|
| `~/.claude/skills/sdd*` | slash commands |
| `~/.claude/agents/sdd-*.md` | subagents |
| `~/.claude/sdd-kit/` | contract, templates, checklists, scripts, hooks |
| `~/.claude/workflows/` | optional fan-out workflows |

Hooks are **merged** into `~/.claude/settings.json`. A backup is taken first, and your other settings are untouched.
- Options: `--dry-run`, `--no-hooks`, `--target <dir>`.
- Remove with `bash uninstall.sh`.
- Hooks do nothing in folders without `.sdd/state.json`, so your non-SDD projects are unaffected.
- Emergency override for one shell: `SDD_GUARD_OFF=1`.

Restart Claude Code after installing.

## The lifecycle
| # | Command | Role(s) | What you get | Gate |
|---|---|---|---|---|
| 1 | `/sdd-init` | FDE | `.sdd/state.json`, `specs/` skeleton (small or module-wise; you confirm the size), integrations | |
| 2 | `/sdd-discover [transcript.docx …]` | BA | Interview (questions with options). Transcripts become cited facts, and every ambiguity becomes a question. Output: `00-vision.md`, `01-requirements.md` | |
| 3 | `/sdd-spec` | PO | Epics, user stories, Gherkin acceptance criteria, NFRs, priorities | |
| 4 | `/sdd-design` | Architect (Opus) + UX + Data | C4 architecture, ADRs (you pick the stack), API contract, data model, UX flows, threat model, observability, cost | |
| 5 | `/sdd-plan` | Planner | Task DAG in parallel waves, test plan, risks, DoR/DoD | |
| — | **you review `specs/`** | you | Tell Claude your changes in chat, or edit the files directly | |
| 6 | `/sdd-approve specs` | you | Gate script, then your explicit confirmation | **specs** |
| 7 | `/sdd-build` | FE/BE/Data devs | TDD per task, parallel worktrees per wave, merge, tests; failures escalate to Opus | |
| 8 | `/sdd-test` | QA, e2e | Unit, integration, contract, Playwright browser, a11y and perf smoke tests; 100% AC coverage | |
| 9 | `/sdd-review` | Reviewer (Opus), Security, Perf | Severity-ranked findings; fixes are re-built automatically | |
| 10 | `/sdd-release` | DevOps + Scribe | CI/CD, IaC, secrets plan, migrations and rollback, release notes, runbook | |
| 11 | `/sdd-approve release` | you | | **release** |
| 12 | `/sdd-deploy` | DevOps | Deploy with your confirmation, smoke tests, rollback if needed | |
| 13 | `/sdd-handover` | Scribe | README, architecture summary, runbook, known limits, next backlog | |

Source documents: pass transcripts/notes as arguments, quoting paths with spaces, e.g.
`/sdd-discover "C:/Training session/Assesment 2/Dabba_discovery_call.docx"`. The text is kept in `specs/sources/<name>.txt`,
cited facts in `specs/sources/<name>.facts.md`, and every garbled word or contradiction becomes a `Q-###` for you.
All generated/working file locations are listed in `sdd-kit/CONTRACT.md` §2.

Commands you can use at any time:

| Command | Use |
|---|---|
| `/sdd` | Where am I, and what's next |
| `/sdd-status` | Dashboard |
| `/sdd-change` | New or changed requirement: impact analysis, spec update, re-approval |
| `/sdd-bugfix` | Defect: failing test, fix, trace it back to its AC |
| `/sdd-sync jira\|confluence\|github\|postman` | Push approved artifacts out, after you confirm the preview |

## Small vs large projects
`/sdd-init` asks about modules, roles, integrations, team and lifetime, proposes a size, and you confirm.

| Size | Layout |
|---|---|
| Small | Flat `specs/00-vision.md … 10-runbook.md` |
| Large | `specs/00-project/` (shared: vision, NFRs, architecture, release) plus `specs/modules/<module>/` (requirements, stories, design, api, data, ux, test plan, tasks) |

In large projects, agents read `specs/INDEX.md` and load only their module. That is faster and cheaper, and parallel work happens per module.

## How "no assumptions" is enforced
- Agents never guess. They write `[NEEDS CLARIFICATION: …]` and a `Q-###` entry, and Claude asks you, in rounds of at most 4 questions with options.
- `/sdd-approve` refuses while the specs have any open question, unconfirmed assumption, missing coverage item, or broken traceability (REQ → US → AC → TASK → TEST).
- Dependencies are always project-local (`.venv`, local `node_modules`). A hook blocks global installs.

## Cost and speed
- **Models:** Opus only for architecture and the final review, Haiku for scanning, auditing and writing release notes, Sonnet for everything else.
- **Runtime routing:** tasks that are risky, complex or have failed are escalated to Opus (see `sdd-kit/model-routing.md`).
- **Checks are Python scripts,** which cost zero tokens. Agents get file paths, not pasted docs, and return summaries of 200 words or fewer.
- **Prompts are static,** so prompt caching hits. Dev and test agents use a 1-hour cache TTL.
- **Recommended settings:**
  - main session on Opus for phases 2–5 and Sonnet for 7–13;
  - `/compact` between phases;
  - `ENABLE_PROMPT_CACHING_1H=1` for long builds.
- **Lower-cost build:** `/sdd-build --sequential`.
- **Spend tracking:** `.sdd/metrics.json`, plus `/cost` and `/usage`.

## Integrations (optional, chosen per project)
Markdown in your repo is always the source of truth. `/sdd-sync` can push:
- epics and stories to Jira;
- docs to Confluence;
- the API contract to Postman;
- tasks and PRs to GitHub.

Created IDs are stored back so a re-sync updates instead of duplicating.

## Files
- `sdd-kit/CONTRACT.md`: all rules, IDs, layouts and the state schema. The single source of truth.
- `sdd-kit/model-routing.md`, `sdd-kit/coverage-checklist.md`
- `sdd-kit/templates/`, `checklists/`, `stacks/`, `scripts/`, `hooks/`
