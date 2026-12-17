#!/usr/bin/env python3
"""Shared helpers for the SDD scripts (Python 3.9+, stdlib only)."""
import datetime
import fnmatch
import json
import os
import re
import sys
from pathlib import Path

for _s in (sys.stdout, sys.stderr):
    try:
        _s.reconfigure(encoding="utf-8", errors="replace")
    except Exception:
        pass

PHASES = ["init", "discover", "spec", "design", "plan", "specs-review", "build", "test", "review",
          "release", "release-review", "deploy", "handover", "done", "change", "bugfix"]

DEFAULT_STATE = {
    "schema": 1,
    "project": {"name": "", "kind": "greenfield", "size": "small", "modules": [], "root_specs": "specs"},
    "phase": "init",
    "gates": {
        "specs": {"status": "PENDING", "approved_by": None, "approved_at": None, "version": None},
        "release": {"status": "PENDING", "approved_by": None, "approved_at": None, "version": None},
    },
    "stack": {"decided": False, "adr": None, "summary": ""},
    "integrations": {
        "jira": {"enabled": False, "project_key": None, "cloud_id": None},
        "confluence": {"enabled": False, "space_key": None, "parent_page_id": None},
        "github": {"enabled": False, "repo": None, "default_branch": "main", "protected_branches": ["main"]},
        "postman": {"enabled": False, "workspace_id": None},
    },
    "build": {"current_wave": 0, "base_branch": "main", "test_command": None, "lint_command": None,
              "typecheck_command": None, "e2e_command": None, "setup_command": None},
    "write_allowlist_pre_approval": ["specs/", ".sdd/", "docs/", "README.md", ".gitignore", "CLAUDE.md"],
    "deploy": {"environments": [], "last": None},
}

ID_PATTERN = r"(?:REQ|NFR|US|AC|TASK|TEST|ADR|Q|RISK)-(?:[A-Z]{2,6}-)?\d{3}(?:-\d{2})?"
ID_RE = re.compile(r"\b(" + ID_PATTERN + r")\b")
DEF_RE = re.compile(r"^(" + ID_PATTERN + r")\s*:\s*(.*)$")
HEAD_RE = re.compile(r"^(#{1,6})\s+(.*?)\s*#*\s*$")
FIELD_RE = re.compile(r"^(\s*[-*]\s+)\**([A-Za-z][A-Za-z ]*?)\s*(?::\s*\**|\**\s*:)\s*(.*?)\s*$")
CODE_ID_RE = re.compile(r"\b((?:AC|TEST)-(?:[A-Z]{2,6}-)?\d{3}(?:-\d{2})?)\b")

STATUS_ENUM = ["DRAFT", "IN_REVIEW", "APPROVED", "SUPERSEDED"]
OWNER_ROLES = ["ba", "po", "architect", "ux", "data", "planner", "qa", "devops", "reviewer", "scribe"]
TASK_STATUS = ["todo", "in_progress", "done", "blocked"]
TASK_OWNERS = ["backend", "frontend", "data", "devops", "test"]
COMPLEXITY = ["low", "medium", "high"]
TEST_TYPES = ["unit", "integration", "contract", "e2e", "a11y", "perf", "security"]
PRIORITIES = ["must", "should", "could", "won't", "wont"]

SKIP_DIRS = {"reviews", "changes", "sources"}
SKIP_FILES = {"traceability.md", "INDEX.md"}
RELEASE_DOCS = {"09-release.md", "10-runbook.md", "00-project/release.md", "00-project/runbook.md"}
DEFAULT_CODE_DIRS = ["tests", "test", "src", "e2e", "__tests__", "app", "spec"]
CODE_SKIP = {"node_modules", ".git", ".venv", "venv", "__pycache__", "dist", "build", "target", ".next", ".tox"}


def today():
    return datetime.date.today().isoformat()


def die(msg, code=2):
    print(msg, file=sys.stderr)
    sys.exit(code)


def read_text(p):
    with open(str(p), "r", encoding="utf-8", errors="replace", newline="") as f:
        return f.read()


def write_text(p, text):
    p = Path(p)
    p.parent.mkdir(parents=True, exist_ok=True)
    tmp = p.with_name(p.name + ".tmp")
    with open(str(tmp), "w", encoding="utf-8", newline="") as f:
        f.write(text)
    os.replace(str(tmp), str(p))


# ---------------------------------------------------------------- project
def find_root(start=None):
    p = Path(start or os.getcwd()).resolve()
    for d in [p] + list(p.parents):
        if (d / ".sdd" / "state.json").is_file():
            return d
    return None


