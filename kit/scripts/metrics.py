#!/usr/bin/env python3
"""metrics.py add <phase> <key> <value> | show -- appends to .sdd/metrics.json"""
import argparse
import json
import os
import sys
import datetime
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import sddlib as L


def main():
    ap = argparse.ArgumentParser(prog="metrics.py")
    sp = ap.add_subparsers(dest="cmd")
    ad = sp.add_parser("add")
    ad.add_argument("phase")
    ad.add_argument("key")
    ad.add_argument("value")
    sp.add_parser("show")
    try:
        a = ap.parse_args()
    except SystemExit as e:
        sys.exit(2 if e.code else 0)
    if not a.cmd:
        ap.print_usage(sys.stderr)
        sys.exit(2)
    proj = L.load_project(True)
    path = proj.root / ".sdd" / "metrics.json"
    data = {"schema": 1, "entries": []}
    if path.is_file():
        try:
            data = json.loads(L.read_text(path))
        except ValueError:
            L.die("SDD: .sdd/metrics.json is not valid JSON", 1)
    if a.cmd == "add":
        try:
            val = json.loads(a.value)
        except ValueError:
            val = a.value
        data.setdefault("entries", []).append({
            "ts": datetime.datetime.now().replace(microsecond=0).isoformat(), "phase": a.phase, "key": a.key, "value": val})
        L.write_text(path, json.dumps(data, indent=2) + "\n")
        print("metric recorded: %s.%s = %s" % (a.phase, a.key, val))
    else:
        agg = {}
        for e in data.get("entries", []):
            agg.setdefault(e["phase"], {})[e["key"]] = e["value"]
        print(json.dumps(agg, indent=2))
    sys.exit(0)


if __name__ == "__main__":
    main()
