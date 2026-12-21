# kit-owned: docs-factory
"""Shared model of the documentation factory: document types, front matter, routes.

Stdlib only. Imported by check_docs.py, factory.py and hooks/guard.py.
The rules come from docs/DOCS_CONSTITUTION.md; section numbers are quoted as §N.
"""
from __future__ import annotations

import datetime as _dt
import os
import re
import subprocess
from dataclasses import dataclass, field
from pathlib import Path

KIT_MARKER = "<!-- kit-owned: docs-factory template"  # templates carry it; a filled document must not (§16, DOC016)
KIT_OWNED_MARK = "kit-owned: docs-factory"  # every kit-owned file carries this; sync_kit only overwrites files that still do

# --------------------------------------------------------------------------- types (§3)


@dataclass(frozen=True)
class DocType:
    name: str
    prefix: str
    folder: str                 # repository-relative folder; guides add /<kind>
    statuses: tuple[str, ...]
    review_months: int | None   # None: a record of the past, never reviewed
    template: str               # path under docs/templates
    initial: str                # status a new document starts in
    folder_doc: bool = False    # spec: docs/specs/SPEC-NNNN-slug/spec.md


TYPES: dict[str, DocType] = {t.name: t for t in [
    DocType("prfaq", "PRFAQ", "docs/product", ("draft", "in-review", "accepted", "rejected", "parked"), None, "prfaq.md", "draft"),
    DocType("spec", "SPEC", "docs/specs", ("draft", "in-review", "approved", "implemented", "superseded", "obsolete"), 12, "spec/spec.md", "draft", True),
    DocType("rfc", "RFC", "docs/rfcs", ("draft", "discussion", "accepted", "rejected", "withdrawn", "superseded"), None, "rfc.md", "draft"),
    DocType("adr", "ADR", "docs/adr", ("proposed", "accepted", "rejected", "deprecated", "superseded"), None, "adr.md", "proposed"),
    DocType("architecture", "ARCH", "docs/architecture", ("draft", "active", "obsolete"), 6, "architecture.md", "draft"),
    DocType("guide", "GUIDE", "docs/guides", ("draft", "active", "obsolete"), 12, "guides/how-to.md", "draft"),
    DocType("runbook", "RB", "docs/runbooks", ("draft", "active", "obsolete"), 3, "runbook.md", "draft"),
    DocType("slo", "SLO", "docs/slo", ("draft", "active", "obsolete"), 6, "slo.md", "draft"),
    DocType("postmortem", "PM", "docs/postmortems", ("draft", "in-review", "final"), None, "postmortem.md", "draft"),
    DocType("threat-model", "TM", "docs/security", ("draft", "active", "obsolete"), 12, "threat-model.md", "draft"),
    DocType("agent", "AGENT", "docs/agents", ("draft", "active", "retired"), 3, "agent-card.md", "draft"),
    DocType("ai-register", "AIR", "docs/governance", ("draft", "active", "obsolete"), 6, "ai-system-register.md", "draft"),
    DocType("results", "RES", "docs/results", ("draft", "final"), None, "results.md", "draft"),
    DocType("standard", "DOC", "docs", ("draft", "active", "obsolete"), 6, "", "draft"),
    # Added by kit 2.1.0 (RFC-0001): the Intake station's output and the handover ledger.
    DocType("work-item", "WI", "docs/work", ("proposed", "active", "blocked", "done", "dropped"), None, "work-item.md", "proposed"),
]}
BY_PREFIX = {t.prefix: t for t in TYPES.values()}
GUIDE_KINDS = ("tutorials", "how-to", "reference", "explanation")

REQUIRED_KEYS = ("id", "title", "type", "status", "owner", "created", "last_reviewed")
AL_REQUIRED = {"spec", "rfc", "architecture", "threat-model", "agent", "work-item"}
ASSURANCE_LEVELS = ("AL0", "AL1", "AL2", "AL3", "AL4")
LIVE_STATUSES = {"approved", "implemented", "active"}

