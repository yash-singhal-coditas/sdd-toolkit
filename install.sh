#!/usr/bin/env bash
# SDD toolkit installer. macOS / Linux / Windows (Git Bash).
# Usage: ./install.sh [--dry-run] [--no-hooks] [--target <dir>]
set -e
REPO=$(cd "$(dirname "$0")" && pwd)
TARGET="${HOME}/.claude"
DRY=0
HOOKS=1
while [ $# -gt 0 ]; do
  case "$1" in
    --dry-run) DRY=1 ;;
    --no-hooks) HOOKS=0 ;;
    --target) shift; TARGET="${1:?--target needs a directory}" ;;
    -h|--help) sed -n '2,3p' "$0"; exit 0 ;;
    *) echo "unknown option: $1" >&2; exit 2 ;;
  esac
  shift
done

say() { echo "$@"; }
run() { if [ "$DRY" = 1 ]; then echo "[dry-run] $*"; else "$@"; fi; }
is_windows() { case "$(uname -s 2>/dev/null)" in MINGW*|MSYS*|CYGWIN*) return 0 ;; esac; return 1; }

# ---- python detection
PY=""
find_python() {
  local c
  for c in python3 python; do
    if command -v "$c" >/dev/null 2>&1 && "$c" -c 'import sys; sys.exit(0 if sys.version_info >= (3,9) else 1)' >/dev/null 2>&1; then PY="$c"; return 0; fi
  done
  if command -v py >/dev/null 2>&1 && py -3 -c 'import sys; sys.exit(0 if sys.version_info >= (3,9) else 1)' >/dev/null 2>&1; then PY="py -3"; return 0; fi
  return 1
}

HAVE_JQ=0
if command -v jq >/dev/null 2>&1 && [ -z "${SDD_NO_JQ:-}" ]; then HAVE_JQ=1; fi

if ! find_python; then
  echo "warning: Python 3.9+ not found. The SDD scripts need it (macOS: brew install python; Debian/Ubuntu: apt install python3; Windows: python.org or 'winget install Python.Python.3')." >&2
fi
if [ "$HOOKS" = 1 ] && [ "$HAVE_JQ" = 0 ] && [ -z "$PY" ]; then
  echo "error: need jq or Python 3 to merge hooks into settings.json. Install jq (macOS: brew install jq; Debian/Ubuntu: apt install jq; Windows: winget install jqlang.jq) or use --no-hooks." >&2
  exit 1
fi
if [ "$HOOKS" = 1 ] && [ "$HAVE_JQ" = 0 ]; then
  echo "note: jq not found - using Python for the settings.json merge (hooks also work without jq; jq is just faster: brew/apt/winget install jq)." >&2
fi

# ---- Windows: make sure `python3` resolves (shim in ~/bin)
if is_windows && ! { command -v python3 >/dev/null 2>&1 && python3 -c pass >/dev/null 2>&1; }; then
  if [ -n "$PY" ]; then
    SHIM="$HOME/bin/python3"
    say "Windows: python3 is not runnable; creating shim $SHIM -> $PY"
    if [ "$DRY" = 0 ]; then
      mkdir -p "$HOME/bin"
      printf '#!/usr/bin/env bash\nexec %s "$@"\n' "$PY" > "$SHIM"
      chmod +x "$SHIM"
    fi
    case ":$PATH:" in *":$HOME/bin:"*) ;; *) say "NOTE: add \$HOME/bin to PATH (echo 'export PATH=\"\$HOME/bin:\$PATH\"' >> ~/.bashrc) so 'python3' resolves in Git Bash." ;; esac
  fi
fi

mkdir -p "$TARGET" 2>/dev/null || true
if [ -d "$TARGET" ]; then ABS=$(cd "$TARGET" && pwd); else ABS="$TARGET"; fi
KIT="${ABS:?}/sdd-kit"
say "Installing SDD toolkit into $ABS"

