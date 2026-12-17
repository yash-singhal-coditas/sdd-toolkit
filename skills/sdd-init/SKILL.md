---
name: sdd-init
description: "Initialize a Spec-Driven Development project. Use when starting a new project or adopting SDD in an existing codebase (/sdd-init); detects greenfield vs brownfield, sizes the project (small vs large modular), configures integrations, and scaffolds specs/ and .sdd/. Accepts optional source documents."
argument-hint: "[project name] [source docs: .docx .pdf .txt .md ...]"
allowed-tools: Bash(python3 *) Bash(git *) Bash(ls *) Bash(pandoc *) Bash(pdftotext *) Read Write Edit Glob Grep AskUserQuestion Agent
---

# /sdd-init — project intake and scaffold

Read `~/.claude/sdd-kit/CONTRACT.md` once. Interview in the MAIN thread (AskUserQuestion, <=4 questions per call, recommended option first). Never assume; unknown -> ask or defer explicitly. `S="$HOME/.claude/sdd-kit/scripts"` (set it in every Bash call). Shell may be Git Bash on Windows: no GNU-only flags; use `python3` for file copy/replace; double-quote paths (they may contain spaces).

## 1. Pre-checks (scripts first)
```bash
test -f .sdd/state.json && python3 "$HOME/.claude/sdd-kit/scripts/state.py" summary
ls -A | head -40; git rev-parse --is-inside-work-tree 2>&1 | head -1
```
- `.sdd/state.json` exists: STOP, show summary, ask (Resume with /sdd | Re-initialize). Never overwrite silently.
- Brownfield = source code exists (src/, package.json, pyproject.toml, go.mod, pom.xml...). Else greenfield.
- Arguments that are existing file paths = source documents (section 3). The rest = project name.

## 2. Brownfield: explore in background first
```
Agent(subagent_type="sdd-explorer", run_in_background=true, description="Scan existing codebase",
  prompt="Role: read-only scan. Task: summarise stack, entry points, modules, tests, CI, infra, data stores, external integrations. Tag every fact (observed). Return CONTRACT section 7 report.
  Project root: <cwd>   OUT: specs/sources/codebase-scan.md")
```
Continue the interview while it runs; use the result to propose modules.

## 3. Source documents (if given)
Convert each to `specs/sources/<name>.txt` (kept as evidence): .txt/.md copy; .docx `pandoc -t plain` if available else python `zipfile` + strip tags from `word/document.xml`; .pdf `pdftotext -layout` if available. If no converter works, tell the user. Then one agent call per source, in ONE message:
```
Agent(subagent_type="sdd-ba-analyst", description="Extract facts from <name>",
  prompt="Role: BA. Task: extract facts to specs/sources/<name>.facts.md, each with citation [src: <file> @ <timestamp/section>]. List ambiguities, contradictions and likely transcription errors (e.g. 'permission' vs 'commission') as Q-### with 2-4 options each and P1/P2/P3 priority, in 'Questions' section; never silently correct. Return questions as QUESTIONS.
  Read: specs/sources/<name>.txt
  Write: specs/sources/<name>.facts.md")
```
Use facts to prefill name/purpose/modules proposals (as proposals, user confirms); the Q-### are asked in `/sdd-discover`.

## 4. Intake questions (batch, <=4 per call; skip what facts already answer, still confirm)
Call 1: project name, one-line purpose, kind (confirm detection), lifetime (prototype / 1-2 yrs / long-lived).
Call 2 (sizing): business areas/modules (1-2 | 3-5 | 6+), user roles, integrations count, team size.
Propose **small** vs **large** with 2-3 lines of reasoning (large when >=3 modules, or >=3 roles with distinct areas, or >=2 teams); user confirms or overrides. If large: propose module slugs + unique 2-6 letter UPPERCASE codes (e.g. auth/AUTH); user confirms.
Call 3 (integrations, multi-select): Jira project key, Confluence space (+parent page), GitHub repo (owner/name, default branch), Postman workspace id, or "Local only". Ask for each chosen value. No connector calls now.
Call 4: hosting/environments known (AWS/GCP/Azure/on-prem/other; dev/staging/prod) or "Decide during design".

