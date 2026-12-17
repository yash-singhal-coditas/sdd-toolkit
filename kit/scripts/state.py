#!/usr/bin/env python3
"""state.py get|set|init|phase|summary  -- read/write .sdd/state.json"""
import argparse
import copy
import json
import os
import sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import sddlib as L


def walk(state, key, create=False):
    parts = key.split(".")
    cur = state
    for p in parts[:-1]:
        if isinstance(cur, list):
            cur = cur[int(p)]
        else:
            if p not in cur or not isinstance(cur[p], (dict, list)):
                if not create:
                    raise KeyError(key)
                cur[p] = {}
            cur = cur[p]
    return cur, parts[-1]


def fmt(v):
    if v is None:
        return "null"
    if isinstance(v, bool):
        return "true" if v else "false"
    if isinstance(v, (dict, list)):
        return json.dumps(v, separators=(",", ":"), ensure_ascii=False)
    return str(v)


def cmd_get(a):
    proj = L.load_project(True)
    try:
        cur, last = walk(proj.state, a.key)
        v = cur[int(last)] if isinstance(cur, list) else cur[last]
    except (KeyError, IndexError, ValueError, TypeError):
        if a.default is None:
            print("null")
            return 1
        print(a.default)
        return 0
    print(fmt(v))
    return 0


def cmd_set(a):
    proj = L.load_project(True)
    try:
        val = json.loads(a.value)
    except ValueError:
        val = a.value
    cur, last = walk(proj.state, a.key, create=True)
    if isinstance(cur, list):
        cur[int(last)] = val
    else:
        cur[last] = val
    L.save_state(proj.root, proj.state)
    return 0


def cmd_init(a):
    root = L.find_root() or os.getcwd()
    p = L.state_path(root)
    if p.exists() and not a.force:
        L.die("SDD: .sdd/state.json already exists (use --force to overwrite)", 1)
    st = copy.deepcopy(L.DEFAULT_STATE)
    st["project"]["name"] = a.name
    st["project"]["size"] = a.size
    st["project"]["kind"] = a.kind
    mods = []
    for m in (a.modules or "").split(","):
        m = m.strip()
        if not m:
            continue
        if ":" not in m:
            L.die("SDD: --modules expects slug:CODE pairs, got '%s'" % m)
        s, c = m.split(":", 1)
        mods.append({"slug": s.strip(), "code": c.strip().upper()})
    st["project"]["modules"] = mods
    L.save_state(root, st)
    print("initialised %s" % p)
    return 0


def cmd_phase(a):
    if a.name not in L.PHASES:
        L.die("SDD: unknown phase '%s'. Valid: %s" % (a.name, ", ".join(L.PHASES)))
    proj = L.load_project(True)
    proj.state["phase"] = a.name
    L.save_state(proj.root, proj.state)
    print("phase = %s" % a.name)
    return 0


def summary_lines(proj):
    st = proj.state
    p = st.get("project", {})
    mods = ",".join(proj.module_slugs())
    lines = ["Project: %s (%s, %s)%s" % (p.get("name") or "?", p.get("size"), p.get("kind"),
                                         " modules: " + mods if mods else "")]
    g = st.get("gates", {})
    lines.append("Phase: %s | Gates: specs=%s release=%s" % (
        st.get("phase"), g.get("specs", {}).get("status"), g.get("release", {}).get("status")))
    sk = st.get("stack", {})
    lines.append("Stack: %s" % ((sk.get("summary") or "decided") if sk.get("decided") else "not decided"))
    model = L.parse_specs(proj)
    tasks = L.tasks_of(model)
    if tasks:
        done = sum(1 for t in tasks if t["status"] == "done")
        waves = sorted(set(t["wave"] for t in tasks if t["wave"]))
        cur = next((w for w in waves if any(t["wave"] == w and t["status"] != "done" for t in tasks)), None)
        ip = sum(1 for t in tasks if t["status"] == "in_progress")
        bl = sum(1 for t in tasks if t["status"] == "blocked")
        lines.append("Build: wave %s of %s | tasks %d/%d done (in_progress %d, blocked %d)" % (
            cur if cur is not None else "-", len(waves), done, len(tasks), ip, bl))
    else:
        lines.append("Build: no tasks yet (wave %s)" % st.get("build", {}).get("current_wave", 0))
    lines.append("Open questions: %d" % len(L.open_questions(proj, model)))
    return lines


def cmd_summary(a):
    proj = L.load_project(True)
    for l in summary_lines(proj):
        print(l)
    return 0


def main():
    ap = argparse.ArgumentParser(prog="state.py")
    sp = ap.add_subparsers(dest="cmd")
    g = sp.add_parser("get")
    g.add_argument("key")
    g.add_argument("--default")
    s = sp.add_parser("set")
    s.add_argument("key")
    s.add_argument("value")
    i = sp.add_parser("init")
    i.add_argument("--name", required=True)
    i.add_argument("--size", choices=["small", "large"], default="small")
    i.add_argument("--kind", choices=["greenfield", "brownfield"], default="greenfield")
    i.add_argument("--modules", default="")
    i.add_argument("--force", action="store_true")
    ph = sp.add_parser("phase")
    ph.add_argument("name")
    sp.add_parser("summary")
    try:
        a = ap.parse_args()
    except SystemExit as e:
        sys.exit(2 if e.code else 0)
    fn = {"get": cmd_get, "set": cmd_set, "init": cmd_init, "phase": cmd_phase, "summary": cmd_summary}.get(a.cmd)
    if not fn:
        ap.print_usage(sys.stderr)
        sys.exit(2)
    sys.exit(fn(a))


if __name__ == "__main__":
    main()
