#!/bin/bash
# PreToolUse Bash: dependencies must be installed into the project (.venv / local node_modules), never globally.
. "$(cd "$(dirname "$0")" && pwd)/_lib.sh" 2>/dev/null || exit 0
INPUT=$(cat)
sdd_can_json || exit 0
cwd=$(sdd_jget "$INPUT" cwd)
root=$(sdd_find_root "${cwd:-$PWD}") || exit 0
sdd_guard_off
cmd=$(sdd_jget "$INPUT" tool_input.command)
[ -n "$cmd" ] || exit 0

SEP='(^|[;&|[:space:](])'
block() {
  echo "SDD: install dependencies into the project (.venv / local node_modules), not globally" >&2
  echo "Blocked: $1" >&2
  exit 2
}
q() { printf '%s\n' "$cmd" | grep -Eq -- "$1"; }

# always global / user-site
q "${SEP}npm[[:space:]]+([^;&|]*[[:space:]])?(i|install|add)([[:space:]][^;&|]*)?[[:space:]](-g|--global)([[:space:]]|\$)" && block "npm global install"
q "${SEP}npm[[:space:]]+(-g|--global)[[:space:]]+([^;&|]*[[:space:]])?(i|install|add)([[:space:]]|\$)" && block "npm global install"
q "${SEP}yarn[[:space:]]+global[[:space:]]+(add|install)" && block "yarn global add"
q "${SEP}pnpm[[:space:]]+([^;&|]*[[:space:]])?(add|install|i)([[:space:]][^;&|]*)?[[:space:]](-g|--global)([[:space:]]|\$)" && block "pnpm global install"
q "${SEP}sudo[[:space:]]+([^;&|]*[[:space:]])?(pip3?|python3?[[:space:]]+-m[[:space:]]+pip|py[[:space:]]+-3?[[:space:]]*-m[[:space:]]+pip)([[:space:]]|\$)" && block "sudo pip"
q "${SEP}(pip3?|(python3?|py)[[:space:]]+(-3[[:space:]]+)?-m[[:space:]]+pip)[[:space:]]+install[^;&|]*(--user|--break-system-packages)" && block "pip install --user"

q "${SEP}(sudo[[:space:]]+)?(brew|apt|apt-get)[[:space:]]+install([[:space:]]|\$)" && block "system package install (ask the user first)"

# bare pip install outside a virtualenv (venv-path-prefixed commands like .venv/bin/pip do not match SEP)
cmd2=$(printf '%s' "$cmd" | sed -E 's/uv[[:space:]]+pip/uv-pip/g; s#[^[:space:];&|]*venv[^[:space:];&|]*[/\\](python[0-9.]*|pip[0-9.]*)(\.exe)?([[:space:]]+-m[[:space:]]+pip)?#VENVTOOL#g')
if [ -z "${VIRTUAL_ENV:-}" ] && ! printf '%s' "$cmd2" | grep -Eq '(^|[[:space:]/])activate([[:space:]]|$)'; then
  printf '%s\n' "$cmd2" | grep -Eq -- "${SEP}(pip3?|(python3?|py)[[:space:]]+(-3[[:space:]]+)?-m[[:space:]]+pip)[[:space:]]+install([[:space:]]|\$)" && block "pip install without an active virtualenv"
fi
exit 0