# §8: anyone (person or agent) may set these; every other status is set by a person.
AGENT_STATUSES = {"draft", "in-review", "discussion", "proposed"}
AGENT_STATUSES_BY_TYPE = {"work-item": {"proposed", "blocked"}}

# §4 approval keys
APPROVAL_KEYS = {"approved_by", "approved_on", "decision_makers"}


def needs_approval(doc_type: str, status: str) -> tuple[str, ...]:
    """Front matter keys that must be filled for this type in this status (§4)."""
    if doc_type == "prfaq" and status == "accepted":
        return ("approved_by", "approved_on")
    if doc_type == "spec" and status in ("approved", "implemented"):
        return ("approved_by", "approved_on")
    if doc_type == "rfc" and status == "accepted":
        return ("approved_by", "approved_on")
    if doc_type == "adr" and status == "accepted":
        return ("decision_makers", "approved_on")
    return ()


def agent_may_set(doc_type: str, status: str) -> bool:
    return status in AGENT_STATUSES_BY_TYPE.get(doc_type, AGENT_STATUSES)


def default_approved_status(doc_type: str) -> str:
    return {
        "prfaq": "accepted", "spec": "approved", "rfc": "accepted", "adr": "accepted",
        "postmortem": "final", "results": "final", "work-item": "active",
    }.get(doc_type, "active")


ID_RE = re.compile(r"^([A-Z]+)-(\d{4})$")
ANY_ID_RE = re.compile(r"\b(PRFAQ|SPEC|RFC|ADR|ARCH|GUIDE|RB|SLO|PM|TM|AGENT|AIR|RES|DOC|WI)-(\d{4})\b")
REQ_RE = re.compile(r"\b(REQ|QS)-(\d{4})-(\d{2})\b")
DATE_RE = re.compile(r"^\d{4}-\d{2}-\d{2}$")

# --------------------------------------------------------------------------- front matter (§4)


class FrontMatterError(ValueError):
    def __init__(self, line: int, msg: str):
        super().__init__(msg)
        self.line = line


def _strip_comment(value: str) -> str:
    # '#' starts a comment when it begins the value or follows whitespace
    m = re.search(r"(^|\s)#", value)
    return value[: m.start()].rstrip() if m else value.strip()


def parse_value(raw: str):
    v = _strip_comment(raw).strip()
    if v.startswith("[") and v.endswith("]"):
        inner = v[1:-1].strip()
        return [x.strip() for x in inner.split(",") if x.strip()] if inner else []
    if len(v) >= 2 and v[0] == v[-1] and v[0] in "\"'":
        v = v[1:-1]
    return v


def split_front_matter(text: str) -> tuple[dict | None, list[tuple[str, int]], str, int]:
    """Return (meta, ordered keys with line numbers, body, body_start_line).

    meta is None when the file has no front matter. Raises FrontMatterError on bad syntax.
    """
    lines = text.splitlines()
    if not lines or lines[0].strip() != "---":
        return None, [], text, 1
    meta: dict = {}
    order: list[tuple[str, int]] = []
    for i in range(1, len(lines)):
        line = lines[i]
        if line.strip() == "---":
            body = "\n".join(lines[i + 1:])
            return meta, order, body, i + 2
        if not line.strip() or line.lstrip().startswith("#"):
            continue
        if line.startswith((" ", "\t")):
            raise FrontMatterError(i + 1, "nested or multi-line values are not allowed in front matter")
        m = re.match(r"^([a-z_][a-z0-9_]*):(.*)$", line)
        if not m:
            raise FrontMatterError(i + 1, f"not a 'key: value' line: {line[:60]!r}")
        key = m.group(1)
        if key in meta:
            raise FrontMatterError(i + 1, f"duplicate key '{key}'")
        meta[key] = parse_value(m.group(2))
        order.append((key, i + 1))
    raise FrontMatterError(1, "front matter is not closed with '---'")


def render_value(v) -> str:
    if isinstance(v, list):
        return "[" + ", ".join(v) + "]"
    return "" if v is None else str(v)


