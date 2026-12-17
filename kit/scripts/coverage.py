#!/usr/bin/env python3
"""coverage.py <discovery|requirements|design|plan|release|all> [--json]
Checks that every item of kit/coverage-checklist.md has a heading (or an `N/A: <key> — reason` line) in its doc."""
import argparse
import json
import os
import re
import sys
from pathlib import Path
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import sddlib as L

AREAS = ["discovery", "requirements", "design", "plan", "release"]
NA_RE = re.compile(r"^\s*[-*]?\s*N/A:\s*([A-Za-z0-9_]+)\s*(?:—|–|--|-|:)\s*(.+?)\s*$")


def checklist_path():
    here = Path(__file__).resolve().parent
    for c in (here.parent / "coverage-checklist.md", Path.home() / ".claude" / "sdd-kit" / "coverage-checklist.md"):
        if c.is_file():
            return c
    L.die("SDD: coverage-checklist.md not found")


def parse_checklist(path):
    areas, cur = {}, None
    for line in L.read_text(path).splitlines():
        m = re.match(r"^##\s+(\S+)\s*$", line)
        if m:
            cur = m.group(1).lower()
            continue
        parts = [x.strip() for x in line.lstrip("- ").split("|")]
        if cur and line.startswith("- ") and len(parts) == 4:
            areas.setdefault(cur, []).append({"key": parts[0], "keywords": [k.strip().lower() for k in parts[1].split(",") if k.strip()],
                                              "small": parts[2], "large": parts[3]})
    return areas


def doc_info(p):
    text = L.read_text(p)
    _fm, raw, masked = L.doc_views(text)
    heads = []
    for l in masked:
        m = L.HEAD_RE.match(l)
        if m:
            heads.append(re.sub(r"[*`]", "", m.group(2)).lower())
    na = {}
    for l in masked:
        m = NA_RE.match(l)
        if m:
            na[m.group(1)] = m.group(2)
    return heads, na


def check_area(proj, area, items):
    res = []
    for it in items:
        target = it["small"] if proj.size == "small" else it["large"]
        if "*" in target:
            mods = proj.module_slugs()
            paths = []
            tail = target.split("*/", 1)[1]
            for m in mods:
                paths.append(proj.specs / "modules" / m / tail)
            if not paths:
                res.append({"area": area, "key": it["key"], "doc": target, "status": "missing",
                            "detail": "no modules found under specs/modules/"})
                continue
        else:
            paths = [proj.specs / target]
        for p in paths:
            rel = proj.rel(p)
            if not p.is_file():
                res.append({"area": area, "key": it["key"], "doc": rel, "status": "missing", "detail": "doc not found"})
                continue
            heads, na = doc_info(p)
            if any(k in h for h in heads for k in it["keywords"]):
                res.append({"area": area, "key": it["key"], "doc": rel, "status": "ok", "detail": ""})
            elif it["key"] in na:
                reason = na[it["key"]]
                if "UNCONFIRMED" in reason.upper() or "NEEDS CLARIFICATION" in reason.upper():
                    res.append({"area": area, "key": it["key"], "doc": rel, "status": "missing",
                                "detail": "N/A reason not confirmed"})
                else:
                    res.append({"area": area, "key": it["key"], "doc": rel, "status": "na", "detail": reason})
            else:
                res.append({"area": area, "key": it["key"], "doc": rel, "status": "missing",
                            "detail": "no heading containing: %s" % " | ".join(it["keywords"])})
    return res


def run(proj, areas):
    cl = parse_checklist(checklist_path())
    out = []
    for a in areas:
        if a not in cl:
            L.die("SDD: unknown coverage area '%s' (have: %s)" % (a, ", ".join(cl)))
        out.extend(check_area(proj, a, cl[a]))
    return out


def main():
    ap = argparse.ArgumentParser(prog="coverage.py")
    ap.add_argument("area")
    ap.add_argument("--json", action="store_true")
    try:
        a = ap.parse_args()
    except SystemExit as e:
        sys.exit(2 if e.code else 0)
    if a.area != "all" and a.area not in AREAS:
        L.die("SDD: area must be one of %s or all" % ", ".join(AREAS))
    proj = L.load_project()
    res = run(proj, AREAS if a.area == "all" else [a.area])
    bad = [r for r in res if r["status"] == "missing"]
    if a.json:
        print(json.dumps({"ok": not bad, "items": res}, indent=2))
    else:
        for r in bad:
            print("MISSING %s/%s in %s: %s" % (r["area"], r["key"], r["doc"], r["detail"]))
        n_na = sum(1 for r in res if r["status"] == "na")
        print("coverage %s: %s (%d/%d covered%s)" % (a.area, "FAIL" if bad else "ok", len(res) - len(bad), len(res),
                                                      ", %d N/A" % n_na if n_na else ""))
    sys.exit(1 if bad else 0)


if __name__ == "__main__":
    main()
