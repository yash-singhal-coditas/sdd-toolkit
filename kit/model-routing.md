# Model routing (SDD toolkit)

Rule: **cheapest model that does the job at full quality; never above Opus.** Model is fixed in each agent's frontmatter;
the orchestrating skill may override per call with the Agent tool's `model` parameter using the table below.

## Static assignment
| Agent | Model | Effort | Why |
|---|---|---|---|
| sdd-architect | opus | high | system design, trade-offs, threat model, escalations |
| sdd-reviewer | opus | high | final spec-conformance and design review |
| sdd-ba-analyst | sonnet | medium | structured requirements writing, gap finding |
| sdd-product-owner | sonnet | medium | stories, Gherkin AC, prioritisation |
| sdd-ux-designer | sonnet | medium | flows, screen states, a11y |
| sdd-planner | sonnet | medium | task DAG, waves, test plan |
| sdd-backend-dev | sonnet | medium | implementation (TDD) |
| sdd-frontend-dev | sonnet | medium | implementation (TDD) |
| sdd-data-engineer | sonnet | medium | schema, migrations, seed, ETL |
| sdd-test-engineer | sonnet | medium | unit/integration/contract tests |
| sdd-e2e-tester | sonnet | medium | Playwright browser tests |
| sdd-security-reviewer | sonnet | high | OWASP, secrets, deps, authZ |
| sdd-perf-reviewer | sonnet | medium | perf review and smoke |
| sdd-devops | sonnet | medium | CI/CD, IaC, deploy/rollback |
| sdd-explorer | haiku | low | read-only codebase scan |
| sdd-spec-auditor | haiku | low | lint specs (after scripts ran) |
| sdd-scribe | haiku | low | changelog, release notes, sync payloads, INDEX prose |

## Runtime routing (tasks that appear during a run)
Apply top to bottom; first match wins.
| Signal | Model |
|---|---|
| Task touches auth, payments, crypto, PII handling, permissions, or multi-module contracts | opus |
| TASK `Complexity: high`, or root cause of a bug is unknown after one investigation | opus |
| Same task failed twice on sonnet (tests red or scope check failed) | opus (one escalation, then ask the user) |
| Normal feature, test, migration, CI change | sonnet |
| Formatting, renaming, doc/changelog edits, lookups, summarising files, sync payloads | haiku |
| Pure checks (markers, IDs, traceability, coverage, scope) | **no model** — run the script |

## Cost rules
1. Run deterministic scripts before any model check; only send failures to a model.
2. Pass file paths, not contents. Agents return ≤200 words (CONTRACT §7).
3. Keep prompts static at the top, dynamic task data at the bottom (prompt-cache hits).
4. Don't switch the main session's `/model` mid-phase (it recomputes the cache). Pick at session start:
   recommended main session = sonnet for build/test phases, opus for discover/spec/design phases.
5. `/compact` at phase boundaries; `.sdd/state.json` + `session-context.sh` make a fresh session cheap.
6. Long build waves: set `ENABLE_PROMPT_CACHING_1H=1` (or `CLAUDE_CODE_SUBAGENT_PROMPT_CACHE_TTL=1h`) so repeated dev/test agents re-hit cache.
7. Parallelise only tasks in the same wave (independent); sequential retries waste more than parallel runs.
8. Log `/cost` totals into `.sdd/metrics.json` at each gate (`metrics.py add <phase> cost_usd <n>`) to tune this table.