def set_front_matter_keys(text: str, updates: dict) -> str:
    """Set keys in place (keeping order and comments); append new keys before the closing ---."""
    lines = text.splitlines(keepends=False)
    assert lines and lines[0].strip() == "---", "document has no front matter"
    end = next(i for i in range(1, len(lines)) if lines[i].strip() == "---")
    pending = dict(updates)
    for i in range(1, end):
        m = re.match(r"^([a-z_][a-z0-9_]*):(.*)$", lines[i])
        if m and m.group(1) in pending:
            key = m.group(1)
            comment = ""
            cm = re.search(r"\s#.*$", m.group(2))
            if cm and not m.group(2).strip().startswith("["):
                comment = "  " + cm.group(0).strip()
            val = render_value(pending.pop(key))
            lines[i] = f"{key}: {val}".rstrip() + (comment if comment and not val else "")
    insert = [f"{k}: {render_value(v)}".rstrip() for k, v in pending.items()]
    lines[end:end] = insert
    out = "\n".join(lines)
    return out + ("\n" if text.endswith("\n") else "")


# --------------------------------------------------------------------------- documents


@dataclass
class Doc:
    path: Path                  # absolute
    rel: str                    # repository-relative, posix
    meta: dict | None
    body: str
    body_line: int
    text: str
    error: FrontMatterError | None = None
    key_lines: dict = field(default_factory=dict)

    @property
    def id(self) -> str:
        return str((self.meta or {}).get("id", ""))

    @property
    def type(self) -> str:
        return str((self.meta or {}).get("type", ""))

    @property
    def status(self) -> str:
        return str((self.meta or {}).get("status", ""))

    def links(self) -> list[str]:
        v = (self.meta or {}).get("links", [])
        return v if isinstance(v, list) else ([v] if v else [])


def repo_root(start: Path | None = None) -> Path:
    p = (start or Path.cwd()).resolve()
    for c in [p, *p.parents]:
        if (c / ".git").exists() or (c / "docs" / "DOCS_CONSTITUTION.md").exists():
            return c
    return p


SKIP_DIRS = {".git", "node_modules", ".venv", "venv", "__pycache__", "dist", "build", ".tox", ".mypy_cache", ".pytest_cache", "target"}


def is_document_path(rel: str) -> bool:
    """True for files that carry front matter (§4): everything under docs/ except indexes, plan, tasks, templates."""
    if not rel.startswith("docs/") or not rel.endswith(".md"):
        return False
    if rel.startswith("docs/templates/"):
        return False
    name = rel.rsplit("/", 1)[-1]
    return name not in ("README.md", "plan.md", "tasks.md")


def load_doc(root: Path, path: Path) -> Doc:
    text = path.read_text(encoding="utf-8")
    rel = path.relative_to(root).as_posix()
    try:
        meta, order, body, bl = split_front_matter(text)
        return Doc(path, rel, meta, body, bl, text, None, {k: n for k, n in order})
    except FrontMatterError as e:
        return Doc(path, rel, None, text, 1, text, e)


def iter_markdown(root: Path, sub: str = "docs"):
    base = root / sub
    if not base.exists():
        return
    for dirpath, dirnames, filenames in os.walk(base):
        dirnames[:] = sorted(d for d in dirnames if d not in SKIP_DIRS)
        for f in sorted(filenames):
            if f.endswith(".md"):
                yield Path(dirpath) / f


def load_all(root: Path) -> list[Doc]:
    return [load_doc(root, p) for p in iter_markdown(root) if is_document_path(p.relative_to(root).as_posix())]


def index_by_id(docs: list[Doc]) -> dict[str, Doc]:
    out: dict[str, Doc] = {}
    for d in docs:
        if d.meta and d.id and d.id not in out:
            out[d.id] = d
    return out


# --------------------------------------------------------------------------- dates, people, git


def today() -> _dt.date:
    fixed = os.environ.get("FACTORY_TODAY")  # tests pin the date
    return _dt.date.fromisoformat(fixed) if fixed else _dt.date.today()