# ---- copy files
for d in skills agents workflows; do run mkdir -p "${ABS:?}/$d"; done
run mkdir -p "$KIT"
if [ -d "$REPO/skills" ]; then
  for s in "$REPO"/skills/*; do [ -e "$s" ] || continue
    n=$(basename "$s")
    run rm -rf "${ABS:?}/skills/${n:?}"
    run cp -R "$s" "${ABS:?}/skills/${n:?}"
  done
fi
if [ -d "$REPO/agents" ]; then
  for a in "$REPO"/agents/*; do [ -e "$a" ] || continue; run cp -R "$a" "${ABS:?}/agents/"; done
fi
if [ -d "$REPO/kit" ]; then
  run cp -R "$REPO/kit/." "$KIT/"
  for w in "$REPO"/kit/workflows/*.js; do [ -e "$w" ] || continue; run cp "$w" "${ABS:?}/workflows/"; done
fi
for f in README.md IMPROVEMENTS.md; do
  if [ -f "$REPO/$f" ]; then run cp "$REPO/$f" "$KIT/$f"; else say "note: $f not found in repo (skipped)"; fi
done
if [ "$DRY" = 0 ]; then
  rm -rf "$KIT/scripts/__pycache__"
  chmod +x "$KIT"/scripts/* "$KIT"/hooks/*.sh 2>/dev/null || true
fi

# ---- hooks
if [ "$HOOKS" = 0 ]; then
  say "Hooks: skipped (--no-hooks)"
else
  HD="$KIT/hooks"
  HDE=$(printf '%s' "$HD" | sed 's/\\/\\\\/g; s/"/\\"/g')
  hk() { printf '{"type":"command","command":"%s/%s","timeout":%s}' "$HDE" "$1" "${2:-10}"; }
  OURS=$(printf '{"PreToolUse":[{"matcher":"Edit|Write|MultiEdit|NotebookEdit","hooks":[%s]},{"matcher":"Bash","hooks":[%s,%s]}],"SessionStart":[{"matcher":"startup|resume|clear|compact","hooks":[%s]}],"SubagentStop":[{"hooks":[%s]}]}' \
    "$(hk gate-guard.sh)" "$(hk deploy-guard.sh)" "$(hk isolation-guard.sh)" "$(hk session-context.sh)" "$(hk subagent-stop-check.sh 30)")
  SET="$ABS/settings.json"
  if [ "$DRY" = 1 ]; then
    say "[dry-run] would back up $SET and merge SDD hooks into it"
  else
    TS=$(date +%Y%m%d%H%M%S)
    if [ -f "$SET" ]; then cp "$SET" "$SET.bak-$TS"; say "Backup: $SET.bak-$TS"; else echo '{}' > "$SET"; fi
    if [ "$HAVE_JQ" = 1 ]; then
      jq --argjson ours "$OURS" '
        def strip: map(if (type=="object" and has("hooks") and (.hooks|type=="array"))
                       then .hooks |= map(select(((.command // "") | gsub("\\\\"; "/") | contains("/sdd-kit/hooks/")) | not))
                       else . end)
                   | map(select((type!="object") or (has("hooks")|not) or ((.hooks|type!="array")) or ((.hooks|length)>0)));
        .hooks = ((.hooks // {}) | with_entries(.value |= (if type=="array" then strip else . end))
                                 | with_entries(select((.value|type!="array") or (.value|length>0))))
        | .hooks = reduce ($ours|keys[]) as $k (.hooks; .[$k] = ((.[$k] // []) + $ours[$k]))' "$SET" > "$SET.tmp" \
        || { rm -f "$SET.tmp"; echo "error: could not merge settings.json (invalid JSON?). Original untouched." >&2; exit 1; }
      mv "$SET.tmp" "$SET"
    else
      SDD_OURS_JSON="$OURS" $PY "$REPO/kit/scripts/settings_merge.py" "$SET" install \
        || { echo "error: could not merge settings.json (invalid JSON?)" >&2; exit 1; }
    fi
    say "Hooks merged into $SET"
  fi
fi
say "Done. Restart Claude Code (or open /hooks) to load hooks. Try /sdd in a project folder."