class Project(object):
    def __init__(self, root, state):
        self.root = Path(root)
        self.state = state or {}
        self.has_state = bool(state)

    @property
    def specs(self):
        return self.root / self.state.get("project", {}).get("root_specs", "specs")

    @property
    def size(self):
        s = self.state.get("project", {}).get("size")
        if s in ("small", "large"):
            return s
        return "large" if (self.specs / "00-project").is_dir() else "small"

    def rel(self, p):
        try:
            return Path(p).resolve().relative_to(self.root.resolve()).as_posix()
        except Exception:
            return Path(p).as_posix()

    def specrel(self, p):
        try:
            return Path(p).resolve().relative_to(self.specs.resolve()).as_posix()
        except Exception:
            return Path(p).as_posix()

    def module_slugs(self):
        slugs = []
        for m in self.state.get("project", {}).get("modules", []) or []:
            if isinstance(m, dict) and m.get("slug"):
                slugs.append(m["slug"])
            elif isinstance(m, str):
                slugs.append(m.split(":")[0])
        mdir = self.specs / "modules"
        if mdir.is_dir():
            for d in sorted(mdir.iterdir()):
                if d.is_dir() and d.name not in slugs:
                    slugs.append(d.name)
        return slugs


def load_project(require_state=False):
    root = find_root()
    if root is None:
        if require_state:
            die("SDD: no .sdd/state.json found (run /sdd-init first)")
        return Project(Path.cwd(), {})
    return Project(root, load_state(root))


def state_path(root):
    return Path(root) / ".sdd" / "state.json"


def load_state(root):
    try:
        return json.loads(read_text(state_path(root)))
    except Exception as e:
        die("SDD: cannot read .sdd/state.json: %s" % e)


def save_state(root, state):
    write_text(state_path(root), json.dumps(state, indent=2, ensure_ascii=False) + "\n")


def is_skipped(parts):
    return any(x in SKIP_DIRS for x in parts[:-1])


def spec_docs(proj, authored_only=False, include_changelog=True):
    """All spec .md docs (skips generated, reviews/changes/sources)."""
    out = []
    if not proj.specs.is_dir():
        return out
    for p in sorted(proj.specs.rglob("*.md")):
        rel = p.relative_to(proj.specs)
        if is_skipped(rel.parts) or rel.name in SKIP_FILES and len(rel.parts) == 1:
            continue
        if authored_only and rel.name == "CHANGELOG.md":
            continue
        if not include_changelog and rel.name == "CHANGELOG.md":
            continue
        out.append(p)
    return out


def is_release_doc(proj, p):
    return proj.specrel(p) in RELEASE_DOCS


def expand_paths(proj, paths):
    """Files or directories (recursing *.md); default = spec docs. Skips reviews/changes/sources dirs."""
    if not paths:
        return spec_docs(proj, authored_only=True)
    out = []
    for a in paths:
        p = Path(a)
        if p.is_dir():
            for q in sorted(p.rglob("*.md")):
                try:
                    rel = q.resolve().relative_to(proj.specs.resolve())
                    if is_skipped(rel.parts) or (len(rel.parts) == 1 and rel.name in SKIP_FILES):
                        continue
                except Exception:
                    pass
                out.append(q)
        elif p.is_file():
            out.append(p)
        else:
            print("warning: no such path: %s" % a, file=sys.stderr)
    return out


# ---------------------------------------------------------------- front matter
def split_frontmatter(text):
    """Return (dict|None, end_line_index_exclusive, error|None). Lines 0..end belong to the front matter block."""
    lines = text.split("\n")
    if not lines or lines[0].strip() != "---":
        return None, 0, "missing front-matter"
    for i in range(1, len(lines)):
        if lines[i].strip() == "---":
            return parse_yaml_subset(lines[1:i]), i + 1, None
    return None, 0, "front-matter not closed"


def _scalar(v):
    v = v.strip()
    if v in ("", "null", "~", "Null", "NULL"):
        return None
    if v in ("true", "True"):
        return True
    if v in ("false", "False"):
        return False
    if len(v) >= 2 and v[0] == v[-1] and v[0] in "\"'":
        return v[1:-1]
    return v


def _strip_comment(v):
    if v[:1] in "\"'":
        return v
    i = v.find(" #")
    return v[:i] if i >= 0 else v


def parse_yaml_subset(lines):
    d = {}
    cur = None
    for raw in lines:
        line = raw.rstrip("\r")
        if not line.strip() or line.lstrip().startswith("#"):
            continue
        m = re.match(r"^([A-Za-z_][\w\-]*)\s*:\s*(.*)$", line)
        if m and not line.startswith((" ", "\t")):
            k, v = m.group(1), _strip_comment(m.group(2)).strip()
            cur = k
            if v == "":
                d[k] = None
            elif v.startswith("[") and v.endswith("]"):
                inner = v[1:-1].strip()
                d[k] = [_scalar(x) for x in inner.split(",")] if inner else []
            else:
                d[k] = _scalar(v)
        elif cur and re.match(r"^\s+-\s+", line):
            if not isinstance(d.get(cur), list):
                d[cur] = []
            d[cur].append(_scalar(_strip_comment(re.sub(r"^\s+-\s+", "", line))))
    return d


