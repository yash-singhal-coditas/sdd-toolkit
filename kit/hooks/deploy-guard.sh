#!/bin/bash
# PreToolUse Bash: block deploy/publish-like commands until gates.release.status == APPROVED.
. "$(cd "$(dirname "$0")" && pwd)/_lib.sh" 2>/dev/null || exit 0
INPUT=$(cat)
sdd_can_json || exit 0
cwd=$(sdd_jget "$INPUT" cwd)
root=$(sdd_find_root "${cwd:-$PWD}") || exit 0
sdd_guard_off
cmd=$(sdd_jget "$INPUT" tool_input.command)
[ -n "$cmd" ] || exit 0
[ "$(sdd_state "$root" gates.release.status)" = "APPROVED" ] && exit 0

block() {
  echo "SDD: release not approved — deploy/publish commands are blocked ($1). Run /sdd-approve release first." >&2
  exit 2
}

pats=$(sdd_combine_patterns "$SDD_HOOK_DIR/deploy-patterns.txt" "$SDD_KIT_DIR/deploy-patterns.local.txt" "$root/.sdd/deploy-patterns.txt")
if [ -n "$pats" ] && printf '%s\n' "$cmd" | grep -Eq -- "$pats"; then
  block "matches deploy-patterns.txt"
fi

# git push to a protected branch (or --force to one)
case "$cmd" in *push*) ;; *) exit 0 ;; esac
protected=$(sdd_state "$root" integrations.github.protected_branches)
[ -n "$protected" ] || protected="main"
curbr=""
set -f
while IFS= read -r seg; do
  printf '%s' "$seg" | grep -Eq '(^|[[:space:]])git[[:space:]]+([^;&|]*[[:space:]])?push([[:space:]]|$)' || continue
  after=$(printf '%s' "$seg" | sed -E 's/^.*(^|[[:space:]])git[[:space:]]+([^;&|]*[[:space:]])?push([[:space:]]|$)//')
  pos=0; hit=0
  for tok in $after; do
    case "$tok" in
      --all|--mirror) hit=1 ;;
      -*) ;;
      *)
        pos=$((pos+1))
        if [ "$pos" -ge 2 ]; then
          ref="${tok#+}"; ref="${ref##*:}"; ref="${ref#refs/heads/}"
          if [ "$ref" = "HEAD" ]; then
            [ -n "$curbr" ] || curbr=$(git -C "$root" symbolic-ref --short HEAD 2>/dev/null)
            ref="$curbr"
          fi
          while IFS= read -r pb; do [ -n "$pb" ] && [ "$ref" = "$pb" ] && hit=1; done <<EOT
$protected
EOT
        fi ;;
    esac
  done
  if [ "$pos" -lt 2 ]; then   # no explicit refspec -> pushes the current branch
    [ -n "$curbr" ] || curbr=$(git -C "${cwd:-$root}" symbolic-ref --short HEAD 2>/dev/null)
    while IFS= read -r pb; do [ -n "$pb" ] && [ "$curbr" = "$pb" ] && hit=1; done <<EOT
$protected
EOT
  fi
  [ "$hit" = 1 ] && block "git push to a protected branch"
done <<EOT
$(printf '%s' "$cmd" | tr ';&|' '\n\n\n')
EOT
exit 0
