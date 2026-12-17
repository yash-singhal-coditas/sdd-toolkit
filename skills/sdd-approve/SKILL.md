---
name: sdd-approve
description: "Approve the specs gate or release gate (user-only). Use when the user runs /sdd-approve specs, /sdd-approve release, or approves one doc id; runs the gate checks, shows what will be approved, and records approval only after explicit confirmation."
argument-hint: "specs | release | <doc-id>"
disable-model-invocation: true
allowed-tools: Bash(python3 *) Bash(git config *) Bash(date *) Read Edit Grep AskUserQuestion Agent
---

# /sdd-approve — human approval gate

Only the user triggers this. Never approve without an explicit "Approve" answer given in THIS run. Argument: `$ARGUMENTS` (`specs`, `release`, or a doc id); missing -> ask which. `S=~/.claude/sdd-kit/scripts`. Paths shown are the small layout; large projects: translate via the CONTRACT §2 path map.

## 1. Run the gate (script)
```bash
python3 ~/.claude/sdd-kit/scripts/gate.py <specs|release>
# doc id: frontmatter.py check <path>; check_markers.py <path>
```
- Exit 1: print failures grouped (markers, open Qs, traceability, coverage, front-matter), name the phase skill that fixes them, STOP. Do not offer to approve.
- Specs gate expects phase `specs-review`; release gate needs the specs gate APPROVED and phase `release-review` (gate.py checks). Other phase -> say which skill comes first, STOP.
- Specs gate only: show the verdict of `.sdd/audit.md` (written by /sdd-plan). Missing, or older than any spec doc -> re-run `Agent(subagent_type="sdd-spec-auditor", description="Spec audit", prompt="Audit specs in scope; write .sdd/audit.md. Return CONTRACT section 7 report.")` first. Blocker findings -> list them and STOP.

## 2. Show what will be approved
List docs in scope (id, version, current status) from `specs/INDEX.md`; REQ/US/AC/TASK counts (specs) or release plan summary and target environments (release); deferred questions. Remind: approval locks the docs; later edits go through `/sdd-change`.

## 3. Confirm
AskUserQuestion (one question): "Approve <scope>?" options "Not yet — I want to review more (recommended)" and "Approve". Put Approve first only if the user already said they reviewed. Anything other than Approve -> stop, offer to apply review comments.

## 4. Record (only after Approve)
```bash
NAME="$(git config user.name)"        # empty -> ask the user for their name
DATE="$(date +%F)"
python3 "$S/frontmatter.py" set-status APPROVED --scope <specs|release> --by "$NAME"   # single doc: <path> instead of --scope
python3 "$S/state.py" set gates.<g> '{"status":"APPROVED","approved_by":"'"$NAME"'","approved_at":"'"$DATE"'","version":"<version>"}'
python3 "$S/state.py" phase build        # specs gate; use deploy for release gate
python3 "$S/metrics.py" add approve <g>_approved_at "$DATE"
python3 "$S/index.py"
```
Version: specs gate `1.0.0` first time (later minor/major per CONTRACT section 4); release gate = the release version in the release doc.
Append to `specs/CHANGELOG.md`: `## <date> — <g> gate APPROVED (v<version>) by <name>` + doc list.
Single-doc approval: only set-status that doc; do not touch gates or phase.

## 5. Report (<=10 lines)
Scope, approver, version, new phase `build` (next `/sdd-build`; first run the project's `build.setup_command`, local only) or `deploy` (next `/sdd-deploy`). Recommend `/compact`.
