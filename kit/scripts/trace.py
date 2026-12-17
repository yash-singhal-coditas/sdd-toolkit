#!/usr/bin/env python3
"""trace.py [--write] [--json] [--code d1,d2|--no-code] [--require-code] [--impact ID,ID]
Builds the traceability graph from specs/ (+ AC/TEST IDs found in test code) and reports rule violations."""
import argparse
import json
import os
import re
import sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import sddlib as L

DASH = "-"


def build(proj, code_dirs=None, scan=True):
    model = L.parse_specs(proj)
    code = L.scan_code(proj, code_dirs) if scan else {}
    return model, code


def graph(model):
    """parents[id] -> set(ids) ; children[id] -> set(ids). Edge child->parent."""
    parents, children = {}, {}

    def edge(c, p):
        if c == p:
            return
        parents.setdefault(c, set()).add(p)
        children.setdefault(p, set()).add(c)
    for d in model.defs:
        if d.removed:
            continue
        if d.type == "US":
            for x in d.ids("traces"):
                edge(d.id, x)
        elif d.type == "AC":
            p = L.parent_us(d.id)
            if p:
                edge(d.id, p)
        elif d.type == "TASK":
            for x in d.ids("implements"):
                edge(d.id, x)
            for x in d.ids("depends_on"):
                edge(d.id, x)
        elif d.type == "TEST":
            for x in d.ids("verifies"):
                edge(d.id, x)
    return parents, children