def parse_date(s) -> _dt.date | None:
    if not isinstance(s, str) or not DATE_RE.match(s):
        return None
    try:
        return _dt.date.fromisoformat(s)
    except ValueError:
        return None


def add_months(d: _dt.date, months: int) -> _dt.date:
    y, m = divmod(d.month - 1 + months, 12)
    y += d.year
    m += 1
    for day in (d.day, 30, 29, 28):
        try:
            return _dt.date(y, m, day)
        except ValueError:
            continue
    raise ValueError(d)


def git(root: Path, *args: str) -> str:
    try:
        return subprocess.run(["git", *args], cwd=root, capture_output=True, text=True, timeout=10).stdout.strip()
    except (OSError, subprocess.SubprocessError):
        return ""


def git_user(root: Path) -> str:
    return git(root, "config", "user.name") or os.environ.get("USER", "unknown")


def slugify(title: str, max_words: int = 6) -> str:
    words = re.findall(r"[a-z0-9]+", title.lower())
    return "-".join(words[:max_words]) or "untitled"


def next_number(docs: list[Doc], root: Path, prefix: str) -> int:
    """Highest number used plus one; numbers are never reused (§5), so file names count too."""
    used = {0}
    for d in docs:
        m = ID_RE.match(d.id)
        if m and m.group(1) == prefix:
            used.add(int(m.group(2)))
    pat = re.compile(rf"(?:^|/){prefix}-(\d{{4}})")
    for p in (root / "docs").rglob("*") if (root / "docs").exists() else []:
        m = pat.search(p.relative_to(root).as_posix())
        if m:
            used.add(int(m.group(1)))
    # numbers burned by deleted documents are kept in git history
    log = git(root, "log", "--all", "--name-only", "--pretty=format:", "--", "docs")
    for line in log.splitlines():
        m = pat.search(line)
        if m:
            used.add(int(m.group(1)))
    return max(used) + 1


def kit_version(root: Path) -> str:
    p = root / "docs" / "DOCS_CONSTITUTION.md"
    if p.exists():
        try:
            meta, *_ = split_front_matter(p.read_text(encoding="utf-8"))
            if meta:
                return str(meta.get("kit_version", "?"))
        except FrontMatterError:
            pass
    return "?"


# --------------------------------------------------------------------------- routes (§6, §7)
#
# A work item walks a route: an ordered list of milestones picked from the change kind and the
# assurance level. A milestone is DONE when its condition holds. Conditions read the documents
# themselves wherever possible (one home per fact, §1); only milestones with no document of their
# own are recorded as lines in the work item's gate log.

@dataclass(frozen=True)
class Milestone:
    key: str
    station: str
    title: str
    who: str                    # "human" or "agent": who closes the gate
    skill: str                  # skill that does the work
    cond: tuple                 # ("doc", type, statuses) | ("docs_settled", type) | ("tasks",) | ("gate",) | ("changelog",) | ("wi",)


