#!/usr/bin/env python3
"""gate.py specs|release [--report] [--json]
specs  : markers + frontmatter + trace rules + coverage(discovery,requirements,design,plan) + task waves + no open Q
release: specs gate APPROVED + coverage(release) + release-doc markers/frontmatter + all tasks done + latest review has no open blocker/major
--report prints every finding (default: first 8 per check)."""
import argparse
import json
import os
import re
import sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import sddlib as L
import check_markers
import frontmatter
import trace as tr
import coverage
import tasks as tk

CLOSED = {"resolved", "closed", "fixed", "done", "wontfix", "accepted", "deferred"}


def chk(name, items):
    return {"name": name, "ok": not items, "items": items}


def docs_in_scope(proj, release):
    return [p for p in L.spec_docs(proj, authored_only=True) if L.is_release_doc(proj, p) == release]


def check_review(proj):
    rdir = proj.specs / "reviews"
    files = sorted(rdir.glob("review-*.md")) if rdir.is_dir() else []
    if not files:
        return ["no specs/reviews/review-*.md found (run /sdd-review)"]
    latest = files[-1]
    bad = []
    for i, line in enumerate(L.read_text(latest).splitlines(), 1):
        if not line.strip().startswith("|"):
            continue
        cells = [c.strip().lower() for c in line.strip().strip("|").split("|")]
        if ("blocker" in cells or "major" in cells) and not (set(cells) & CLOSED):
            bad.append("%s:%d: open %s finding: %s" % (proj.rel(latest), i, "blocker" if "blocker" in cells else "major",
                                                       line.strip()[:100]))
    return bad


def gate_specs(proj):
    docs = docs_in_scope(proj, False)
    out = [chk("markers & open questions", ["%s:%d: %s: %s" % (r["file"], r["line"], r["kind"], r["text"])
                                           for r in check_markers.collect(proj, docs=docs)]),
           chk("front-matter", ["%s: %s" % (r["file"], r["error"]) for r in frontmatter.check_docs(proj, docs)])]
    model, code = tr.build(proj)
    out.append(chk("traceability", ["%s%s" % ("%s:%s: " % (v["file"], v["line"]) if v["file"] else "", v["message"])
                                   for v in tr.run_rules(model, code)]))
    cov = coverage.run(proj, ["discovery", "requirements", "design", "plan"])
    out.append(chk("coverage", ["%s/%s in %s: %s" % (r["area"], r["key"], r["doc"], r["detail"])
                               for r in cov if r["status"] == "missing"]))
    tasks = L.tasks_of(model)
    terr = tk.validate(tasks) if tasks else ["no TASK definitions found"]
    out.append(chk("task waves", terr))
    return out


def gate_release(proj):
    out = []
    st = proj.state.get("gates", {}).get("specs", {}).get("status")
    out.append(chk("specs gate approved", [] if st == "APPROVED" else ["gates.specs.status is %s (must be APPROVED)" % st]))
    docs = docs_in_scope(proj, True)
    items = []
    if not docs:
        items.append("no release docs found")
    items += ["%s:%d: %s: %s" % (r["file"], r["line"], r["kind"], r["text"]) for r in check_markers.collect(proj, docs=docs)]
    model = L.parse_specs(proj)
    items += ["%s:%d: %s" % (q["file"], q["line"], q["text"]) for q in L.open_questions(proj, model)]
    out.append(chk("release markers & open questions", items))
    out.append(chk("release front-matter", ["%s: %s" % (r["file"], r["error"]) for r in frontmatter.check_docs(proj, docs)]))
    cov = coverage.run(proj, ["release"])
    out.append(chk("coverage release", ["%s in %s: %s" % (r["key"], r["doc"], r["detail"]) for r in cov if r["status"] == "missing"]))
    tasks = L.tasks_of(model)
    notdone = ["%s is %s" % (t["id"], t["status"] or "no status") for t in tasks if t["status"] != "done"]
    out.append(chk("all tasks done", notdone if tasks else ["no TASK definitions found"]))
    out.append(chk("latest review has no open blocker/major", check_review(proj)))
    return out


def main():
    ap = argparse.ArgumentParser(prog="gate.py")
    ap.add_argument("gate", choices=["specs", "release"])
    ap.add_argument("--report", action="store_true")
    ap.add_argument("--json", action="store_true")
    try:
        a = ap.parse_args()
    except SystemExit as e:
        sys.exit(2 if e.code else 0)
    proj = L.load_project()
    checks = gate_specs(proj) if a.gate == "specs" else gate_release(proj)
    ok = all(c["ok"] for c in checks)
    if a.json:
        print(json.dumps({"gate": a.gate, "ok": ok, "checks": checks}, indent=2))
    else:
        print("SDD gate '%s': %s" % (a.gate, "PASS" if ok else "FAIL"))
        for c in checks:
            print("  [%s] %s%s" % ("ok" if c["ok"] else "FAIL", c["name"], "" if c["ok"] else " (%d)" % len(c["items"])))
            lim = None if a.report else 8
            for it in c["items"][:lim]:
                print("      - %s" % it)
            if lim and len(c["items"]) > lim:
                print("      ... %d more (use --report)" % (len(c["items"]) - lim))
    sys.exit(0 if ok else 1)


if __name__ == "__main__":
    main()