def run_rules(model, code, require_code=False):
    V = []

    def v(rule, d_or_id, msg, file=None, line=None):
        if isinstance(d_or_id, L.Def):
            file, line, idv = d_or_id.file, d_or_id.line, d_or_id.id
        else:
            idv = d_or_id
        V.append({"rule": rule, "id": idv, "file": file, "line": line, "message": msg})

    # duplicates / undefined references
    for id_, ds in model.by_id.items():
        if len(ds) > 1:
            for d in ds[1:]:
                v("duplicate-id", d, "%s defined twice (also %s:%d)" % (id_, ds[0].file, ds[0].line))
    seen = set()
    for id_, f, ln, _c in model.refs:
        if id_ not in model.by_id and (id_, f, ln) not in seen:
            seen.add((id_, f, ln))
            v("undefined-ref", id_, "reference to undefined %s" % id_, f, ln)

    parents, children = graph(model)
    live = {d.id: d for d in model.defs if not d.removed}

    def kids(id_, t):
        return [c for c in children.get(id_, ()) if c in live and live[c].type == t]

    for d in model.defs:
        if d.removed:
            continue
        f = d.fields
        t = d.type
        if t == "REQ":
            if not kids(d.id, "US"):
                v("req-untraced", d, "%s is not traced by any US" % d.id)
        elif t == "NFR":
            if not (kids(d.id, "US") or kids(d.id, "TASK") or kids(d.id, "TEST")):
                v("nfr-untraced", d, "%s is not traced by any US, TASK or TEST" % d.id)
        elif t == "US":
            tr = d.ids("traces")
            if not [x for x in tr if x.split("-")[0] in ("REQ", "NFR")]:
                v("us-no-traces", d, "%s needs '- Traces:' with >=1 REQ/NFR" % d.id)
            for x in tr:
                if x.split("-")[0] not in ("REQ", "NFR"):
                    v("bad-link-type", d, "Traces must reference REQ/NFR, got %s" % x)
            pr = (f.get("priority") or "").strip().strip("*").lower()
            if not pr:
                v("us-no-priority", d, "%s needs '- Priority:' (Must/Should/Could/Won't)" % d.id)
            elif pr.split(" ")[0].strip(".,:;") not in L.PRIORITIES:
                v("us-bad-priority", d, "invalid Priority '%s'" % f.get("priority"))
            if not kids(d.id, "AC"):
                v("us-no-ac", d, "%s has no acceptance criteria" % d.id)
        elif t == "AC":
            if not (re.search(r"\bGiven\b", d.body) and re.search(r"\bWhen\b", d.body) and re.search(r"\bThen\b", d.body)):
                v("ac-no-gherkin", d, "%s needs Given/When/Then" % d.id)
            if L.parent_us(d.id) not in live:
                v("ac-no-parent", d, "%s has no parent %s" % (d.id, L.parent_us(d.id)))
            if not kids(d.id, "TASK"):
                v("ac-no-task", d, "%s is not implemented by any TASK" % d.id)
            if not (kids(d.id, "TEST") or d.id in code):
                v("ac-no-test", d, "%s is not verified by any TEST (docs) or test code" % d.id)
            elif require_code and d.id not in code:
                v("ac-no-code-test", d, "%s has no test in code" % d.id)
        elif t == "TASK":
            impl = d.ids("implements")
            infra = "infra" in (f.get("implements") or "").lower()
            if not impl and not infra:
                v("task-no-implements", d, "%s needs '- Implements:' AC/NFR ids or infra" % d.id)
            for x in impl:
                if x.split("-")[0] not in ("AC", "NFR"):
                    v("bad-link-type", d, "Implements must reference AC/NFR, got %s" % x)
            if "depends_on" not in f:
                v("task-field", d, "%s missing '- Depends on:'" % d.id)
            else:
                for x in d.ids("depends_on"):
                    if x.split("-")[0] != "TASK":
                        v("bad-link-type", d, "Depends on must reference TASK, got %s" % x)
            w = L.int_or_none(f.get("wave"))
            if w is None or w < 1:
                v("task-field", d, "%s needs integer '- Wave:' >= 1" % d.id)
            if (f.get("owner") or "").strip().lower() not in L.TASK_OWNERS:
                v("task-field", d, "%s Owner must be one of %s" % (d.id, "/".join(L.TASK_OWNERS)))
            if (f.get("complexity") or "").strip().lower() not in L.COMPLEXITY:
                v("task-field", d, "%s Complexity must be low/medium/high" % d.id)
            if not L.parse_list(f.get("files", "")):
                v("task-field", d, "%s needs '- Files:'" % d.id)
            if (f.get("status") or "").strip().lower() not in L.TASK_STATUS:
                v("task-field", d, "%s Status must be one of %s" % (d.id, "/".join(L.TASK_STATUS)))
        elif t == "TEST":
            ver = d.ids("verifies")
            if not [x for x in ver if x.split("-")[0] in ("AC", "NFR")]:
                v("test-no-verifies", d, "%s needs '- Verifies:' >=1 AC/NFR" % d.id)
            for x in ver:
                if x.split("-")[0] not in ("AC", "NFR"):
                    v("bad-link-type", d, "Verifies must reference AC/NFR, got %s" % x)
            if (f.get("type") or "").strip().lower() not in L.TEST_TYPES:
                v("test-field", d, "%s Type must be one of %s" % (d.id, "/".join(L.TEST_TYPES)))
    # undefined ids inside link fields are covered by undefined-ref
    return V


def matrix_md(model, code, V):
    parents, children = graph(model)
    live = {d.id: d for d in model.defs if not d.removed}

    def kids(i, t):
        return sorted(c for c in children.get(i, ()) if c in live and live[c].type == t)

    def cell(xs):
        return ", ".join(xs) if xs else DASH
    out = ["# Traceability Matrix", "",
           "<!-- GENERATED by scripts/trace.py on %s - do not edit by hand -->" % L.today(), ""]
    out += ["## Functional: REQ > US > AC > TASK > TEST", "",
            "| REQ | US | AC | TASK | TEST |", "|---|---|---|---|---|"]
    for r in sorted((d for d in live.values() if d.type == "REQ"), key=lambda d: d.id):
        uss = kids(r.id, "US")
        if not uss:
            out.append("| %s | %s | %s | %s | %s |" % (r.id, DASH, DASH, DASH, DASH))
        for u in uss:
            acs = kids(u, "AC")
            if not acs:
                out.append("| %s | %s | %s | %s | %s |" % (r.id, u, DASH, DASH, DASH))
            for ac in acs:
                tests = kids(ac, "TEST")
                if ac in code:
                    tests = tests + ["code"]
                out.append("| %s | %s | %s | %s | %s |" % (r.id, u, ac, cell(kids(ac, "TASK")), cell(tests)))
    out += ["", "## Non-functional: NFR > US/TASK/TEST", "", "| NFR | US | TASK | TEST |", "|---|---|---|---|"]
    for n in sorted((d for d in live.values() if d.type == "NFR"), key=lambda d: d.id):
        out.append("| %s | %s | %s | %s |" % (n.id, cell(kids(n.id, "US")), cell(kids(n.id, "TASK")),
                                              cell(kids(n.id, "TEST"))))
    out += ["", "## Gaps", ""]
    if V:
        out += ["- [%s] %s" % (x["rule"], x["message"]) for x in V]
    else:
        out.append("None")
    out.append("")
    return "\n".join(out)


