#!/bin/bash
# SubagentStop: dev agents must stay within their TASK's Files list.
. "$(cd "$(dirname "$0")" && pwd)/_lib.sh" 2>/dev/null || exit 0
INPUT=$(cat)
sdd_can_json || exit 0
at=$(sdd_jget "$INPUT" agent_type)
case "$at" in sdd-backend-dev|sdd-frontend-dev|sdd-data-engineer) ;; *) exit 0 ;; esac
[ "$(sdd_jget "$INPUT" stop_hook_active)" = "true" ] && exit 0
cwd=$(sdd_jget "$INPUT" cwd)
root=$(sdd_find_root "${cwd:-$PWD}") || exit 0
sdd_guard_off
msg=$(sdd_jget "$INPUT" last_assistant_message)
task=$(printf '%s' "$msg" | grep -Eo 'TASK-([A-Z]{2,6}-)?[0-9]{3}' | head -n 1)
[ -n "$task" ] || exit 0
sdd_find_python || exit 0
out=$(cd "$root" && $SDD_PY "$SDD_KIT_DIR/scripts/scope_check.py" "$task" 2>/dev/null)
rc=$?
[ "$rc" = 1 ] || exit 0
files=$(printf '%s\n' "$out" | sed -n 's/^OUT OF SCOPE: //p' | paste -sd',' - | sed 's/,/, /g')
sdd_block_json "SDD: $task changed files outside its Files list: $files. Revert those changes, or report them as a BLOCKER and ask for the task's Files list to be updated via /sdd-change."
exit 0
