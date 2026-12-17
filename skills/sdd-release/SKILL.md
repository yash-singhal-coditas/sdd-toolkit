---
name: sdd-release
description: "Release preparation. Use after review passes to produce CI/CD, Dockerfile/IaC, environment and secrets plan, migration and rollback scripts, runbook, release notes and CHANGELOG, then hand the release plan to the user for approval. Never deploys."
argument-hint: "[version]"
disable-model-invocation: true
allowed-tools: Bash(python3 *) Bash(git *) Bash(gh *) Read Grep Glob Edit Write Agent AskUserQuestion
---

# /sdd-release — prepare (not perform) the release

`S="$HOME/.claude/sdd-kit/scripts"`. Checklist: `~/.claude/sdd-kit/checklists/release-checklist.md`. Nothing here deploys, publishes or pushes to protected branches. Paths shown are the small layout; large projects: translate via the CONTRACT §2 path map.

## 1. Preconditions
```bash
S="$HOME/.claude/sdd-kit/scripts"
python3 "$S/state.py" get phase            # expect release
python3 "$S/trace.py" && python3 "$S/ac_tests.py"
python3 "$S/state.py" get stack.adr        # null -> stop, decide stack (ADR) first
python3 "$S/state.py" get deploy.environments   # empty -> AskUserQuestion: environments (dev/stage/prod), targets, who deploys
python3 "$S/state.py" get build.setup_command   # CI must reuse it (project-local deps)
```
Version: from `$ARGUMENTS` or ask (semver; recommend next minor/major from CHANGELOG). Unknown hosting/registry/secret manager = ask, never assume.

## 2. Write release artifacts (parallel, ONE message)
```
Agent(subagent_type:"sdd-devops", description:"CI/CD, IaC, env, rollback, runbook",
  prompt:"Create per the stack ADR and specs/03-design.md: GitHub Actions CI (setup via the project-local setup command, lint, typecheck, test, build, audit) and a deploy workflow that REQUIRES manual trigger; Dockerfile/IaC (dependencies installed inside the image/project, never globally on hosts); per-environment config via env vars (no secrets in code); secrets plan (names, owner, rotation; values never written); DB migration + rollback scripts verified against specs/05-data.md; monitoring/alerts per design observability; post-deploy smoke checks. Fill specs/09-release.md (large: 00-project/release.md): CI/Pipeline, Infrastructure, Environments, Secrets, Rollback, Version, Monitoring; and specs/10-runbook.md (large: 00-project/runbook.md): operate, alerts, troubleshooting, rollback. Front-matter status IN_REVIEW. Unknowns -> [NEEDS CLARIFICATION] + QUESTIONS. Return CONTRACT §7 report.
  ADR: <path>   ENVS: <state deploy.environments>   SETUP CMD: <build.setup_command>   VERSION: <x.y.z>")
Agent(subagent_type:"sdd-scribe", description:"release notes + CHANGELOG",
  prompt:"From specs/CHANGELOG.md, specs/reviews/*, done TASK ids and git log, write release notes (Added/Changed/Fixed/Known issues, IDs referenced) to OUT and update specs/CHANGELOG.md (Keep-a-Changelog style). Do not edit the release doc (devops owns it). No invention: only what is in those sources.
  VERSION: <x.y.z>   SINCE: <last tag or first commit>   OUT: specs/reviews/.tmp-release-notes.md")
```
When both return: paste the notes into the `## Release Notes` section of `specs/09-release.md` (keep the tmp file for the PR body, delete it at the end). Agent QUESTIONS → AskUserQuestion (≤4, options, recommended first) → `open-questions.md`; spec-affecting answers → `/sdd-change`.

## 3. Verify (no model)
```bash
python3 "$S/coverage.py" release
python3 "$S/check_markers.py" specs/09-release.md specs/10-runbook.md   # large: 00-project/release.md runbook.md
python3 "$S/gate.py" release            # dry-run: report only; fix what fails and re-run
python3 "$S/frontmatter.py" check
```
If GitHub integration is enabled (`state.py get integrations.github.enabled`): AskUserQuestion first, then `git push -u origin sdd/build` (non-protected branch) and `gh pr create --base <default_branch> --title "Release <x.y.z>" --body-file specs/reviews/.tmp-release-notes.md`. Never push to a protected branch. Then delete the tmp notes file.

## 4. Finish
```bash
python3 "$S/frontmatter.py" set-status IN_REVIEW --scope release   # never APPROVED
python3 "$S/state.py" phase release-review
python3 "$S/index.py"
```
Summary ≤10 lines. Tell the user what to review: `specs/09-release.md`, `specs/10-runbook.md`, `.github/workflows/*`, IaC/migration/rollback files, release notes, the gate.py report. Instruct: run **`/sdd-approve release`** when satisfied (only the user approves). Recommend `/compact`.
