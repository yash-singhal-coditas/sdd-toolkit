#!/usr/bin/env bash
# SDD toolkit test-suite. Usage: tests/run_tests.sh
ROOT=$(cd "$(dirname "$0")/.." && pwd)
S="$ROOT/kit/scripts"
H="$ROOT/kit/hooks"
FX="$ROOT/tests/fixtures"
PYBIN=python3; command -v python3 >/dev/null 2>&1 || PYBIN=python
TMP=$(mktemp -d 2>/dev/null || mktemp -d -t sddtest)
trap 'rm -rf "${TMP:?}"' EXIT
PASS=0; FAIL=0
unset SDD_GUARD_OFF VIRTUAL_ENV

ok()   { PASS=$((PASS+1)); }
bad()  { FAIL=$((FAIL+1)); echo "FAIL: $1"; [ -n "$2" ] && echo "      $2"; }
# expect <rc> <desc> <dir> <cmd...>
expect() {
  local want="$1" desc="$2" dir="$3"; shift 3
  local out rc
  out=$(cd "$dir" && "$@" 2>&1); rc=$?
  if [ "$rc" = "$want" ]; then ok; else bad "$desc (rc=$rc want $want)" "$(printf '%s' "$out" | head -5)"; fi
}
# contains <desc> <needle> <text>
contains() { case "$3" in *"$2"*) ok ;; *) bad "$1" "missing '$2' in: $(printf '%s' "$3" | head -3)" ;; esac; }
copyfx() { rm -rf "${TMP:?}/$2"; cp -R "$FX/$1" "$TMP/$2"; echo "$TMP/$2"; }
sp() { "$PYBIN" "$S/$1" "${@:2}"; }

echo "== scripts: state.py"
P="$TMP/st"; mkdir -p "$P"
expect 0 "state init" "$P" "$PYBIN" "$S/state.py" init --name demo --size large --kind brownfield --modules auth:auth,billing:BILL
expect 1 "state init refuses overwrite" "$P" "$PYBIN" "$S/state.py" init --name demo
expect 0 "state init --force" "$P" "$PYBIN" "$S/state.py" init --name demo2 --size small --kind greenfield --force
expect 2 "state init bad modules" "$P" "$PYBIN" "$S/state.py" init --name x --modules foo --force
(cd "$P" && "$PYBIN" "$S/state.py" init --name demo --size large --kind brownfield --modules auth:auth,billing:BILL --force >/dev/null)
v=$(cd "$P" && sp state.py get project.modules); contains "modules shape" '[{"slug":"auth","code":"AUTH"},{"slug":"billing","code":"BILL"}]' "$v"
v=$(cd "$P" && sp state.py get gates.specs.status); [ "$v" = "PENDING" ] && ok || bad "get scalar bare" "$v"
v=$(cd "$P" && sp state.py get gates.specs.approved_by); [ "$v" = "null" ] && ok || bad "get null" "$v"
v=$(cd "$P" && sp state.py get stack.decided); [ "$v" = "false" ] && ok || bad "get bool" "$v"
v=$(cd "$P" && sp state.py get build.setup_command); [ "$v" = "null" ] && ok || bad "setup_command default null" "$v"
v=$(cd "$P" && sp state.py get gates.specs); contains "get object compact" '{"status":"PENDING"' "$v"
expect 0 "set whole object" "$P" "$PYBIN" "$S/state.py" set gates.specs '{"status":"APPROVED","approved_by":"u","approved_at":"2026-01-01","version":"1.0.0"}'
v=$(cd "$P" && sp state.py get gates.specs.status); [ "$v" = "APPROVED" ] && ok || bad "set object then get" "$v"
expect 0 "set string fallback" "$P" "$PYBIN" "$S/state.py" set stack.summary 'Python + FastAPI'
expect 0 "set build cmd" "$P" "$PYBIN" "$S/state.py" set build.setup_command '"python -m venv .venv"'
expect 0 "phase valid" "$P" "$PYBIN" "$S/state.py" phase build
expect 2 "phase invalid" "$P" "$PYBIN" "$S/state.py" phase nonsense
expect 2 "state no args" "$P" "$PYBIN" "$S/state.py"
n=$(cd "$P" && sp state.py summary | wc -l | tr -d ' '); [ "$n" -le 6 ] && ok || bad "summary <=6 lines" "$n"
expect 2 "state outside project" "$TMP" "$PYBIN" "$S/state.py" get phase

