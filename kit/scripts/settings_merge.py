#!/usr/bin/env python3
"""settings_merge.py <settings.json> install|remove   (our hooks JSON in env SDD_OURS_JSON for install)
Python fallback used by install.sh/uninstall.sh when jq is unavailable. Removes entries whose command contains
'/sdd-kit/hooks/', then (install) appends ours. Everything else in settings.json is left untouched."""
import json
import os
import sys

MARK = "/sdd-kit/hooks/"


def strip(entries):
    out = []
    for e in entries:
        if isinstance(e, dict) and isinstance(e.get("hooks"), list):
            e = dict(e)
            e["hooks"] = [h for h in e["hooks"] if MARK not in str((h or {}).get("command", "")).replace("\\", "/")]
            if not e["hooks"]:
                continue
        out.append(e)
    return out


def main():
    if len(sys.argv) != 3 or sys.argv[2] not in ("install", "remove"):
        print("usage: settings_merge.py <settings.json> install|remove", file=sys.stderr)
        sys.exit(2)
    path, mode = sys.argv[1], sys.argv[2]
    data = {}
    if os.path.isfile(path):
        with open(path, "r", encoding="utf-8") as f:
            txt = f.read()
        data = json.loads(txt) if txt.strip() else {}
    hooks = data.get("hooks") or {}
    for k in list(hooks):
        if isinstance(hooks[k], list):
            hooks[k] = strip(hooks[k])
            if not hooks[k]:
                del hooks[k]
    if mode == "install":
        ours = json.loads(os.environ["SDD_OURS_JSON"])
        for k, v in ours.items():
            hooks[k] = hooks.get(k, []) + v
    if hooks:
        data["hooks"] = hooks
    else:
        data.pop("hooks", None)
    tmp = path + ".tmp"
    with open(tmp, "w", encoding="utf-8") as f:
        json.dump(data, f, indent=2, ensure_ascii=False)
        f.write("\n")
    os.replace(tmp, path)


if __name__ == "__main__":
    main()