## 5. Scaffold
```bash
S=$HOME/.claude/sdd-kit/scripts
python3 "$S/state.py" init --name "<name>" --size <small|large> --kind <greenfield|brownfield> --modules "auth:AUTH,billing:BILL"   # omit --modules if small
python3 "$S/state.py" set integrations.jira '{"enabled":true,"project_key":"ABC","cloud_id":null}'   # per chosen integration
```
Copy templates WITHOUT overwriting existing files, via python (portable):
```bash
python3 - <<'PY'
import os
K=os.path.expanduser("~/.claude/sdd-kit/templates"); NAME="<name>"
def fill(t,mod=None):
    t=t.replace("{{PROJECT_NAME}}",NAME)
    if mod: t=t.replace("{{MOD_SLUG}}",mod[0]).replace("{{MODULE_NAME}}",mod[1]).replace("{{MOD}}",mod[2])
    return t
def put(src,d,mod=None):
    if os.path.exists(d): return
    os.makedirs(os.path.dirname(d) or ".",exist_ok=True)
    open(d,"w",encoding="utf-8",newline="\n").write(fill(open(src,encoding="utf-8").read(),mod))
def cp(src,dst,mod=None):
    for f in os.listdir(src): put(os.path.join(src,f),os.path.join(dst,f),mod)
def common(names,dst):   # ADR.md is a template only; never copied
    for n in names: put(os.path.join(K,"common",n),os.path.join(dst,n))
os.makedirs("specs/sources",exist_ok=True)
# small: cp(K+"/small","specs"); common(["INDEX.md","CHANGELOG.md","glossary.md","open-questions.md","risks.md"],"specs"); os.makedirs("specs/decisions",exist_ok=True)
# large: cp(K+"/large/project","specs/00-project"); common(["INDEX.md","CHANGELOG.md"],"specs")
#        common(["glossary.md","open-questions.md","risks.md"],"specs/00-project"); os.makedirs("specs/00-project/decisions",exist_ok=True)
#        per module: cp(K+"/large/module","specs/modules/<slug>",("<slug>","<Module Name>","<CODE>"))
PY
```
(Uncomment/adapt the lines for the chosen size before running.) ADRs are created later from `templates/common/ADR.md` as `decisions/ADR-###-<slug>.md`. Then append to `.gitignore` if missing: `.claude/worktrees/`, `.venv/`, `node_modules/`, `.sdd/artifacts/`. Keep `specs/sources/` tracked.
Record hosting answers in the vision doc Constraints (and known environments via `state.py set deploy.environments '["dev","staging","prod"]'`) as `[CONFIRMED <date>]`, or leave `[NEEDS CLARIFICATION: hosting]` + Q entry if deferred. Dependencies are always project-local (.venv / node_modules; CONTRACT rule 8) — never suggest global installs.
Not a git repo: ask "git init now?" (Yes recommended | No); if yes `git init -b main`.

## 6. Project CLAUDE.md (ask first)
AskUserQuestion: create/overwrite `CLAUDE.md`? (Create | Append | Skip). If yes, write <=20 lines: name + purpose; "Spec-driven: start at `specs/INDEX.md`, run `/sdd` for state"; rules (no code before specs gate approved, no deploy before release gate, only the user approves, IDs per CONTRACT, ask do not assume, deps local only: .venv/node_modules); test/lint commands "decided in design".

## 7. Finish
```bash
python3 "$S/frontmatter.py" check; python3 "$S/state.py" phase discover
python3 "$S/index.py"; python3 "$S/state.py" summary
```
Print <=10 lines: name, size, modules, integrations, scan/source status, next `/sdd-discover`. Recommend `/compact`.