echo "== scripts: small-ok"
P=$(copyfx small-ok small-ok)
expect 0 "gate specs small-ok" "$P" "$PYBIN" "$S/gate.py" specs
expect 0 "gate specs --report" "$P" "$PYBIN" "$S/gate.py" specs --report
expect 0 "trace small-ok" "$P" "$PYBIN" "$S/trace.py"
expect 0 "trace --write" "$P" "$PYBIN" "$S/trace.py" --write
grep -q "REQ-001 | US-001 | AC-001-01 | TASK-001 | TEST-001" "$P/specs/traceability.md" && ok || bad "traceability matrix row"
expect 0 "tasks waves" "$P" "$PYBIN" "$S/tasks.py" waves
expect 0 "check_markers" "$P" "$PYBIN" "$S/check_markers.py"
expect 0 "check_markers dir" "$P" "$PYBIN" "$S/check_markers.py" specs
expect 0 "check_markers file" "$P" "$PYBIN" "$S/check_markers.py" specs/00-vision.md
expect 0 "frontmatter check" "$P" "$PYBIN" "$S/frontmatter.py" check
expect 0 "frontmatter check dir" "$P" "$PYBIN" "$S/frontmatter.py" check specs
for a in discovery requirements design plan; do expect 0 "coverage $a" "$P" "$PYBIN" "$S/coverage.py" $a; done
expect 1 "coverage release (no docs)" "$P" "$PYBIN" "$S/coverage.py" release
expect 1 "coverage all" "$P" "$PYBIN" "$S/coverage.py" all
expect 2 "coverage bad area" "$P" "$PYBIN" "$S/coverage.py" nope
expect 0 "index.py" "$P" "$PYBIN" "$S/index.py"
grep -q "| vision | specs/00-vision.md | DRAFT" "$P/specs/INDEX.md" && ok || bad "INDEX content"
expect 1 "ac_tests small-ok (no code)" "$P" "$PYBIN" "$S/ac_tests.py"
expect 0 "metrics add" "$P" "$PYBIN" "$S/metrics.py" add build tasks_done 2
grep -q tasks_done "$P/.sdd/metrics.json" && ok || bad "metrics file"
out=$(cd "$P" && sp trace.py --impact AC-001-01); contains "impact upstream" "US-001" "$out"; contains "impact docs" "specs/08-tasks.md" "$out"
out=$(cd "$P" && sp tasks.py next --json); contains "next --json" '"TASK-001"' "$out"
case "$out" in *TASK-002*) bad "next should only list wave 1" ;; *) ok ;; esac
expect 0 "tasks set-status" "$P" "$PYBIN" "$S/tasks.py" set-status TASK-001 done
out=$(cd "$P" && sp tasks.py next --json); contains "next after done" '"TASK-002"' "$out"
expect 2 "tasks set-status bad status" "$P" "$PYBIN" "$S/tasks.py" set-status TASK-001 nope
out=$(cd "$P" && sp state.py summary); contains "summary progress" "tasks 1/2 done" "$out"
# frontmatter write operations
expect 2 "set-status APPROVED needs --by" "$P" "$PYBIN" "$S/frontmatter.py" set-status APPROVED specs/00-vision.md
expect 0 "set-status IN_REVIEW" "$P" "$PYBIN" "$S/frontmatter.py" set-status IN_REVIEW specs/00-vision.md
grep -q "^status: IN_REVIEW" "$P/specs/00-vision.md" && ok || bad "status written"
expect 0 "set-status APPROVED --by" "$P" "$PYBIN" "$S/frontmatter.py" set-status APPROVED specs/00-vision.md --by alice
grep -q "^approved_by: alice" "$P/specs/00-vision.md" && grep -q "^approved_at: 20" "$P/specs/00-vision.md" && ok || bad "approved_by/at filled"
expect 0 "frontmatter still valid" "$P" "$PYBIN" "$S/frontmatter.py" check
expect 2 "set-status invalid" "$P" "$PYBIN" "$S/frontmatter.py" set-status BOGUS specs/00-vision.md
expect 0 "bump minor" "$P" "$PYBIN" "$S/frontmatter.py" bump minor specs/00-vision.md
grep -q "^version: 0.2.0" "$P/specs/00-vision.md" && ok || bad "version bumped"
expect 0 "set-status all in scope" "$P" "$PYBIN" "$S/frontmatter.py" set-status IN_REVIEW
grep -q "^approved_by: null" "$P/specs/00-vision.md" && ok || bad "approved_by cleared on re-open"

