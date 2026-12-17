#!/usr/bin/env python3
"""ac_tests.py [test_dirs ...] [--json] -- finds AC/TEST ids in test code; fails if any AC has no test in code."""
import argparse
import json
import os
import sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import sddlib as L


def main():
    ap = argparse.ArgumentParser(prog="ac_tests.py")
    ap.add_argument("dirs", nargs="*")
    ap.add_argument("--json", action="store_true")
    try:
        a = ap.parse_args()
    except SystemExit as e:
        sys.exit(2 if e.code else 0)
    proj = L.load_project()
    model = L.parse_specs(proj)
    code = L.scan_code(proj, a.dirs or None)
    acs = [d.id for d in model.of_type("AC")]
    missing = sorted(i for i in acs if i not in code)
    unknown = sorted(i for i in code if i not in model.by_id)
    tests_unbuilt = sorted(d.id for d in model.of_type("TEST") if d.id not in code)
    covered = len(acs) - len(missing)
    pct = 100.0 if not acs else 100.0 * covered / len(acs)
    if a.json:
        print(json.dumps({"ok": not missing, "ac_total": len(acs), "ac_covered": covered, "coverage_pct": round(pct, 1),
                          "missing": missing, "unknown_ids_in_code": unknown, "tests_not_in_code": tests_unbuilt}, indent=2))
    else:
        for i in missing:
            print("NO TEST: %s" % i)
        for i in unknown:
            print("warning: %s found in code but not defined in specs" % i)
        print("ac_tests: %s (%d/%d ACs have tests, %.0f%%; %d TEST ids not in code)" % (
            "FAIL" if missing else "ok", covered, len(acs), pct, len(tests_unbuilt)))
    sys.exit(1 if missing else 0)


if __name__ == "__main__":
    main()
