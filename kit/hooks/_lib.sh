#!/bin/bash
# Shared helpers for SDD hooks (sourced). Works in bash 3.2+ (macOS), Linux and Git Bash on Windows.
# Hooks are fail-open: any internal problem -> exit 0 (never wedge the user's session).
SDD_HOOK_DIR=$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)
SDD_KIT_DIR=$(dirname "$SDD_HOOK_DIR")
SDD_PY=""

sdd_is_windows() {
  case "$(uname -s 2>/dev/null)" in MINGW*|MSYS*|CYGWIN*) return 0 ;; esac
  return 1
}

# Find a working Python 3 (python3 -> python -> py -3). Sets SDD_PY (may contain a space: use unquoted).
sdd_find_python() {
  [ -n "$SDD_PY" ] && return 0
  local c
  for c in python3 python; do
    if command -v "$c" >/dev/null 2>&1 && "$c" -c 'import sys; sys.exit(0 if sys.version_info[0] >= 3 else 1)' >/dev/null 2>&1; then
      SDD_PY="$c"; return 0
    fi
  done
  if command -v py >/dev/null 2>&1 && py -3 -c 'pass' >/dev/null 2>&1; then
    SDD_PY="py -3"; return 0
  fi
  return 1
}

# Normalise a path to forward slashes and Git-Bash style drive letters: C:\a\b -> /c/a/b
sdd_unixpath() {
  local p="$1"
  p=$(printf '%s' "$p" | tr '\\' '/')
  case "$p" in
    [A-Za-z]:/*) p="/$(printf '%s' "${p%%:*}" | tr 'A-Z' 'a-z')${p#?:}" ;;
    [A-Za-z]:)   p="/$(printf '%s' "${p%%:*}" | tr 'A-Z' 'a-z')" ;;
  esac
  printf '%s' "$p"
}

# Lexical normalisation of an absolute unix path (collapse //, ., ..). No symlink resolution (portable).
sdd_normpath() {
  local IFS=/ part r="" out=() n
  set -f
  for part in $1; do
    case "$part" in
      ""|.) ;;
      ..) n=${#out[@]}; [ "$n" -gt 0 ] && unset "out[$((n-1))]"; out=("${out[@]}") ;;
      *) out+=("$part") ;;
    esac
  done
  set +f
  for part in "${out[@]}"; do r="$r/$part"; done
  printf '%s' "${r:-/}"
}

sdd_find_root() { # $1 = start dir (any style)
  local d
  d=$(sdd_unixpath "${1:-$PWD}")
  case "$d" in /*) ;; *) d="$PWD/$d" ;; esac
  while :; do
    [ -f "$d/.sdd/state.json" ] && { printf '%s' "$d"; return 0; }
    [ "$d" = "/" ] || [ -z "$d" ] && return 1
    d=$(dirname "$d")
  done
}

# sdd_jget '<json>' 'a.b.c'  -> raw scalar, or one array element per line; nothing when null/false/missing.
sdd_jget() {
  if command -v jq >/dev/null 2>&1; then
    local expr=".$2"
    printf '%s' "$1" | jq -r "($expr // empty) | if type==\"array\" then .[] else . end" 2>/dev/null
  elif sdd_find_python; then
    printf '%s' "$1" | $SDD_PY -c '
import json, sys
try:
    v = json.load(sys.stdin)
    for k in sys.argv[1].split("."):
        v = v[k]
except Exception:
    sys.exit(0)
if v is None or v is False:
    sys.exit(0)
if isinstance(v, list):
    for x in v:
        print(x)
elif v is True:
    print("true")
else:
    print(v)
' "$2" 2>/dev/null
  else
    return 1
  fi
}

# can we parse JSON at all?
sdd_can_json() { command -v jq >/dev/null 2>&1 || sdd_find_python; }

sdd_state() { sdd_jget "$(cat "$1/.sdd/state.json" 2>/dev/null)" "$2"; }

sdd_guard_off() {
  if [ "${SDD_GUARD_OFF:-}" = "1" ]; then
    echo "SDD: guards disabled (SDD_GUARD_OFF=1) - nothing is being enforced" >&2
    exit 0
  fi
}

# Emit {"decision":"block","reason":...} JSON
sdd_block_json() {
  if command -v jq >/dev/null 2>&1; then
    jq -cn --arg r "$1" '{decision:"block",reason:$r}'
  elif sdd_find_python; then
    $SDD_PY -c 'import json,sys; print(json.dumps({"decision":"block","reason":sys.argv[1]}))' "$1"
  fi
}

# Combine non-comment lines of pattern files into one ERE alternation
sdd_combine_patterns() {
  local f
  for f in "$@"; do [ -f "$f" ] && cat "$f"; done | tr -d '\r' | grep -Ev '^[[:space:]]*(#|$)' | paste -sd'|' -
}