echo "== scripts: failing fixtures"
P=$(copyfx small-markers sm)
expect 1 "check_markers small-markers" "$P" "$PYBIN" "$S/check_markers.py"
expect 1 "gate specs small-markers" "$P" "$PYBIN" "$S/gate.py" specs
out=$(cd "$P" && sp check_markers.py); contains "marker NEEDS" "NEEDS_CLARIFICATION" "$out"; contains "marker UNCONFIRMED" "UNCONFIRMED" "$out"; contains "marker open Q" "OPEN_QUESTION" "$out"
P=$(copyfx small-orphans so)
expect 1 "trace small-orphans" "$P" "$PYBIN" "$S/trace.py"
out=$(cd "$P" && sp trace.py); contains "orphan REQ" "REQ-002 is not traced" "$out"; contains "undefined ref" "undefined AC-009-01" "$out"
expect 1 "gate specs small-orphans" "$P" "$PYBIN" "$S/gate.py" specs
P=$(copyfx small-ac-no-test sa)
expect 1 "trace small-ac-no-test" "$P" "$PYBIN" "$S/trace.py"
out=$(cd "$P" && sp trace.py); contains "AC without test" "AC-001-02 is not verified" "$out"
expect 1 "gate specs small-ac-no-test" "$P" "$PYBIN" "$S/gate.py" specs
# task DAG errors
P=$(copyfx small-ok dag)
sed 's/^- Depends on: none/- Depends on: TASK-002/' "$P/specs/08-tasks.md" > "$P/t" && mv "$P/t" "$P/specs/08-tasks.md"
expect 1 "tasks waves: cycle / later-wave dep" "$P" "$PYBIN" "$S/tasks.py" waves
P=$(copyfx small-ok dag2)
sed 's/^- Wave: 2/- Wave: 1/; s#src/api/validate.ts#src/api/todos.ts#' "$P/specs/08-tasks.md" > "$P/t" && mv "$P/t" "$P/specs/08-tasks.md"
out=$(cd "$P" && sp tasks.py waves); contains "same-wave file conflict / dep not earlier" "ERROR" "$out"
P=$(copyfx small-ok dag3)
sed 's/Depends on: none/Depends on: TASK-009/' "$P/specs/08-tasks.md" > "$P/t" && mv "$P/t" "$P/specs/08-tasks.md"
out=$(cd "$P" && sp tasks.py waves); contains "missing dependency" "does not exist" "$out"
P=$(copyfx small-ok dag4)
sed 's/^- Depends on: TASK-001/- Depends on: none/; s/^- Wave: 2/- Wave: 1/; s#src/api/validate.ts#src/api/todos.ts#' "$P/specs/08-tasks.md" > "$P/t" && mv "$P/t" "$P/specs/08-tasks.md"
out=$(cd "$P" && sp tasks.py waves); contains "shared file in a wave" "both touch" "$out"

