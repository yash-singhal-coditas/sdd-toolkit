---
name: sdd-sync
description: "Sync approved specs outward to Jira, Confluence, GitHub issues and Postman (user-only). Use when the user runs /sdd-sync jira|confluence|github|postman|all; prepares payloads, previews counts, asks confirmation, then creates or updates idempotently."
argument-hint: "jira | confluence | github | postman | all"
disable-model-invocation: true
allowed-tools: Bash(python3 *) Bash(gh *) Read Write Edit Glob Grep ToolSearch AskUserQuestion Agent
---

# /sdd-sync — outward sync (APPROVED docs only)

Target: `$ARGUMENTS` (missing -> ask). Outward-facing: nothing is created or updated before the user confirms the preview. Paths shown are the small layout; large projects: translate via the CONTRACT §2 path map.

## 1. Preconditions (scripts)
```bash
S=~/.claude/sdd-kit/scripts
python3 "$S/state.py" get integrations
python3 "$S/gate.py" specs
python3 "$S/frontmatter.py" check
```
- Each requested target needs `integrations.<t>.enabled=true` plus key/space/repo/workspace; else ask (AskUserQuestion) and save with `state.py set`.
- Sync only docs with `status: APPROVED`. Specs gate not APPROVED: stop, point to `/sdd-approve specs`. List skipped docs.

## 2. Load connector tools (requested targets only)
ToolSearch `select:` the tools as named in the deferred list. Atlassian: getAccessibleAtlassianResources (cloudId), getJiraProjectIssueTypesMetadata, createJiraIssue, editJiraIssue, createConfluencePage (or createConfluenceContent), updateConfluencePage. Postman: createSpec, createSpecFile, updateSpecFile, getSpec, createCollection. GitHub: `gh` CLI (`gh auth status`). Connector missing: say which and skip that target.

## 3. Prepare payloads (scribe, haiku; one call per target, ONE message)
```
Agent(subagent_type="sdd-scribe", model="haiku", description="Prepare <target> payloads",
  prompt="Role: scribe. Task: build sync payloads as JSON, no network calls. Mapping: jira: epic -> Epic, US -> Story (description = Gherkin AC + Traces + Priority), TASK -> Sub-task under its story (Implements -> AC -> US); labels = module code + SDD ID. confluence: one page per spec doc under the parent page, title `<project> — <doc title>`. postman: 04-api.md / modules/*/api.md -> OpenAPI spec file. github: one issue per TASK (title `TASK-###: ...`, body Implements/Depends/Files, label wave-N), only if requested. Every item carries its SDD ID. Items already in .sdd/sync/map.json get op `update` with remote_id; others `create`.
  Read: specs/INDEX.md, <approved docs>, .sdd/sync/map.json (if present), .sdd/state.json
  Write: .sdd/sync/<target>-payload.json (list of {id, op, remote_id, ...})")
```

## 4. Preview and confirm
Per target show create vs update counts by type (epics/stories/sub-tasks/pages/specs/issues), destination (project key, space, repo, workspace), 3 sample titles. AskUserQuestion: "Proceed with sync?" (Proceed / Only creates / Cancel). Cancel -> stop (payloads remain).

## 5. Execute (main thread, after confirm)
Dependency order: epics, stories, sub-tasks; parent pages then children. Create, or update when `remote_id` exists; never delete remote items. After each success record immediately:
- `.sdd/sync/map.json`: `{"<SDD-ID>": {"target":"jira","key":"ABC-12","url":"...","synced_at":"<date>","doc_version":"<v>"}}`
- the spec, as a bullet under the defining heading: `- Jira: ABC-12` / `- Confluence: <page id/url>` / `- GitHub: #34` / `- Postman: <spec id>` (replace if present). Metadata-only edit; do not change doc status.
On error: skip the item, log to `.sdd/sync/errors.md`, continue, report.

## 6. Finish
```bash
python3 "$S/index.py"
python3 "$S/metrics.py" add sync <target>_items <n>
```
Print <=10 lines: per target created/updated/failed, map.json path, skipped non-approved docs, next `/sdd`. Recommend `/compact`.