M = Milestone
MILESTONES: dict[str, Milestone] = {m.key: m for m in [
    M("intake", "Intake", "Need triaged; the owner decides it is worth doing", "human", "factory-intake", ("wi",)),
    M("shape", "Shape", "PR/FAQ accepted", "human", "factory-shape", ("doc", "prfaq", ("accepted",))),
    M("specify", "Specify", "Spec approved (Definition of Ready for the spec)", "human", "factory-specify", ("doc", "spec", ("approved", "implemented"))),
    M("rfc", "Design", "RFC accepted", "human", "factory-design", ("doc", "rfc", ("accepted",))),
    M("threat-model", "Design", "Threat model active and covering this change", "human", "factory-design", ("doc", "threat-model", ("active",))),
    M("architecture", "Design", "Architecture description active (component levels; assurance case at AL3+)", "human", "factory-design", ("doc", "architecture", ("active",))),
    M("decisions", "Design", "Every linked ADR decided (none left proposed)", "human", "factory-adr", ("docs_settled", "adr")),
    M("agent-card", "Design", "Agent card active, eval suite in evals/, register entry", "human", "factory-ai", ("doc", "agent", ("active",))),
    M("plan", "Plan", "plan.md and tasks.md reviewed with the spec (Definition of Ready)", "human", "factory-plan", ("gate",)),
    M("acceptance-tests", "Build", "Acceptance tests written from the spec by an independent session", "agent", "factory-verify", ("gate",)),
    M("fix-test", "Build", "A failing test reproduces the bug", "agent", "factory-build", ("gate",)),
    M("build", "Build", "Every task in tasks.md done", "agent", "factory-build", ("tasks",)),
    M("verify", "Verify", "All evidence the level demands is green and linked", "agent", "factory-verify", ("gate",)),
    M("review", "Review", "People approved and merged (Definition of Done)", "human", "factory-review", ("gate",)),
    M("release", "Release", "Released with changelog entry and evidence", "human", "factory-release", ("changelog",)),
    M("runbook", "Operate", "Runbook active before customers use it", "human", "factory-operate", ("doc", "runbook", ("active",))),
    M("slo", "Operate", "SLO active", "human", "factory-operate", ("doc", "slo", ("active",))),
    M("postmortem", "Learn", "Postmortem final; reproducing test or eval case added", "human", "factory-learn", ("doc", "postmortem", ("final",))),
    M("results", "Learn", "Results doc final with measured numbers", "human", "factory-learn", ("doc", "results", ("final",))),
    M("trial", "Learn", "Time-boxed trial run on one real product", "agent", "factory-learn", ("gate",)),
]}

KINDS = {
    "spike": "AL0 exploration; never deployed",
    "bugfix": "bug fix, small refactor or dependency update",
    "feature": "a feature inside one repository",
    "cross-cutting": "crosses repositories, or changes a contract, data model, security or tenancy",
    "new-service": "a new service, product or department",
    "ai-component": "a new or changed production AI model or agent",
    "tech-adoption": "a new language, framework, agent, model or verification tool",
    "incident": "a customer-visible incident",
    "milestone": "a finished milestone that needs a results doc",
}


def route_for(kind: str, al: str, new_capability: bool = False) -> list[str]:
    """Milestone keys for a change kind at an assurance level (§6 stations, §7 tables)."""
    lvl = int(al[2]) if al in ASSURANCE_LEVELS else 1
    r: list[str] = ["intake"]
    if kind == "spike":
        return r + ["review"]
    if kind == "bugfix":
        return r + ["fix-test", "verify", "review", "release"]
    if kind == "incident":
        return r + ["postmortem", "fix-test", "verify", "review", "release"]
    if kind == "milestone":
        return r + ["results"]
    if kind == "tech-adoption":
        return r + ["decisions", "trial", "results"]
    if new_capability or kind == "new-service":
        r.append("shape")
    r.append("specify")
    if kind in ("cross-cutting", "new-service") or lvl >= 3:
        r.append("rfc")
    if kind == "new-service" or lvl >= 3:
        r.append("architecture")
    if lvl >= 2 or kind in ("cross-cutting", "new-service"):
        r.append("threat-model")
    if kind == "ai-component":
        r.append("agent-card")
    r += ["decisions", "plan"]
    if lvl >= 2:
        r.append("acceptance-tests")
    r += ["build", "verify", "review", "release"]
    if lvl >= 2 or kind == "new-service":
        r += ["runbook", "slo"]
    return r


# --------------------------------------------------------------------------- work items

SECTION_RE = re.compile(r"^## (.+)$", re.M)


def get_section(body: str, title: str) -> str:
    parts = SECTION_RE.split(body)
    for i in range(1, len(parts), 2):
        if parts[i].strip().lower() == title.lower():
            return parts[i + 1]
    return ""


