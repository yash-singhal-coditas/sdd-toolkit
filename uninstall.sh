#!/usr/bin/env bash
# Removes the SDD toolkit (our files + our hook entries only). Usage: ./uninstall.sh [--dry-run] [--target <dir>]
set -e
REPO=$(cd "$(dirname "$0")" && pwd)
TARGET="${HOME}/.claude"
DRY=0
while [ $# -gt 0 ]; do
  case "$1" in
    --dry-run) DRY=1 ;;
    --target) shift; TARGET="${1:?--target needs a directory}" ;;
    --no-hooks) ;;
    -h|--help) sed -n '2p' "$0"; exit 0 ;;
    *) echo "unknown option: $1" >&2; exit 2 ;;
  esac
  shift
done
run() { if [ "$DRY" = 1 ]; then echo "[dry-run] $*"; else "$@"; fi; }
[ -d "$TARGET" ] || { echo "nothing to do: $TARGET does not exist"; exit 0; }
ABS=$(cd "$TARGET" && pwd)
KIT="${ABS:?}/sdd-kit"

PY=""
for c in python3 python; do
  if command -v "$c" >/dev/null 2>&1 && "$c" -c 'import sys; sys.exit(0 if sys.version_info[0]>=3 else 1)' >/dev/null 2>&1; then PY="$c"; break; fi
done
if [ -z "$PY" ] && command -v py >/dev/null 2>&1 && py -3 -c pass >/dev/null 2>&1; then PY="py -3"; fi
HAVE_JQ=0
if command -v jq >/dev/null 2>&1 && [ -z "${SDD_NO_JQ:-}" ]; then HAVE_JQ=1; fi

SET="$ABS/settings.json"
if [ -f "$SET" ] && grep -q '/sdd-kit/hooks/' "$SET" 2>/dev/null; then
  if [ "$DRY" = 1 ]; then
    echo "[dry-run] would back up and clean hooks in $SET"
  else
    TS=$(date +%Y%m%d%H%M%S); cp "$SET" "$SET.bak-$TS"; echo "Backup: $SET.bak-$TS"
    if [ "$HAVE_JQ" = 1 ]; then
      jq '
        def strip: map(if (type=="object" and has("hooks") and (.hooks|type=="array"))
                       then .hooks |= map(select(((.command // "") | gsub("\\\\"; "/") | contains("/sdd-kit/hooks/")) | not))
                       else . end)
                   | map(select((type!="object") or (has("hooks")|not) or ((.hooks|type!="array")) or ((.hooks|length)>0)));
        if .hooks then .hooks |= (with_entries(.value |= (if type=="array" then strip else . end))
                                  | with_entries(select((.value|type!="array") or (.value|length>0)))) else . end
        | if (.hooks == {}) then del(.hooks) else . end' "$SET" > "$SET.tmp" && mv "$SET.tmp" "$SET"
    elif [ -n "$PY" ]; then
      $PY "$REPO/kit/scripts/settings_merge.py" "$SET" remove
    else
      echo "warning: neither jq nor Python found; hooks in $SET left in place" >&2
    fi
    echo "Hook entries removed from $SET"
  fi
fi

rm_item() { if [ -e "$1" ]; then run rm -rf "${1:?}"; fi; return 0; }
if [ -d "$REPO/skills" ]; then for s in "$REPO"/skills/*; do [ -e "$s" ] && rm_item "${ABS:?}/skills/$(basename "$s")"; done; fi
for s in "$ABS"/skills/sdd "$ABS"/skills/sdd-*; do rm_item "$s"; done
if [ -d "$REPO/agents" ]; then for a in "$REPO"/agents/*; do [ -e "$a" ] && rm_item "${ABS:?}/agents/$(basename "$a")"; done; fi
for a in "$ABS"/agents/sdd-*; do rm_item "$a"; done
for w in "$ABS"/workflows/sdd-*.js; do rm_item "$w"; done
# kit: keep the user's local deploy patterns if present
if [ -d "$KIT" ]; then
  for e in "$KIT"/* "$KIT"/.[!.]*; do
    [ -e "$e" ] || continue
    [ "$(basename "$e")" = "deploy-patterns.local.txt" ] && continue
    rm_item "$e"
  done
  if [ "$DRY" = 0 ]; then rmdir "$KIT" 2>/dev/null || true; fi
fi
if [ "$DRY" = 0 ]; then
  for d in skills agents workflows; do rmdir "${ABS:?}/$d" 2>/dev/null || true; done
fi
echo "SDD toolkit uninstalled from $ABS"