def fmt_yaml_value(v):
    if v is None:
        return "null"
    if isinstance(v, bool):
        return "true" if v else "false"
    if isinstance(v, list):
        return "[" + ", ".join(str(x) for x in v) + "]"
    s = str(v)
    if re.search(r"[:#\[\]{},]|^\s|\s$", s) and not re.match(r"^\d{4}-\d{2}-\d{2}(T[\d:.+Zz-]+)?$", s):
        return json.dumps(s, ensure_ascii=False)
    return s


def update_frontmatter(text, updates):
    """Return new text with front-matter keys set. Raises ValueError if no front matter."""
    lines = text.split("\n")
    if not lines or lines[0].strip() != "---":
        raise ValueError("missing front-matter")
    end = None
    for i in range(1, len(lines)):
        if lines[i].strip() == "---":
            end = i
            break
    if end is None:
        raise ValueError("front-matter not closed")
    cr = "\r" if lines[0].endswith("\r") else ""
    for k, v in updates.items():
        val = fmt_yaml_value(v)
        done = False
        for i in range(1, end):
            m = re.match(r"^(" + re.escape(k) + r"\s*:\s*)(.*?)(\s+#.*)?(\r?)$", lines[i])
            if m:
                lines[i] = m.group(1) + val + (m.group(3) or "") + m.group(4)
                done = True
                break
        if not done:
            lines.insert(end, "%s: %s%s" % (k, val, cr))
            end += 1
    return "\n".join(lines)


# ---------------------------------------------------------------- spec parsing
def strip_comments(text):
    return re.sub(r"<!--.*?-->", lambda m: "\n" * m.group(0).count("\n"), text, flags=re.S)


def doc_views(text):
    """Return (frontmatter dict|None, raw_lines, masked_lines).
    raw: comments + front matter blanked. masked: also fenced code blanked."""
    fm, end, _err = split_frontmatter(text)
    lines = strip_comments(text).split("\n")
    lines = [l.rstrip("\r") for l in lines]
    for i in range(min(end, len(lines))):
        lines[i] = ""
    masked = []
    fence = None
    for l in lines:
        s = l.lstrip()
        if s.startswith("```") or s.startswith("~~~"):
            ch = s[:3]
            if fence is None:
                fence = ch
            elif ch == fence:
                fence = None
            masked.append("")
            continue
        masked.append("" if fence else l)
    return fm, lines, masked


class Def(object):
    def __init__(self, id_, title, level, file, line):
        self.id = id_
        self.type = id_.split("-")[0]
        self.title = title
        self.level = level
        self.file = file
        self.line = line  # 1-based heading line
        self.end = line
        self.fields = {}
        self.body = ""

    @property
    def removed(self):
        return "(REMOVED)" in self.title.upper()

    def ids(self, key):
        return ID_RE.findall(self.fields.get(key, ""))


def norm_key(k):
    return re.sub(r"\s+", "_", k.strip().lower())


class Model(object):
    def __init__(self):
        self.defs = []
        self.refs = []  # (id, file, line, container_id)
        self.docs = []
        self.by_id = {}

    def get(self, id_):
        l = self.by_id.get(id_)
        return l[0] if l else None

    def of_type(self, t, include_removed=False):
        return [d for d in self.defs if d.type == t and (include_removed or not d.removed)]


def parse_doc(proj, path, model):
    text = read_text(path)
    rel = proj.rel(path)
    fm, raw, masked = doc_views(text)
    model.docs.append(rel)
    cur = None
    heads = []
    for i, l in enumerate(masked):
        m = HEAD_RE.match(l)
        if m:
            heads.append(i)
            title = re.sub(r"[*`]", "", m.group(2)).strip()
            level = len(m.group(1))
            dm = DEF_RE.match(title)
            if cur is not None:
                cur.end = i
            cur = None
            if dm:
                t = dm.group(1).split("-")[0]
                if 2 <= level <= 4 or (t == "ADR" and level >= 1):
                    cur = Def(dm.group(1), dm.group(2).strip(), level, rel, i + 1)
                    model.defs.append(cur)
                    model.by_id.setdefault(cur.id, []).append(cur)
                    cur.end = len(masked)
                    first = True
                    for mm in ID_RE.finditer(title):
                        if first and mm.group(1) == dm.group(1):
                            first = False
                            continue
                        model.refs.append((mm.group(1), rel, i + 1, cur.id))
                    continue
            for mm in ID_RE.finditer(l):
                model.refs.append((mm.group(1), rel, i + 1, None))
            continue
        for mm in ID_RE.finditer(l):
            model.refs.append((mm.group(1), rel, i + 1, cur.id if cur else None))
        if cur is not None:
            fm_ = FIELD_RE.match(l)
            if fm_:
                k = norm_key(fm_.group(2))
                if k not in cur.fields:
                    cur.fields[k] = fm_.group(3)
    # raw bodies
    for d in model.defs:
        if d.file == rel and not d.body:
            d.body = "\n".join(raw[d.line:d.end])
    return model


