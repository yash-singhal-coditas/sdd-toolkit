# Claude Code platform facts (verified against docs, Dec 2026) — builders must follow exactly

## Skill: ~/.claude/skills/<name>/SKILL.md
YAML frontmatter fields (all optional): name, description (key use first; <=1536 chars incl when_to_use), when_to_use,
argument-hint, arguments, disable-model-invocation (true = only user can invoke via /name), user-invocable,
allowed-tools (temporary grant, e.g. `Bash(python3 *) Read Grep`), disallowed-tools, model (sonnet|opus|haiku|inherit — applies
when invoked via /name), effort (low|medium|high|xhigh|max), context (`fork` = run as a forked subagent, no conversation
history), agent (subagent type for context: fork, e.g. a custom agent name), background (with fork; default true; set false to wait),
hooks, paths.
Substitutions in body: $ARGUMENTS, $ARGUMENTS[0], $0, ${CLAUDE_SKILL_DIR}, ${CLAUDE_PROJECT_DIR}, ${CLAUDE_SESSION_ID}.
Body should stay under ~150 lines; put long material in supporting files and link them.

## Subagent: ~/.claude/agents/<name>.md
Frontmatter (name + description required): name, description, tools (comma list), disallowedTools, model
(sonnet|opus|haiku|inherit — NEVER use fable or anything above opus), effort (low|medium|high), permissionMode, maxTurns,
skills (preload list), memory (user|project|local), background, isolation (`worktree` only value), color
(red|blue|green|yellow|purple|orange|pink|cyan), omitClaudeMd (true/false), autoCompactWindow (int >=100000),
experimental: { cacheTtl: 1h }  (YAML nested). Body = the system prompt.
- Subagents CANNOT use AskUserQuestion (filtered). They must return questions instead.
- Do NOT give subagents the `Agent` tool (only the orchestrating main thread fans out).
- Subagents start with their own cache; keep the body static (no dates, no dynamic text).

## Hooks (settings.json)
{"hooks": {"PreToolUse": [{"matcher": "Edit|Write|MultiEdit|NotebookEdit", "hooks": [{"type": "command", "command": "...", "timeout": 30}]}]}}
stdin JSON: session_id, transcript_path, cwd, permission_mode, hook_event_name, tool_name, tool_input (Write/Edit: file_path;
Bash: command; NotebookEdit: notebook_path), tool_use_id; inside subagents also agent_id, agent_type.
Block: exit code 2, reason on stderr (Claude sees it). Exit 0 with no output = no decision.
SessionStart: matcher startup|resume|clear|compact; stdout on exit 0 is added as context.
SubagentStop: stdin includes agent_type, agent_id, agent_transcript_path, last_assistant_message, stop_hook_active;
block by printing JSON {"decision":"block","reason":"..."} and exit 0. Check stop_hook_active to avoid loops.
Matcher: `Edit|Write` = exact list; other chars = regex.

## Agent tool (main thread) parameters used by skills
subagent_type (agent name), description, prompt, model (alias override: sonnet|opus|haiku), run_in_background,
isolation ("worktree"). Multiple Agent calls in ONE message run concurrently.