def replace_section(text: str, title: str, new_content: str) -> str:
    pat = re.compile(rf"(^## {re.escape(title)}[ \t]*\n)(.*?)(?=^## |\Z)", re.M | re.S)
    if not pat.search(text):
        return text.rstrip("\n") + f"\n\n## {title}\n\n{new_content.strip()}\n"
    return pat.sub(lambda m: m.group(1) + "\n" + new_content.strip() + "\n\n", text, count=1).rstrip("\n") + "\n"


GATE_LINE_RE = re.compile(r"^- (\d{4}-\d{2}-\d{2}) · ([a-z-]+) · (passed|approved|waived) · (.+?)(?: · (.*))?$", re.M)


def gate_log(doc: Doc) -> dict[str, tuple[str, str, str]]:
    """milestone -> (date, verdict, who) from the work item's append-only gate log."""
    out = {}
    for m in GATE_LINE_RE.finditer(get_section(doc.body, "Gate log")):
        out[m.group(2)] = (m.group(1), m.group(3), m.group(4))
    return out


TASK_RE = re.compile(r"^- \[( |x|X)\] (T-\d{2})\b(.*)$", re.M)


def read_tasks(spec_dir: Path) -> list[tuple[str, bool, str]]:
    p = spec_dir / "tasks.md"
    if not p.exists():
        return []
    return [(m.group(2), m.group(1).lower() == "x", m.group(3).strip()) for m in TASK_RE.finditer(p.read_text(encoding="utf-8"))]


def linked_docs(wi: Doc, by_id: dict[str, Doc], doc_type: str) -> list[Doc]:
    out = [by_id[i] for i in wi.links() if i in by_id and by_id[i].type == doc_type]
    # documents that link back to the work item count too
    for d in by_id.values():
        if d.type == doc_type and wi.id in d.links() and d not in out:
            out.append(d)
    return out


def milestone_state(key: str, wi: Doc, by_id: dict[str, Doc], root: Path) -> tuple[bool, str]:
    """(done, evidence) for one milestone of a work item."""
    m = MILESTONES[key]
    gates = gate_log(wi)
    if key in gates:
        date, verdict, who = gates[key]
        return True, f"{verdict} {date} by {who}"
    kind = m.cond[0]
    if kind == "wi":
        ok = wi.status in ("active", "done")
        return ok, f"{wi.id} {wi.status}"
    if kind == "doc":
        docs = linked_docs(wi, by_id, m.cond[1])
        if not docs:
            return False, f"no {m.cond[1]} linked"
        good = [d for d in docs if d.status in m.cond[2]]
        return (bool(good), ", ".join(f"{d.id} {d.status}" for d in docs))
    if kind == "docs_settled":
        docs = linked_docs(wi, by_id, m.cond[1])
        pending = [d.id for d in docs if d.status in ("proposed",)]
        if pending:
            return False, "waiting: " + ", ".join(pending)
        if not docs:
            return False, "no ADR linked: link one, or a person confirms none is needed"
        return True, ", ".join(f"{d.id} {d.status}" for d in docs)
    if kind == "tasks":
        specs = linked_docs(wi, by_id, "spec")
        if not specs:
            return False, "no spec linked"
        tasks = [t for s in specs for t in read_tasks(s.path.parent)]
        if not tasks:
            return False, "tasks.md has no tasks"
        done = sum(1 for t in tasks if t[1])
        return done == len(tasks), f"{done}/{len(tasks)} tasks"
    if kind == "changelog":
        cl = root / "CHANGELOG.md"
        if not cl.exists():
            return False, "no CHANGELOG.md"
        text = cl.read_text(encoding="utf-8")
        released = re.split(r"^## \[Unreleased\].*$", text, flags=re.M)
        after = released[1] if len(released) > 1 else text
        after = re.split(r"^## \[(?!Unreleased)", after, maxsplit=1, flags=re.M)
        if len(after) < 2:
            return False, "not in a released version yet"
        ids = [wi.id] + [d.id for d in linked_docs(wi, by_id, "spec")]
        hit = next((i for i in ids if i in after[1]), None)
        return (bool(hit), f"{hit} in a released section" if hit else "not in a released version yet")
    return False, "waiting for gate"
