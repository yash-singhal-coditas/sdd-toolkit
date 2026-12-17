#!/usr/bin/env python3
"""tasks.py waves [--json] | next [--json] | set-status TASK-### <todo|in_progress|done|blocked>"""
import argparse
import json
import os
import re
import sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import sddlib as L


def _overlap(a, b):
    a, b = a.rstrip("/"), b.rstrip("/")
    return a == b or a.startswith(b + "/") or b.startswith(a + "/")


def validate(tasks):
    errs = []
    by = {}
    for t in tasks:
        if t["id"] in by:
            errs.append("%s: duplicate task id" % t["id"])
        by[t["id"]] = t
        if not t["wave"] or t["wave"] < 1:
            errs.append("%s: missing/invalid Wave" % t["id"])
    for t in tasks:
        for d in t["depends_on"]:
            dt = by.get(d)
            if dt is None:
                errs.append("%s: depends on %s which does not exist" % (t["id"], d))
            elif dt["wave"] and t["wave"] and dt["wave"] >= t["wave"]:
                errs.append("%s (wave %s): dependency %s is in wave %s (must be an earlier wave)" % (
                    t["id"], t["wave"], d, dt["wave"]))
    # cycles
    state = {}

    def dfs(n, path):
        state[n] = 1
        for d in by[n]["depends_on"]:
            if d not in by:
                continue
            if state.get(d) == 1:
                errs.append("dependency cycle: %s" % " -> ".join(path + [n, d]))
            elif state.get(d) is None:
                dfs(d, path + [n])
        state[n] = 2
    for n in by:
        if state.get(n) is None:
            dfs(n, [])
    # file conflicts within a wave
    waves = {}
    for t in tasks:
        waves.setdefault(t["wave"], []).append(t)
    for w, ts in waves.items():
        for i in range(len(ts)):
            for j in range(i + 1, len(ts)):
                for f1 in ts[i]["files"]:
                    for f2 in ts[j]["files"]:
                        if _overlap(f1, f2):
                            errs.append("wave %s: %s and %s both touch %s" % (w, ts[i]["id"], ts[j]["id"], f1))
    return errs


def load(proj):
    return L.tasks_of(L.parse_specs(proj))


def next_wave(tasks):
    waves = sorted(set(t["wave"] for t in tasks if t["wave"]))
    for w in waves:
        if any(t["wave"] == w and t["status"] != "done" for t in tasks):
            return w
    return None


def public(t):
    return {k: t[k] for k in ("id", "title", "owner", "complexity", "files", "implements", "status")}


def set_task_status(proj, task_id, status):
    model = L.parse_specs(proj)
    d = model.get(task_id)
    if d is None or d.type != "TASK":
        L.die("SDD: %s not found" % task_id)
    path = proj.root / d.file
    text = L.read_text(path)
    lines = text.split("\n")
    _fm, raw, masked = L.doc_views(text)
    for i in range(d.line, min(d.end, len(lines))):
        m = L.FIELD_RE.match(masked[i])
        if m and L.norm_key(m.group(2)) == "status":
            lines[i] = lines[i][:m.start(3)] + status + lines[i][m.end(3):]
            break
    else:
        cr = "\r" if lines[d.line - 1].endswith("\r") else ""
        last = d.line - 1
        for i in range(d.line, min(d.end, len(lines))):
            if L.FIELD_RE.match(masked[i]):
                last = i
        lines.insert(last + 1, "- Status: %s%s" % (status, cr))
    L.write_text(path, "\n".join(lines))


def main():
    ap = argparse.ArgumentParser(prog="tasks.py")
    sp = ap.add_subparsers(dest="cmd")
    w = sp.add_parser("waves")
    w.add_argument("--json", action="store_true")
    n = sp.add_parser("next")
    n.add_argument("--json", action="store_true")
    s = sp.add_parser("set-status")
    s.add_argument("task")
    s.add_argument("status")
    try:
        a = ap.parse_args()
    except SystemExit as e:
        sys.exit(2 if e.code else 0)
    if not a.cmd:
        ap.print_usage(sys.stderr)
        sys.exit(2)
    proj = L.load_project()
    if a.cmd == "set-status":
        if a.status not in L.TASK_STATUS:
            L.die("SDD: status must be one of %s" % "|".join(L.TASK_STATUS))
        set_task_status(proj, a.task, a.status)
        print("%s -> %s" % (a.task, a.status))
        sys.exit(0)
    tasks = load(proj)
    if a.cmd == "next":
        w = next_wave(tasks)
        sel = [public(t) for t in tasks if t["wave"] == w and t["status"] != "done"] if w else []
        if a.json:
            print(json.dumps(sel, indent=2))
        elif not tasks:
            print("no tasks defined")
        elif w is None:
            print("all tasks done")
        else:
            print("wave %s:" % w)
            for t in sel:
                print("  %s [%s] %s (%s, %s) files: %s" % (t["id"], t["status"], t["title"], t["owner"],
                                                          t["complexity"], ", ".join(t["files"])))
        sys.exit(0)
    errs = validate(tasks)
    waves = {}
    for t in tasks:
        waves.setdefault(t["wave"], []).append(t["id"])
    if a.json:
        print(json.dumps({"ok": not errs and bool(tasks), "errors": errs,
                          "waves": {str(k): v for k, v in sorted(waves.items(), key=lambda kv: kv[0] or 0)}}, indent=2))
    else:
        if not tasks:
            print("tasks: FAIL (no TASK definitions found)")
        for k, v in sorted(waves.items(), key=lambda kv: kv[0] or 0):
            print("wave %s: %s" % (k, ", ".join(v)))
        for e in errs:
            print("ERROR: %s" % e)
        print("tasks: %s (%d task%s, %d wave%s, %d error%s)" % (
            "FAIL" if errs or not tasks else "ok", len(tasks), "" if len(tasks) == 1 else "s",
            len(waves), "" if len(waves) == 1 else "s", len(errs), "" if len(errs) == 1 else "s"))
    sys.exit(1 if errs or not tasks else 0)


if __name__ == "__main__":
    main()
