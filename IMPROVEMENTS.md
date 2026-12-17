# Recommended next improvements

1. **Plugin and team marketplace.** Package this as a Claude Code plugin in a Coditas GitHub repo.
   - Every engineer installs it with `/plugin install`, and you ship versioned updates.
   - Plugin agents ignore `permissionMode`, `hooks` and `mcpServers` in frontmatter. Hooks then move into the plugin's `hooks/hooks.json`.
2. **Evaluation suite.** Use `claude plugin eval` with 3 reference projects: the Dabba transcript, a CRUD API, and a brownfield repo.
   - Assert that ambiguities are raised as questions, that gates block, and that traceability is complete.
   - Run it on every toolkit change.
3. **Stack packs.** Grow `sdd-kit/stacks/` from the stacks you actually ship, such as your Next.js, Spring or FastAPI conventions, lint configs and CI templates. Packs are loaded only after the stack ADR, so they add no tokens before then.
4. **Agent teams** (experimental: `CLAUDE_CODE_EXPERIMENTAL_AGENT_TEAMS=1`). For large module-wise builds, use one teammate per module with a shared task list. Try it once it is stable.
5. **Memory.** The architect and reviewer use `memory: project`. Review those memories periodically and promote good lessons into the stack packs.
6. **Contract testing.** Generate Pact or Schemathesis tests from `04-api.md`, and mock servers from the Postman sync.
7. **Observability as code.** Generate dashboards and alerts (Grafana or CloudWatch) from the NFR targets in `/sdd-release`.
8. **Cost dashboard.** Turn `.sdd/metrics.json` into a small HTML page per project, showing tokens or cost per phase, retries and escalations. Use it to tune `model-routing.md`.
9. **Spec diff on change requests.** Render a side-by-side diff of approved vs proposed spec versions in `/sdd-change`, so you can review changes quickly.
10. **CI enforcement.** Add a GitHub Action that runs `gate.py specs` and `trace.py` on every PR. That keeps the rules even when someone works without Claude.