def closure(start, rel):
    seen, stack = set(), list(start)
    while stack:
        x = stack.pop()
        for y in rel.get(x, ()):
            if y not in seen:
                seen.add(y)
                stack.append(y)
    return seen


def impact(model, ids):
    parents, children = graph(model)
    seeds = set(ids)
    up = closure(seeds, parents) - seeds
    down = closure(seeds, children) - seeds
    related = seeds | up | down
    docs = {}

    def add(f, why):
        docs.setdefault(f, set()).add(why)
    for i in related:
        d = model.get(i)
        if d:
            add(d.file, "defines " + i)
    for id_, f, ln, _c in model.refs:
        if id_ in related:
            add(f, "mentions " + id_)
    missing = sorted(i for i in seeds if i not in model.by_id)
    return {"ids": sorted(seeds), "undefined": missing,
            "upstream": sorted(up), "downstream": sorted(down),
            "docs": {k: sorted(v) for k, v in sorted(docs.items())}}


def main():
    ap = argparse.ArgumentParser(prog="trace.py")
    ap.add_argument("--write", action="store_true")
    ap.add_argument("--json", action="store_true")
    ap.add_argument("--code", default=",".join(L.DEFAULT_CODE_DIRS))
    ap.add_argument("--no-code", action="store_true")
    ap.add_argument("--require-code", action="store_true")
    ap.add_argument("--impact", default=None)
    try:
        a = ap.parse_args()
    except SystemExit as e:
        sys.exit(2 if e.code else 0)
    proj = L.load_project()
    if not proj.specs.is_dir():
        L.die("SDD: specs directory not found: %s" % proj.specs)
    model, code = build(proj, [x for x in a.code.split(",") if x], scan=not a.no_code)
    if a.impact:
        ids = [x.strip() for x in a.impact.split(",") if x.strip()]
        r = impact(model, ids)
        if a.json:
            print(json.dumps(r, indent=2))
        else:
            for i in r["ids"]:
                d = model.get(i)
                print("%s%s" % (i, " (%s:%d)" % (d.file, d.line) if d else " (UNDEFINED)"))
            print("upstream:   %s" % (", ".join(r["upstream"]) or "none"))
            print("downstream: %s" % (", ".join(r["downstream"]) or "none"))
            print("docs to review:")
            for f, why in r["docs"].items():
                print("  %s  (%s)" % (f, "; ".join(why[:4]) + ("; ..." if len(why) > 4 else "")))
        sys.exit(0)
    V = run_rules(model, code, a.require_code)
    if a.write:
        L.write_text(proj.specs / "traceability.md", matrix_md(model, code, V))
    if a.json:
        print(json.dumps({"ok": not V, "violations": V,
                          "counts": {t: len(model.of_type(t)) for t in ("REQ", "NFR", "US", "AC", "TASK", "TEST")}}, indent=2))
    else:
        for x in V:
            loc = "%s:%s: " % (x["file"], x["line"]) if x["file"] else ""
            print("%s[%s] %s" % (loc, x["rule"], x["message"]))
        c = {t: len(model.of_type(t)) for t in ("REQ", "NFR", "US", "AC", "TASK", "TEST")}
        print("trace: %s (%d violation%s) | %s" % ("FAIL" if V else "ok", len(V), "" if len(V) == 1 else "s",
                                                  " ".join("%s=%d" % kv for kv in c.items())))
        if a.write:
            print("wrote %s" % proj.rel(proj.specs / "traceability.md"))
    sys.exit(1 if V else 0)


if __name__ == "__main__":
    main()
