#!/bin/bash
# PreToolUse Edit|Write|MultiEdit|NotebookEdit: before the specs gate is APPROVED only allow-listed paths may be written.
. "$(cd "$(dirname "$0")" && pwd)/_lib.sh" 2>/dev/null || exit 0
INPUT=$(cat)
sdd_can_json || exit 0
cwd=$(sdd_jget "$INPUT" cwd)
root=$(sdd_find_root "${cwd:-$PWD}") || exit 0
sdd_guard_off

fp=$(sdd_jget "$INPUT" tool_input.file_path)
[ -n "$fp" ] || fp=$(sdd_jget "$INPUT" tool_input.notebook_path)
[ -n "$fp" ] || exit 0

status=$(sdd_state "$root" gates.specs.status)
[ "$status" = "APPROVED" ] && exit 0

fp=$(sdd_unixpath "$fp")
case "$fp" in /*) abs="$fp" ;; *) abs="$root/$fp" ;; esac
abs=$(sdd_normpath "$abs")

# relative path to the project root (physical root tried too; case-insensitive on Windows)
rel=""
physroot=$(cd "$root" 2>/dev/null && pwd -P)
for r in "$root" "$physroot"; do
  [ -n "$r" ] || continue
  if sdd_is_windows; then
    la=$(printf '%s' "$abs" | tr 'A-Z' 'a-z'); lr=$(printf '%s' "$r" | tr 'A-Z' 'a-z')
  else
    la="$abs"; lr="$r"
  fi
  case "$la/" in "$lr"/*) rel="${abs:$((${#r}+1))}"; break ;; esac
done
[ -n "$rel" ] || exit 0   # outside the project root -> not our business

allow=$(sdd_state "$root" write_allowlist_pre_approval)
[ -n "$allow" ] || allow=$(printf '%s\n' "specs/" ".sdd/" "docs/" "README.md" ".gitignore" "CLAUDE.md")
while IFS= read -r ent; do
  ent=$(printf '%s' "$ent" | tr -d '\r'); ent="${ent#./}"; ent="${ent%/}"
  [ -n "$ent" ] || continue
  if [ "$rel" = "$ent" ]; then exit 0; fi
  case "$rel" in "$ent"/*) exit 0 ;; esac
done <<EOT
$allow
EOT

echo "SDD: specs not approved — only spec docs may be edited. Run /sdd-approve specs (or /sdd-change)" >&2
echo "Blocked path: $rel" >&2
exit 2