def parse_specs(proj):
    model = Model()
    for p in spec_docs(proj):
        parse_doc(proj, p, model)
    return model


def parse_list(v):
    v = (v or "").strip().strip("`")
    return [x.strip().strip("`").strip() for x in re.split(r"[,;]", v) if x.strip().strip("`").strip()]


def int_or_none(v):
    m = re.match(r"^\s*\**(\d+)", v or "")
    return int(m.group(1)) if m else None


def tasks_of(model):
    out = []
    for d in model.of_type("TASK"):
        f = d.fields
        dep = [x for x in ID_RE.findall(f.get("depends_on", ""))]
        out.append({
            "id": d.id, "title": d.title, "owner": (f.get("owner") or "").strip().lower(),
            "complexity": (f.get("complexity") or "").strip().lower(),
            "files": parse_list(f.get("files", "")), "implements": ID_RE.findall(f.get("implements", "")),
            "infra": "infra" in (f.get("implements") or "").lower(),
            "depends_on": dep, "wave": int_or_none(f.get("wave")),
            "status": (f.get("status") or "").strip().lower(),
            "file": d.file, "line": d.line,
        })
    return out


# ---------------------------------------------------------------- open questions / markers
MARKER_RES = [
    ("NEEDS_CLARIFICATION", re.compile(r"\[NEEDS CLARIFICATION", re.I)),
    ("UNCONFIRMED", re.compile(r"\[UNCONFIRMED\]", re.I)),
    ("PLACEHOLDER", re.compile(r"\{\{[^{}\n]*\}\}")),
]


def scan_markers(path, rel):
    out = []
    text = strip_comments(read_text(path))
    _fm, end, _e = split_frontmatter(text)
    lines = text.split("\n")
    for i, l in enumerate(lines):
        if i < end:
            continue
        for kind, rx in MARKER_RES:
            if rx.search(l):
                out.append({"file": rel, "line": i + 1, "kind": kind, "text": l.strip()[:120]})
    return out


def open_questions(proj, model=None):
    model = model or parse_specs(proj)
    out = []
    for d in model.of_type("Q"):
        st = (d.fields.get("status") or "").strip().lower().split(" ")[0].strip("*`")
        if st != "answered" and st != "deferred":
            out.append({"file": d.file, "line": d.line, "kind": "OPEN_QUESTION",
                        "text": "%s: %s [status: %s]" % (d.id, d.title, st or "missing")})
    return out


# ---------------------------------------------------------------- code scan
def scan_code(proj, dirs=None):
    found = {}
    for dname in dirs or DEFAULT_CODE_DIRS:
        base = proj.root / dname
        if not base.is_dir():
            continue
        for dp, dn, fn in os.walk(str(base)):
            dn[:] = [x for x in dn if x not in CODE_SKIP]
            for f in fn:
                fp = os.path.join(dp, f)
                try:
                    if os.path.getsize(fp) > 2000000:
                        continue
                    with open(fp, "rb") as fh:
                        data = fh.read()
                    if b"\0" in data:
                        continue
                    txt = data.decode("utf-8", "replace")
                except Exception:
                    continue
                for mm in CODE_ID_RE.finditer(txt):
                    found.setdefault(mm.group(1), set()).add(proj.rel(fp))
    return found


def parent_us(ac_id):
    m = re.match(r"^AC-((?:[A-Z]{2,6}-)?\d{3})-\d{2}$", ac_id)
    return "US-" + m.group(1) if m else None


def match_files(path, patterns):
    for pat in patterns:
        pat = pat.replace("\\", "/")
        if path == pat or fnmatch.fnmatch(path, pat):
            return True
        if pat.endswith("/") and path.startswith(pat):
            return True
        if not any(c in pat for c in "*?[") and path.startswith(pat.rstrip("/") + "/"):
            return True
    return False


def emit(args_json, data, human_lines):
    if args_json:
        print(json.dumps(data, indent=2, ensure_ascii=False))
    else:
        for l in human_lines:
            print(l)