echo "== scripts: large-ok + release + templates"
P=$(copyfx large-ok lg)
expect 0 "gate specs large-ok" "$P" "$PYBIN" "$S/gate.py" specs
expect 0 "coverage design (large)" "$P" "$PYBIN" "$S/coverage.py" design
expect 0 "trace large-ok" "$P" "$PYBIN" "$S/trace.py"
expect 0 "tasks waves large" "$P" "$PYBIN" "$S/tasks.py" waves
mv "$P/specs/modules/auth/api.md" "$P/specs/modules/auth/api.md.bak"
expect 1 "coverage fails when module doc missing" "$P" "$PYBIN" "$S/coverage.py" design
mv "$P/specs/modules/auth/api.md.bak" "$P/specs/modules/auth/api.md"
printf '\nN/A: threat_model — internal tool, user confirmed 2026-01-01\n' >> "$P/specs/00-project/architecture.md"
sed -i.bak 's/^## Threat Model/## Zzz/' "$P/specs/00-project/architecture.md"; rm -f "$P/specs/00-project/architecture.md.bak"
expect 0 "coverage honours N/A line" "$P" "$PYBIN" "$S/coverage.py" design
P=$(copyfx small-release-ok rel)
expect 0 "gate release small-release-ok" "$P" "$PYBIN" "$S/gate.py" release
expect 0 "gate specs small-release-ok" "$P" "$PYBIN" "$S/gate.py" specs
expect 0 "ac_tests small-release-ok" "$P" "$PYBIN" "$S/ac_tests.py"
expect 0 "coverage release" "$P" "$PYBIN" "$S/coverage.py" release
(cd "$P" && sp state.py set gates.specs.status '"PENDING"' >/dev/null)
expect 1 "gate release needs specs APPROVED" "$P" "$PYBIN" "$S/gate.py" release
(cd "$P" && sp state.py set gates.specs.status '"APPROVED"' >/dev/null)
sed -i.bak 's/| F-2 | major | missing index | resolved |/| F-2 | major | missing index | open |/' "$P/specs/reviews/review-001.md"; rm -f "$P/specs/reviews/review-001.md.bak"
expect 1 "gate release: open major finding" "$P" "$PYBIN" "$S/gate.py" release
sed -i.bak 's/| F-2 | major | missing index | open |/| F-2 | blocker | missing index | resolved |/' "$P/specs/reviews/review-001.md"; rm -f "$P/specs/reviews/review-001.md.bak"
expect 0 "gate release: resolved blocker ok" "$P" "$PYBIN" "$S/gate.py" release
(cd "$P" && sp tasks.py set-status TASK-002 in_progress >/dev/null)
expect 1 "gate release: task not done" "$P" "$PYBIN" "$S/gate.py" release
# release markers
P=$(copyfx small-release-ok rel2)
sed -i.bak 's/GitHub Actions./GitHub Actions [NEEDS CLARIFICATION: runner?]/' "$P/specs/09-release.md"; rm -f "$P/specs/09-release.md.bak"
expect 1 "gate release: marker in release doc" "$P" "$PYBIN" "$S/gate.py" release
# spec gate must not be blocked by release docs
expect 0 "gate specs ignores release-doc markers" "$P" "$PYBIN" "$S/gate.py" specs
# raw templates must fail the gate
P="$TMP/tpl"; mkdir -p "$P/specs"
(cd "$P" && sp state.py init --name tpl --size small >/dev/null)
cp "$ROOT"/kit/templates/small/*.md "$P/specs/" 2>/dev/null
for f in "$ROOT"/kit/templates/common/*.md; do b=$(basename "$f"); case "$b" in INDEX.md) ;; *) cp "$f" "$P/specs/$b" ;; esac; done
expect 1 "gate specs FAILS on raw templates" "$P" "$PYBIN" "$S/gate.py" specs
out=$(cd "$P" && sp check_markers.py); contains "placeholders reported" "PLACEHOLDER" "$out"
# comments are ignored
P=$(copyfx small-ok cm)
printf '\n<!-- Guidance: use [NEEDS CLARIFICATION: x] and {{FOO}} here; REQ-999 -->\n' >> "$P/specs/00-vision.md"
expect 0 "markers/IDs in HTML comments ignored" "$P" "$PYBIN" "$S/gate.py" specs
# sources/reviews/changes skipped
mkdir -p "$P/specs/sources" "$P/specs/changes"
printf '[NEEDS CLARIFICATION: raw]\nREQ-777 {{X}}\n' > "$P/specs/sources/a.facts.md"
printf 'no front matter REQ-778\n' > "$P/specs/changes/CR-001.md"
expect 0 "sources/changes skipped" "$P" "$PYBIN" "$S/gate.py" specs

echo "== scripts: scope_check (git)"
P=$(copyfx small-ok git)
(cd "$P" && git init -q . && git config user.email t@t && git config user.name t && git checkout -q -b main 2>/dev/null; git add -A && git commit -q -m init)
mkdir -p "$P/src/api"
echo a > "$P/src/api/todos.ts"; echo b > "$P/src/api/todos.test.ts"; echo c > "$P/package-lock.json"
expect 0 "scope_check in scope" "$P" "$PYBIN" "$S/scope_check.py" TASK-001
echo d > "$P/src/other.ts"
expect 1 "scope_check out of scope" "$P" "$PYBIN" "$S/scope_check.py" TASK-001
out=$(cd "$P" && sp scope_check.py TASK-001 --json); contains "scope json" '"src/other.ts"' "$out"
expect 2 "scope_check unknown task" "$P" "$PYBIN" "$S/scope_check.py" TASK-099
echo e > "$P/src/api/validate.ts"
sed -i.bak 's/^- Wave: 2/- Wave: 1/; s/^- Depends on: TASK-001/- Depends on: none/' "$P/specs/08-tasks.md"; rm -f "$P/specs/08-tasks.md.bak"
out=$(cd "$P" && sp scope_check.py TASK-001); contains "sibling files tolerated" "belongs to TASK-002" "$out"

echo "== hooks"
mkjson() { # event-json builders
  jq -cn --arg cwd "$1" --arg tool "$2" --arg k "$3" --arg v "$4" '{cwd:$cwd,tool_name:$tool,tool_input:{($k):$v}}'
}
hookrc() { # hookrc <script> <json> [env...]
  local sc="$1" js="$2"; shift 2
  printf '%s' "$js" | env "$@" bash "$H/$sc" >/dev/null 2>"$TMP/hook.err"; echo $?
}
chk() { # chk <desc> <want> <got>
  if [ "$2" = "$3" ]; then ok; else bad "$1 (rc=$3 want $2)" "$(head -3 "$TMP/hook.err")"; fi
}
P=$(copyfx small-ok hk)
mkdir -p "$P/sub/dir"
chk "gate-guard: src before approval blocked" 2 "$(hookrc gate-guard.sh "$(mkjson "$P" Write file_path "$P/src/app.ts")")"
contains "gate-guard reason" "SDD: specs not approved" "$(cat "$TMP/hook.err")"
chk "gate-guard: relative src blocked" 2 "$(hookrc gate-guard.sh "$(mkjson "$P" Edit file_path "src/app.ts")")"
chk "gate-guard: specs allowed" 0 "$(hookrc gate-guard.sh "$(mkjson "$P" Write file_path "$P/specs/01-requirements.md")")"
chk "gate-guard: specs/sources allowed" 0 "$(hookrc gate-guard.sh "$(mkjson "$P" Write file_path "$P/specs/sources/x.txt")")"
chk "gate-guard: .sdd/sync allowed" 0 "$(hookrc gate-guard.sh "$(mkjson "$P" Write file_path "$P/.sdd/sync/map.json")")"
chk "gate-guard: README allowed" 0 "$(hookrc gate-guard.sh "$(mkjson "$P" Write file_path "$P/README.md")")"
chk "gate-guard: ../ escape blocked" 2 "$(hookrc gate-guard.sh "$(mkjson "$P" Write file_path "$P/specs/../src/x.ts")")"
chk "gate-guard: outside project allowed" 0 "$(hookrc gate-guard.sh "$(mkjson "$P" Write file_path "/tmp/elsewhere.txt")")"
chk "gate-guard: notebook path blocked" 2 "$(hookrc gate-guard.sh "$(jq -cn --arg c "$P" --arg p "$P/nb/a.ipynb" '{cwd:$c,tool_name:"NotebookEdit",tool_input:{notebook_path:$p}}')")"
chk "gate-guard: cwd in subdir finds root" 2 "$(hookrc gate-guard.sh "$(mkjson "$P/sub/dir" Write file_path "src/a.ts")")"
chk "gate-guard: no project -> allow" 0 "$(hookrc gate-guard.sh "$(mkjson "$TMP" Write file_path "$TMP/src/a.ts")")"
chk "gate-guard: SDD_GUARD_OFF allows" 0 "$(hookrc gate-guard.sh "$(mkjson "$P" Write file_path "$P/src/app.ts")" SDD_GUARD_OFF=1)"
contains "guard-off warns" "SDD_GUARD_OFF" "$(cat "$TMP/hook.err")"
chk "gate-guard: garbage stdin fail-open" 0 "$(hookrc gate-guard.sh 'not json')"
# backslash / drive-letter normalisation
bsl=$(printf '%s' "$P/src/win.ts" | tr '/' '\\')
chk "gate-guard: backslash path blocked" 2 "$(hookrc gate-guard.sh "$(jq -cn --arg c "$P" --arg p "$bsl" '{cwd:$c,tool_name:"Write",tool_input:{file_path:$p}}')")"
bslsp=$(printf '%s' "$P/specs/a.md" | tr '/' '\\')
chk "gate-guard: backslash specs path allowed" 0 "$(hookrc gate-guard.sh "$(jq -cn --arg c "$P" --arg p "$bslsp" '{cwd:$c,tool_name:"Write",tool_input:{file_path:$p}}')")"
out=$(bash -c ". '$H/_lib.sh'; sdd_unixpath 'C:\\proj\\src\\a.ts'"); [ "$out" = "/c/proj/src/a.ts" ] && ok || bad "sdd_unixpath drive letter" "$out"
out=$(bash -c ". '$H/_lib.sh'; sdd_unixpath 'D:/Work/x'"); [ "$out" = "/d/Work/x" ] && ok || bad "sdd_unixpath D:/" "$out"
out=$(bash -c ". '$H/_lib.sh'; sdd_normpath /c/proj/src/../a/./b"); [ "$out" = "/c/proj/a/b" ] && ok || bad "sdd_normpath" "$out"
# fake Windows-style project: root contains drive path via env-mapped dir
mkdir -p "$TMP/c/proj/.sdd" "$TMP/c/proj/src"; cp "$P/.sdd/state.json" "$TMP/c/proj/.sdd/"
out=$(bash -c ". '$H/_lib.sh'; sdd_find_root '$(printf '%s' "$TMP/c/proj" | tr '/' '\\')'"); [ "$out" = "$TMP/c/proj" ] && ok || bad "find_root with backslashes" "$out"
# without jq (python fallback)
if command -v "$PYBIN" >/dev/null 2>&1; then
  mkdir -p "$TMP/nojq"; printf '#!/bin/sh\nexit 127\n' > "$TMP/nojq/jq"
  # hide jq by a PATH containing only essentials + python
  NP="$TMP/nojqbin"; mkdir -p "$NP"; for t in bash env cat sed grep tr paste head dirname basename uname python3 python git sh printf; do p=$(command -v $t 2>/dev/null) && ln -sf "$p" "$NP/$t"; done
  rcx=$(printf '%s' "$(mkjson "$P" Write file_path "$P/src/app.ts")" | env PATH="$NP" bash "$H/gate-guard.sh" >/dev/null 2>&1; echo $?)
  [ "$rcx" = 2 ] && ok || bad "gate-guard works without jq (rc=$rcx)"
fi

# approval flips the guard
(cd "$P" && sp state.py set gates.specs.status '"APPROVED"' >/dev/null)
chk "gate-guard: src after approval allowed" 0 "$(hookrc gate-guard.sh "$(mkjson "$P" Write file_path "$P/src/app.ts")")"

P=$(copyfx small-ok hk2)
(cd "$P" && git init -q . && git config user.email t@t && git config user.name t && git checkout -q -b main 2>/dev/null; git add -A && git commit -q -m init)
for c in "terraform apply -auto-approve" "cd infra && terraform destroy" "kubectl apply -f x.yaml" "helm upgrade app ./chart" "gh workflow run deploy.yml" \
         "gh release create v1" "vercel --prod" "netlify deploy --prod" "fly deploy" "railway up" "sls deploy" "serverless deploy" \
         "aws cloudformation deploy --stack x" "aws s3 sync ./dist s3://my-prod-bucket" "gcloud run deploy svc" "az webapp deploy --name x" \
         "firebase deploy" "docker push img:1" "npm publish" "twine upload dist/*" "cargo publish" "pulumi up -y" \
         "git push origin main" "git push" "git push --force origin main" "git push origin HEAD:main" "git push -f origin feature:main"; do
  chk "deploy-guard blocks: $c" 2 "$(hookrc deploy-guard.sh "$(mkjson "$P" Bash command "$c")")"
done
contains "deploy-guard reason" "release not approved" "$(cat "$TMP/hook.err")"
for c in "ls -la" "terraform plan" "kubectl get pods" "npm test" "git status" "git push origin feature/x" "git commit -m done" "docker build ." "echo hi | grep apply"; do
  chk "deploy-guard allows: $c" 0 "$(hookrc deploy-guard.sh "$(mkjson "$P" Bash command "$c")")"
done
chk "deploy-guard: SDD_GUARD_OFF" 0 "$(hookrc deploy-guard.sh "$(mkjson "$P" Bash command "terraform apply")" SDD_GUARD_OFF=1)"
chk "deploy-guard: no project" 0 "$(hookrc deploy-guard.sh "$(mkjson "$TMP" Bash command "terraform apply")")"
echo '(^|[;&|[:space:]])mycustomdeploy([[:space:]]|$)' > "$P/.sdd/deploy-patterns.txt"
chk "deploy-guard: project-local pattern" 2 "$(hookrc deploy-guard.sh "$(mkjson "$P" Bash command "mycustomdeploy now")")"
(cd "$P" && sp state.py set gates.release.status '"APPROVED"' >/dev/null)
chk "deploy-guard: allowed after release approval" 0 "$(hookrc deploy-guard.sh "$(mkjson "$P" Bash command "terraform apply")")"
chk "deploy-guard: push allowed after approval" 0 "$(hookrc deploy-guard.sh "$(mkjson "$P" Bash command "git push origin main")")"

# isolation-guard (independent of gates)
P=$(copyfx small-ok hk3)
for c in "npm i -g typescript" "npm install -g eslint" "npm install --global x" "sudo pip install x" "pip install --user x" "pip install requests" \
         "pip3 install -r requirements.txt" "python -m pip install x" "cd app && pip install x" "yarn global add x" "pnpm add -g x" "sudo apt install jq" "brew install jq"; do
  chk "isolation blocks: $c" 2 "$(hookrc isolation-guard.sh "$(mkjson "$P" Bash command "$c")")"
done
contains "isolation reason" "install dependencies into the project" "$(cat "$TMP/hook.err")"
for c in "npm install" "npm ci" "npx tsc" "PLAYWRIGHT_BROWSERS_PATH=0 npx playwright install chromium" "npx playwright install" ".venv/bin/pip install -r r.txt" \
         "./.venv/Scripts/pip install x" ".venv/bin/python -m pip install x" "python -m venv .venv" "uv pip install x" "source .venv/bin/activate && pip install x" "pip list" "npm run build"; do
  chk "isolation allows: $c" 0 "$(hookrc isolation-guard.sh "$(mkjson "$P" Bash command "$c")")"
done
chk "isolation: pip install with VIRTUAL_ENV" 0 "$(hookrc isolation-guard.sh "$(mkjson "$P" Bash command "pip install x")" VIRTUAL_ENV=/x/.venv)"
chk "isolation: --user blocked even in venv" 2 "$(hookrc isolation-guard.sh "$(mkjson "$P" Bash command "pip install --user x")" VIRTUAL_ENV=/x/.venv)"
chk "isolation: no project -> allow" 0 "$(hookrc isolation-guard.sh "$(mkjson "$TMP" Bash command "npm i -g x")")"
chk "isolation: SDD_GUARD_OFF" 0 "$(hookrc isolation-guard.sh "$(mkjson "$P" Bash command "npm i -g x")" SDD_GUARD_OFF=1)"

# session-context
P=$(copyfx small-ok hk4)
out=$(printf '%s' "$(jq -cn --arg c "$P" '{cwd:$c,hook_event_name:"SessionStart"}')" | bash "$H/session-context.sh" 2>/dev/null); rc=$?
[ "$rc" = 0 ] && ok || bad "session-context rc"
contains "session-context prefix" "[SDD] Project: todo-app" "$out"
contains "session-context hint" "[SDD] Next:" "$out"
n=$(printf '%s\n' "$out" | wc -l | tr -d ' '); [ "$n" -le 6 ] && ok || bad "session-context <=6 lines" "$n"
out=$(printf '%s' "$(jq -cn --arg c "$TMP" '{cwd:$c}')" | bash "$H/session-context.sh" 2>&1); [ -z "$out" ] && ok || bad "session-context silent outside project" "$out"

# subagent-stop-check
P=$(copyfx small-ok hk5)
(cd "$P" && git init -q . && git config user.email t@t && git config user.name t && git checkout -q -b main 2>/dev/null; git add -A && git commit -q -m init)
sj() { jq -cn --arg c "$P" --arg t "$1" --arg m "$2" --argjson a "${3:-false}" '{cwd:$c,agent_type:$t,last_assistant_message:$m,stop_hook_active:$a,hook_event_name:"SubagentStop"}'; }
mkdir -p "$P/src/api"; echo x > "$P/src/api/todos.ts"
out=$(printf '%s' "$(sj sdd-backend-dev 'STATUS: done TASK-001 finished')" | bash "$H/subagent-stop-check.sh" 2>/dev/null); rc=$?
[ "$rc" = 0 ] && [ -z "$out" ] && ok || bad "subagent-stop: in-scope passes" "rc=$rc out=$out"
echo y > "$P/src/forbidden.ts"
out=$(printf '%s' "$(sj sdd-backend-dev 'STATUS: done TASK-001 finished')" | bash "$H/subagent-stop-check.sh" 2>/dev/null); rc=$?
[ "$rc" = 0 ] && ok || bad "subagent-stop rc 0 with json"
contains "subagent-stop blocks out-of-scope" '"decision":"block"' "$out"; contains "subagent-stop names file" "src/forbidden.ts" "$out"
out=$(printf '%s' "$(sj sdd-backend-dev 'TASK-001 done' true)" | bash "$H/subagent-stop-check.sh" 2>/dev/null); [ -z "$out" ] && ok || bad "stop_hook_active respected" "$out"
out=$(printf '%s' "$(sj sdd-reviewer 'TASK-001 done')" | bash "$H/subagent-stop-check.sh" 2>/dev/null); [ -z "$out" ] && ok || bad "other agent types ignored" "$out"
out=$(printf '%s' "$(sj sdd-data-engineer 'no task mentioned')" | bash "$H/subagent-stop-check.sh" 2>/dev/null); [ -z "$out" ] && ok || bad "no task id -> pass" "$out"

echo "== install / uninstall"
T="$TMP/inst/.claude"; mkdir -p "$T"
cat > "$T/settings.json" <<'EOF'
{"model":"opus","permissions":{"allow":["Bash(ls)"]},"hooks":{"PreToolUse":[{"matcher":"Bash","hooks":[{"type":"command","command":"/usr/local/bin/mine.sh"}]},{"matcher":"Bash","hooks":[{"type":"command","command":"/old/place/sdd-kit/hooks/deploy-guard.sh"}]}],"Stop":[{"hooks":[{"type":"command","command":"/x/stop.sh"}]}]}}
EOF
out=$(bash "$ROOT/install.sh" --target "$T" --dry-run 2>&1); contains "dry-run announces" "[dry-run]" "$out"
[ ! -d "$T/sdd-kit" ] && ok || bad "dry-run wrote files"
expect 0 "install.sh" "$ROOT" bash "$ROOT/install.sh" --target "$T"
for f in sdd-kit/CONTRACT.md sdd-kit/coverage-checklist.md sdd-kit/scripts/gate.py sdd-kit/scripts/sddlib.py sdd-kit/hooks/gate-guard.sh sdd-kit/hooks/_lib.sh \
         sdd-kit/hooks/deploy-patterns.txt skills/sdd/SKILL.md; do [ -f "$T/$f" ] && ok || bad "installed file missing: $f"; done
for f in "$ROOT"/IMPROVEMENTS.md "$ROOT"/README.md; do b=$(basename "$f"); if [ -f "$f" ]; then [ -f "$T/sdd-kit/$b" ] && ok || bad "$b not copied"; fi; done
[ -x "$T/sdd-kit/hooks/deploy-guard.sh" ] && [ -x "$T/sdd-kit/scripts/state.py" ] && ok || bad "exec bits"
ls "$ROOT"/kit/workflows/*.js >/dev/null 2>&1 && { [ -f "$T/workflows/$(basename "$(ls "$ROOT"/kit/workflows/*.js | head -1)")" ] && ok || bad "workflow not installed"; }
ls "$T"/settings.json.bak-* >/dev/null 2>&1 && ok || bad "settings backup"
cnt() { jq '[.hooks[][]?.hooks[]? | select(.command | contains("/sdd-kit/hooks/"))] | length' "$T/settings.json"; }
c1=$(cnt); [ "$c1" = 5 ] && ok || bad "hook count after install = 5" "$c1"
bash "$ROOT/install.sh" --target "$T" >/dev/null 2>&1
c2=$(cnt); [ "$c2" = "$c1" ] && ok || bad "idempotent install (no duplicates)" "$c1 -> $c2"
[ "$(jq -r .model "$T/settings.json")" = opus ] && [ "$(jq -r '.permissions.allow[0]' "$T/settings.json")" = "Bash(ls)" ] && ok || bad "other settings preserved"
jq -e '[.hooks.PreToolUse[].hooks[].command] | index("/usr/local/bin/mine.sh") != null' "$T/settings.json" >/dev/null && ok || bad "user hook preserved"
jq -e '[.hooks.Stop[].hooks[].command] | index("/x/stop.sh") != null' "$T/settings.json" >/dev/null && ok || bad "other events preserved"
jq -e '[.. | .command? // empty] | map(select(contains("/old/place"))) | length == 0' "$T/settings.json" >/dev/null && ok || bad "stale sdd hook removed"
jq -e '.hooks.PreToolUse | map(select(.matcher=="Edit|Write|MultiEdit|NotebookEdit")) | length == 1' "$T/settings.json" >/dev/null && ok || bad "gate-guard registered once"
for hk in gate-guard deploy-guard isolation-guard session-context subagent-stop-check; do
  grep -q "$T/sdd-kit/hooks/$hk.sh" "$T/settings.json" && ok || bad "hook registered: $hk"
done
# the installed hooks work end-to-end
P=$(copyfx small-ok inst-proj)
rc=$(printf '%s' "$(mkjson "$P" Write file_path "$P/src/x.ts")" | bash "$T/sdd-kit/hooks/gate-guard.sh" >/dev/null 2>&1; echo $?); [ "$rc" = 2 ] && ok || bad "installed gate-guard blocks (rc=$rc)"
out=$(cd "$P" && "$PYBIN" "$T/sdd-kit/scripts/gate.py" specs); rc=$?; [ "$rc" = 0 ] && ok || bad "installed gate.py runs from kit (checklist found)" "$out"
# python fallback merge (no jq)
T2="$TMP/inst2/.claude"; mkdir -p "$T2"; cp "$T/settings.json.bak-"* "$T2/settings.json" 2>/dev/null || echo '{}' > "$T2/settings.json"
SDD_NO_JQ=1 bash "$ROOT/install.sh" --target "$T2" >/dev/null 2>&1; SDD_NO_JQ=1 bash "$ROOT/install.sh" --target "$T2" >/dev/null 2>&1
c3=$(jq '[.hooks[][]?.hooks[]? | select(.command | contains("/sdd-kit/hooks/"))] | length' "$T2/settings.json"); [ "$c3" = 5 ] && ok || bad "python-fallback merge idempotent (5 hooks)" "$c3"
# --no-hooks
T3="$TMP/inst3/.claude"; mkdir -p "$T3"; echo '{"a":1}' > "$T3/settings.json"
bash "$ROOT/install.sh" --target "$T3" --no-hooks >/dev/null 2>&1
[ "$(cat "$T3/settings.json")" = '{"a":1}' ] && [ -f "$T3/sdd-kit/CONTRACT.md" ] && ok || bad "--no-hooks leaves settings alone"
# uninstall
expect 0 "uninstall.sh" "$ROOT" bash "$ROOT/uninstall.sh" --target "$T"
[ ! -e "$T/sdd-kit/CONTRACT.md" ] && [ ! -e "$T/skills/sdd" ] && ok || bad "uninstall removed files"
c4=$(jq '[.hooks[]?[]?.hooks[]? | select(.command | contains("/sdd-kit/hooks/"))] | length' "$T/settings.json"); [ "$c4" = 0 ] && ok || bad "uninstall removed hooks" "$c4"
jq -e '[.hooks.PreToolUse[].hooks[].command] | index("/usr/local/bin/mine.sh") != null' "$T/settings.json" >/dev/null && [ "$(jq -r .model "$T/settings.json")" = opus ] && ok || bad "uninstall kept user settings"
SDD_NO_JQ=1 bash "$ROOT/uninstall.sh" --target "$T2" >/dev/null 2>&1
c5=$(jq '[.hooks[]?[]?.hooks[]? | select(.command | contains("/sdd-kit/hooks/"))] | length' "$T2/settings.json"); [ "$c5" = 0 ] && ok || bad "python-fallback uninstall" "$c5"

echo
echo "passed: $PASS  failed: $FAIL"
[ "$FAIL" = 0 ]
