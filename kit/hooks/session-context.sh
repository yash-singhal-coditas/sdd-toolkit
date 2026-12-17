#!/bin/bash
# SessionStart: print a short SDD status block (only inside an SDD project).
. "$(cd "$(dirname "$0")" && pwd)/_lib.sh" 2>/dev/null || exit 0
INPUT=$(cat 2>/dev/null)
cwd=""
sdd_can_json && cwd=$(sdd_jget "$INPUT" cwd)
root=$(sdd_find_root "${cwd:-$PWD}") || exit 0
sdd_find_python || exit 0
out=$(cd "$root" && $SDD_PY "$SDD_KIT_DIR/scripts/state.py" summary 2>/dev/null) || exit 0
[ -n "$out" ] || exit 0
phase=$(sdd_state "$root" phase)
specs=$(sdd_state "$root" gates.specs.status)
case "$phase" in
  init) hint="finish intake with /sdd-init, then /sdd-discover" ;;
  discover) hint="/sdd-discover (BA interview), then /sdd-spec" ;;
  spec) hint="/sdd-spec" ;;
  design) hint="/sdd-design" ;;
  plan) hint="/sdd-plan" ;;
  specs-review) hint="review specs/*.md, then /sdd-approve specs (gate: ${specs:-PENDING})" ;;
  build) hint="/sdd-build (next wave)" ;;
  test) hint="/sdd-test" ;;
  review) hint="/sdd-review" ;;
  release) hint="/sdd-release" ;;
  release-review) hint="review the release plan, then /sdd-approve release" ;;
  deploy) hint="/sdd-deploy" ;;
  handover) hint="/sdd-handover" ;;
  done) hint="/sdd-change or /sdd-bugfix for further work" ;;
  change|bugfix) hint="finish the side flow, then return to the previous phase" ;;
  *) hint="/sdd for guidance" ;;
esac
printf '%s\n' "$out" | sed 's/^/[SDD] /'
echo "[SDD] Next: $hint | rules: ~/.claude/sdd-kit/CONTRACT.md"
exit 0
