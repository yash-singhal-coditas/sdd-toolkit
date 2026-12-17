#!/usr/bin/env python3
"""frontmatter.py check [paths|dirs] | set-status <STATUS> [paths] --by <name> | bump <patch|minor|major> paths
Options: --scope specs|release|all (default specs: all authored spec docs except release docs), --json"""
import argparse
import json
import os
import re
import sys
from pathlib import Path
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import sddlib as L

REQUIRED = ["id", "title", "status", "version", "owner_role"]
SEMVER = re.compile(r"^\d+\.\d+\.\d+$")


def scoped_docs(proj, paths, scope):
    if paths:
        return [p for p in L.expand_paths(proj, paths) if not (p.name == "CHANGELOG.md" and Path(p).parent.name == "specs")]
    docs = L.spec_docs(proj, authored_only=True)
    if scope == "all":
        return docs
    rel = scope == "release"
    return [p for p in docs if L.is_release_doc(proj, p) == rel]


def check_doc(proj, p):
    errs = []
    fm, _end, err = L.split_frontmatter(L.read_text(p))
    if fm is None:
        return [err or "missing front-matter"]
    for k in REQUIRED:
        if fm.get(k) in (None, ""):
            errs.append("missing key '%s'" % k)
    st = fm.get("status")
    if st and st not in L.STATUS_ENUM:
        errs.append("invalid status '%s' (expected %s)" % (st, "|".join(L.STATUS_ENUM)))
    v = fm.get("version")
    if v and not SEMVER.match(str(v)):
        errs.append("version '%s' is not semver" % v)
    ro = fm.get("owner_role")
    if ro and ro not in L.OWNER_ROLES:
        errs.append("invalid owner_role '%s'" % ro)
    if "depends_on" in fm and fm["depends_on"] is not None and not isinstance(fm["depends_on"], list):
        errs.append("depends_on must be a list like [a, b]")
    if st == "APPROVED":
        if not fm.get("approved_by"):
            errs.append("APPROVED but approved_by is empty")
        if not fm.get("approved_at"):
            errs.append("APPROVED but approved_at is empty")
    return errs


def check_docs(proj, docs):
    out = []
    for p in docs:
        for e in check_doc(proj, p):
            out.append({"file": proj.rel(p), "error": e})
    return out


def cmd_check(a, proj):
    res = check_docs(proj, scoped_docs(proj, a.paths, a.scope))
    if a.json:
        print(json.dumps({"ok": not res, "errors": res}, indent=2))
    else:
        for r in res:
            print("%s: %s" % (r["file"], r["error"]))
        print("frontmatter: %s (%d error%s)" % ("FAIL" if res else "ok", len(res), "" if len(res) == 1 else "s"))
    return 1 if res else 0


def cmd_set_status(a, proj):
    if a.status not in L.STATUS_ENUM:
        L.die("SDD: invalid status '%s' (expected %s)" % (a.status, "|".join(L.STATUS_ENUM)))
    upd = {"status": a.status}
    if a.status == "APPROVED":
        if not a.by:
            L.die("SDD: set-status APPROVED requires --by <name>")
        upd["approved_by"] = a.by
        upd["approved_at"] = L.today()
    elif a.status in ("DRAFT", "IN_REVIEW"):
        upd["approved_by"] = None
        upd["approved_at"] = None
    docs = scoped_docs(proj, a.paths, a.scope)
    n = 0
    rc = 0
    for p in docs:
        try:
            L.write_text(p, L.update_frontmatter(L.read_text(p), upd))
            n += 1
        except ValueError as e:
            print("%s: %s (skipped)" % (proj.rel(p), e), file=sys.stderr)
            rc = 1
    print("set %d doc(s) to %s" % (n, a.status))
    return rc


def bump_version(v, level):
    m = SEMVER.match(v or "")
    if not m:
        raise ValueError("version '%s' is not semver" % v)
    ma, mi, pa = [int(x) for x in v.split(".")]
    if level == "major":
        return "%d.0.0" % (ma + 1)
    if level == "minor":
        return "%d.%d.0" % (ma, mi + 1)
    return "%d.%d.%d" % (ma, mi, pa + 1)


def cmd_bump(a, proj):
    rc = 0
    for p in L.expand_paths(proj, a.paths):
        try:
            fm, _e, err = L.split_frontmatter(L.read_text(p))
            if fm is None:
                raise ValueError(err)
            nv = bump_version(str(fm.get("version")), a.level)
            L.write_text(p, L.update_frontmatter(L.read_text(p), {"version": nv}))
            print("%s: %s -> %s" % (proj.rel(p), fm.get("version"), nv))
        except ValueError as e:
            print("%s: %s" % (proj.rel(p), e), file=sys.stderr)
            rc = 1
    return rc


def main():
    ap = argparse.ArgumentParser(prog="frontmatter.py")
    sp = ap.add_subparsers(dest="cmd")
    c = sp.add_parser("check")
    s = sp.add_parser("set-status")
    s.add_argument("status")
    s.add_argument("--by", default=None)
    b = sp.add_parser("bump")
    b.add_argument("level", choices=["patch", "minor", "major"])
    for x in (c, s, b):
        x.add_argument("paths", nargs="*")
    for x in (c, s):
        x.add_argument("--scope", choices=["specs", "release", "all"], default="specs")
        x.add_argument("--json", action="store_true")
    try:
        a = ap.parse_args()
    except SystemExit as e:
        sys.exit(2 if e.code else 0)
    if not a.cmd:
        ap.print_usage(sys.stderr)
        sys.exit(2)
    a.json = getattr(a, "json", False)
    proj = L.load_project()
    sys.exit({"check": cmd_check, "set-status": cmd_set_status, "bump": cmd_bump}[a.cmd](a, proj))


if __name__ == "__main__":
    main()
