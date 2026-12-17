#!/usr/bin/env python3
"""scope_check.py TASK-### [--base main] [--json] [--strict]
Compares changed files (git diff base...HEAD + uncommitted + untracked) with the task's Files list.
Allowed: listed files (exact / dir/ / glob), tests of the listed source files, lockfiles, .sdd/ and specs/.
Files claimed by other tasks in the same wave are reported but tolerated unless --strict (parallel agents)."""
import argparse
import json
import os
import re
import subprocess
import sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import sddlib as L

LOCKFILES = {"package-lock.json", "yarn.lock", "pnpm-lock.yaml", "poetry.lock", "Cargo.lock", "go.sum", "Gemfile.lock",
             "composer.lock", "uv.lock", "bun.lockb", "Pipfile.lock", "npm-shrinkwrap.json"}


def git(root, *args):
    try:
        r = subprocess.run(["git", "-C", str(root)] + list(args), stdout=subprocess.PIPE, stderr=subprocess.PIPE)
        return r.returncode, r.stdout.decode("utf-8", "replace")
    except OSError:
        return 127, ""


def changed_files(root, base):
    files = set()
    rc, out = git(root, "rev-parse", "--verify", "--quiet", base)
    if rc == 0:
        rc, out = git(root, "diff", "--name-only", "%s...HEAD" % base)
        if rc == 0:
            files.update(x for x in out.splitlines() if x)
    rc, out = git(root, "status", "--porcelain", "-z", "-uall")
    if rc == 0:
        parts = out.split("\0")
        i = 0
        while i < len(parts):
            e = parts[i]
            if len(e) > 3:
                files.add(e[3:])
                if e[0] in "RC":
                    i += 1
            i += 1
    return sorted(f.replace("\\", "/") for f in files)


def stem(name):
    n = re.sub(r"\.[^.]+$", "", name)
    n = re.sub(r"(\.test|\.spec|_test|_spec|Tests?|Spec)$", "", n)
    n = re.sub(r"^test_", "", n)
    return n


def is_test_name(name):
    return bool(re.search(r"(\.test\.|\.spec\.|_test\.|_spec\.|^test_|Tests?\.[A-Za-z]+$)", name))


def allowed(path, files, stems):
    base = path.rsplit("/", 1)[-1]
    if L.match_files(path, files):
        return True
    if base in LOCKFILES:
        return True
    if path.startswith(".sdd/") or path.startswith("specs/"):
        return True
    if is_test_name(base) and stem(base) in stems:
        return True
    return False


def main():
    ap = argparse.ArgumentParser(prog="scope_check.py")
    ap.add_argument("task")
    ap.add_argument("--base", default=None)
    ap.add_argument("--json", action="store_true")
    ap.add_argument("--strict", action="store_true")
    try:
        a = ap.parse_args()
    except SystemExit as e:
        sys.exit(2 if e.code else 0)
    proj = L.load_project(True)
    model = L.parse_specs(proj)
    tasks = L.tasks_of(model)
    t = next((x for x in tasks if x["id"] == a.task), None)
    if t is None:
        L.die("SDD: %s not found in specs" % a.task)
    rc, _o = git(proj.root, "rev-parse", "--is-inside-work-tree")
    if rc != 0:
        print("scope_check: not a git repository, skipped")
        sys.exit(0)
    base = a.base or proj.state.get("build", {}).get("base_branch") or "main"
    changed = changed_files(proj.root, base)
    files = [f.replace("\\", "/") for f in t["files"]]
    stems = set(stem(f.rsplit("/", 1)[-1]) for f in files if not is_test_name(f.rsplit("/", 1)[-1]))
    stems |= set(stem(f.rsplit("/", 1)[-1]) for f in files)
    other = {}
    for o in tasks:
        if o["id"] != t["id"] and o["wave"] == t["wave"]:
            for f in o["files"]:
                other[f.replace("\\", "/")] = o["id"]
    out, tolerated = [], []
    for c in changed:
        if allowed(c, files, stems):
            continue
        owner = next((tid for pat, tid in other.items() if L.match_files(c, [pat])), None)
        if owner and not a.strict:
            tolerated.append("%s (belongs to %s)" % (c, owner))
        else:
            out.append(c)
    if a.json:
        print(json.dumps({"task": t["id"], "ok": not out, "out_of_scope": out, "other_task_files": tolerated,
                          "allowed_files": files}, indent=2))
    else:
        for c in out:
            print("OUT OF SCOPE: %s" % c)
        for c in tolerated:
            print("note: %s" % c)
        print("scope_check %s: %s (%d changed, %d out of scope)" % (t["id"], "FAIL" if out else "ok", len(changed), len(out)))
    sys.exit(1 if out else 0)


if __name__ == "__main__":
    main()
