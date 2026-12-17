#!/usr/bin/env python3
"""check_markers.py [paths|dirs] [--json]
Finds [NEEDS CLARIFICATION, [UNCONFIRMED], unfilled {{PLACEHOLDER}}s and open Q-### entries.
HTML comments are ignored; specs/sources|reviews|changes are skipped."""
import argparse
import json
import os
import sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import sddlib as L


def collect(proj, paths=None, docs=None):
    """docs: explicit list of Paths (overrides paths). Open Qs are reported when open-questions.md is in scope."""
    files = docs if docs is not None else L.expand_paths(proj, paths)
    out = []
    for p in files:
        out.extend(L.scan_markers(p, proj.rel(p)))
    scoped = set(proj.rel(p) for p in files)
    if any(os.path.basename(str(p)) == "open-questions.md" for p in files):
        model = L.parse_specs(proj)
        out.extend(q for q in L.open_questions(proj, model) if q["file"] in scoped)
    return out


def main():
    ap = argparse.ArgumentParser(prog="check_markers.py")
    ap.add_argument("paths", nargs="*")
    ap.add_argument("--json", action="store_true")
    try:
        a = ap.parse_args()
    except SystemExit as e:
        sys.exit(2 if e.code else 0)
    proj = L.load_project()
    res = collect(proj, a.paths)
    if a.json:
        print(json.dumps({"ok": not res, "findings": res}, indent=2))
    else:
        for r in res:
            print("%s:%d: %s: %s" % (r["file"], r["line"], r["kind"], r["text"]))
        print("markers: %s (%d finding%s)" % ("FAIL" if res else "ok", len(res), "" if len(res) == 1 else "s"))
    sys.exit(1 if res else 0)


if __name__ == "__main__":
    main()
