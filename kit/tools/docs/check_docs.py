#!/usr/bin/env python3
# kit-owned: docs-factory
"""Document checker (§14). Stdlib only.

  check_docs.py                 check every document; exit 1 on any error
  check_docs.py --templates     check docs/templates instead
  check_docs.py --due [--strict]    list reviews overdue or due within 30 days
  check_docs.py --trace [--strict]  list requirements of approved specs no test or code quotes
  check_docs.py --files a.md b.md   report only findings in these files (full repo still loaded)

Output is short on purpose (§18): one line per finding, `path:line: CODE message`.
"""
from __future__ import annotations

import argparse
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import docslib as dl  # noqa: E402

LINK_RE = re.compile(r"(?<!!)\[[^\]]*\]\(([^)\s]+)(?:\s+\"[^\"]*\")?\)")
FENCE_RE = re.compile(r"^(```|~~~).*?^\1", re.M | re.S)


class Report:
    def __init__(self):
        self.items: list[tuple[str, int, str, str, str]] = []  # rel, line, code, msg, level

    def err(self, rel, line, code, msg):
        self.items.append((rel, line, code, msg, "error"))

    def warn(self, rel, line, code, msg):
        self.items.append((rel, line, code, msg, "warning"))

    def print(self, only: set[str] | None = None) -> int:
        shown = [i for i in self.items if not only or i[0] in only]
        for rel, line, code, msg, level in sorted(shown):
            tag = "" if level == "error" else " (warning)"
            print(f"{rel}:{line}: {code}{tag} {msg}")
        errors = sum(1 for i in shown if i[4] == "error")
        warns = len(shown) - errors
        print(f"check_docs: {errors} error(s), {warns} warning(s)")
        return 1 if errors else 0


def strip_code(text: str) -> str:
    """Blank out fenced code so examples are not checked as links or IDs; keep line count."""
    return FENCE_RE.sub(lambda m: "\n" * m.group(0).count("\n"), text)


def expected_location(doc: dl.Doc, t: dl.DocType) -> str | None:
    """Return an error message when the file name or folder does not match the ID (§5)."""
    rel = doc.rel
    if t.name == "standard":
        name = rel.rsplit("/", 1)[-1]
        if not (rel.count("/") == 1 and re.match(r"^[A-Z][A-Z0-9_]*\.md$", name)):
            return "a standard lives at docs/NAME.md with an upper-case name"
        return None
    if t.folder_doc:
        m = re.match(rf"^{t.folder}/({re.escape(doc.id)}-[a-z0-9-]+)/spec\.md$", rel)
        return None if m else f"expected {t.folder}/{doc.id}-<slug>/spec.md"
    if t.name == "guide":
        m = re.match(rf"^docs/guides/({'|'.join(dl.GUIDE_KINDS)})/{re.escape(doc.id)}-[a-z0-9-]+\.md$", rel)
        return None if m else f"expected docs/guides/<{'|'.join(dl.GUIDE_KINDS)}>/{doc.id}-<slug>.md"
    m = re.match(rf"^{t.folder}/{re.escape(doc.id)}-[a-z0-9-]+\.md$", rel)
    return None if m else f"expected {t.folder}/{doc.id}-<slug>.md"


def first_heading(body: str) -> tuple[str | None, int]:
    for i, line in enumerate(body.splitlines()):
        if line.startswith("# "):
            return line[2:].strip(), i
    return None, 0


def check_document(doc: dl.Doc, rep: Report, by_id: dict, id_count: dict):
    rel = doc.rel
    if doc.error:
        rep.err(rel, doc.error.line, "DOC002", f"invalid front matter: {doc.error}")
        return
    if doc.meta is None:
        rep.err(rel, 1, "DOC001", "missing YAML front matter")
        return
    meta, kl = doc.meta, doc.key_lines
    ln = lambda k: kl.get(k, 1)  # noqa: E731
    for k in dl.REQUIRED_KEYS:
        if not meta.get(k):
            rep.err(rel, 1, "DOC003", f"missing required key '{k}'")
    t = dl.TYPES.get(doc.type)
    if not t:
        if doc.type:
            rep.err(rel, ln("type"), "DOC004", f"unknown type '{doc.type}'")
        return
    if doc.status and doc.status not in t.statuses:
        rep.err(rel, ln("status"), "DOC005", f"status '{doc.status}' not allowed for {t.name} ({', '.join(t.statuses)})")
    m = dl.ID_RE.match(doc.id)
    if doc.id and (not m or m.group(1) != t.prefix):
        rep.err(rel, ln("id"), "DOC006", f"id '{doc.id}' must be {t.prefix}-NNNN for type {t.name}")
    elif doc.id:
        if id_count.get(doc.id, 0) > 1:
            rep.err(rel, ln("id"), "DOC007", f"duplicate id {doc.id}")
        where = expected_location(doc, t)
        if where:
            rep.err(rel, ln("id"), "DOC008", f"file name does not match id: {where}")
    # approval keys (§4, §8)
    for k in dl.needs_approval(t.name, doc.status):
        if not meta.get(k):
            rep.err(rel, ln("status"), "DOC009", f"status '{doc.status}' needs '{k}' (filled by a person, §8)")
    if meta.get("approved_on") and not dl.parse_date(meta.get("approved_on")):
        rep.err(rel, ln("approved_on"), "DOC017", "approved_on is not an ISO date")
    # supersession
    if doc.status == "superseded":
        sb = meta.get("superseded_by")
        if not sb:
            rep.err(rel, ln("status"), "DOC010", "superseded needs 'superseded_by'")
        elif ":" not in str(sb) and str(sb) not in by_id:
            rep.err(rel, ln("superseded_by"), "DOC010", f"superseded_by points to unknown id {sb}")
    for key in ("links", "supersedes"):
        v = meta.get(key) or []
        for ref in (v if isinstance(v, list) else [v]):
            if ":" in ref:   # <repository>:<ID> cannot be checked from one repository
                continue
            if ref not in by_id:
                rep.err(rel, ln(key), "DOC011", f"{key} refers to unknown id {ref}")
    # dates and review period (§3, §15)
    for k in ("created", "last_reviewed", "review_by"):
        if meta.get(k) and not dl.parse_date(meta.get(k)):
            rep.err(rel, ln(k), "DOC017", f"{k} is not an ISO date (YYYY-MM-DD)")
    if t.review_months and doc.status in dl.LIVE_STATUSES:
        rb, lr = dl.parse_date(meta.get("review_by")), dl.parse_date(meta.get("last_reviewed"))
        if not meta.get("review_by"):
            rep.err(rel, 1, "DOC014", f"live {t.name} needs review_by (at most {t.review_months} months after last_reviewed)")
        elif rb and lr and rb > dl.add_months(lr, t.review_months):
            rep.err(rel, ln("review_by"), "DOC014", f"review_by is beyond the {t.review_months}-month review period")
    # assurance level
    if t.name in dl.AL_REQUIRED:
        al = meta.get("assurance_level")
        if not al:
            rep.err(rel, 1, "DOC018", "missing assurance_level (AL0 to AL4, §7)")
        elif al not in dl.ASSURANCE_LEVELS:
            rep.err(rel, ln("assurance_level"), "DOC018", f"assurance_level '{al}' is not AL0 to AL4")
    if t.name == "postmortem" and meta.get("severity") not in ("sev1", "sev2", "sev3"):
        rep.err(rel, ln("severity") if "severity" in kl else 1, "DOC019", "postmortem needs severity sev1, sev2 or sev3")
    if t.name == "work-item" and meta.get("change_kind") not in dl.KINDS:
        rep.err(rel, ln("change_kind") if "change_kind" in kl else 1, "DOC020", f"work item needs change_kind: one of {', '.join(dl.KINDS)}")
    # title matches heading
    h, hline = first_heading(doc.body)
    if h is None:
        rep.err(rel, doc.body_line, "DOC015", "missing '# Title' heading")
    elif meta.get("title") and h != meta.get("title"):
        rep.err(rel, doc.body_line + hline, "DOC015", f"heading '{h}' differs from title '{meta.get('title')}'")
    # template marker left behind (§16)
    for i, line in enumerate(doc.text.splitlines(), 1):
        if dl.KIT_MARKER in line:
            if doc.status in ("draft", "proposed"):   # a draft may still be half-filled across handovers
                rep.warn(rel, i, "DOC016", "still carries the template marker; delete it once the draft is filled")
            else:
                rep.err(rel, i, "DOC016", "template's kit-owned marker line is still present; delete it (§16)")
            break


def check_requirements(docs: list[dl.Doc], rep: Report, root: Path):
    """REQ/QS defined once, in their own spec, as a table row whose first cell is the ID (§5)."""
    defined: dict[str, str] = {}
    spec_numbers = {}
    for d in docs:
        if d.type != "spec" or not d.meta:
            continue
        m = dl.ID_RE.match(d.id)
        if not m:
            continue
        num = m.group(2)
        spec_numbers[num] = d
        text = strip_code(d.text)
        for i, line in enumerate(text.splitlines(), 1):
            cell = re.match(r"^\|\s*((?:REQ|QS)-\d{4}-\d{2})\s*\|", line)
            if not cell:
                continue
            rid = cell.group(1)
            if rid.split("-")[1] != num:
                rep.err(d.rel, i, "DOC013", f"{rid} is defined in {d.id}; its number must be {rid.split('-')[0]}-{num}-NN")
            elif rid in defined:
                rep.err(d.rel, i, "DOC013", f"{rid} is defined twice (also in {defined[rid]})")
            else:
                defined[rid] = d.rel
    # references to requirements of specs that exist here must resolve
    for d in docs:
        if d.type == "standard":   # standards quote example IDs such as REQ-0004-03
            continue
        text = strip_code(d.text)
        for i, line in enumerate(text.splitlines(), 1):
            if re.match(r"^\|\s*(REQ|QS)-\d{4}-\d{2}\s*\|", line):
                continue
            for m in dl.REQ_RE.finditer(line):
                rid = m.group(0)
                if m.group(2) in spec_numbers and rid not in defined:
                    rep.err(d.rel, i, "DOC013", f"{rid} is not defined in SPEC-{m.group(2)}")
    return defined


def check_links(root: Path, rep: Report):
    files = list(dl.iter_markdown(root))
    for extra in ("AGENTS.md", "README.md", "CHANGELOG.md", "SECURITY.md"):
        if (root / extra).exists():
            files.append(root / extra)
    for p in files:
        rel = p.relative_to(root).as_posix()
        if rel.startswith("docs/templates/"):
            continue
        text = strip_code(p.read_text(encoding="utf-8"))
        text = re.sub(r"`[^`\n]*`", lambda m: " " * len(m.group(0)), text)
        for i, line in enumerate(text.splitlines(), 1):
            for m in LINK_RE.finditer(line):
                target = m.group(1)
                if re.match(r"^[a-z][a-z0-9+.-]*:", target) or target.startswith("#"):
                    continue
                path = target.split("#", 1)[0]
                if not path:
                    continue
                resolved = (p.parent / path).resolve()
                try:
                    resolved.relative_to(root.resolve())
                except ValueError:
                    continue  # leaves the repository: cannot be checked (§10)
                if not resolved.exists():
                    rep.err(rel, i, "DOC012", f"broken relative link: {target}")


def run_check(root: Path, only: set[str] | None = None) -> int:
    rep = Report()
    docs = dl.load_all(root)
    id_count: dict[str, int] = {}
    for d in docs:
        if d.meta and d.id:
            id_count[d.id] = id_count.get(d.id, 0) + 1
    by_id = dl.index_by_id(docs)
    for d in docs:
        check_document(d, rep, by_id, id_count)
    check_requirements(docs, rep, root)
    check_links(root, rep)
    if not (root / "docs" / "DOCS_CONSTITUTION.md").exists():
        rep.warn("docs/DOCS_CONSTITUTION.md", 1, "DOC000", "the constitution is missing; copy it from the kit")
    return rep.print(only)


def run_templates(root: Path) -> int:
    rep = Report()
    base = root / "docs" / "templates"
    for p in dl.iter_markdown(root, "docs/templates"):
        rel = p.relative_to(root).as_posix()
        if rel.startswith("docs/templates/repo/") or p.name in ("plan.md", "tasks.md", "README.md"):
            continue
        d = dl.load_doc(root, p)
        if d.error or d.meta is None:
            rep.err(rel, 1, "DOC001", "template without valid front matter")
            continue
        t = dl.TYPES.get(d.type)
        if not t:
            rep.err(rel, 1, "DOC004", f"template of unknown type '{d.type}'")
            continue
        for k in dl.REQUIRED_KEYS:
            if k not in d.meta:
                rep.err(rel, 1, "DOC003", f"template misses key '{k}'")
        if t.name in dl.AL_REQUIRED and "assurance_level" not in d.meta:
            rep.err(rel, 1, "DOC018", "template misses key 'assurance_level'")
        if d.status != t.initial:
            rep.err(rel, 1, "DOC005", f"template status must be the initial status '{t.initial}'")
        if d.id != f"{t.prefix}-NNNN":
            rep.err(rel, 1, "DOC006", f"template id must be the placeholder {t.prefix}-NNNN")
        if dl.KIT_MARKER not in d.text:
            rep.err(rel, 1, "DOC016", "template must carry the kit-owned marker line")
    if not base.exists():
        rep.warn("docs/templates", 1, "DOC000", "no templates folder")
    return rep.print()


def run_due(root: Path, strict: bool) -> int:
    horizon = dl.add_months(dl.today(), 0) + __import__("datetime").timedelta(days=30)
    rows = []
    for d in dl.load_all(root):
        t = dl.TYPES.get(d.type)
        if not d.meta or not t or not t.review_months or d.status not in dl.LIVE_STATUSES:
            continue
        rb = dl.parse_date(d.meta.get("review_by"))
        if rb and rb <= horizon:
            state = "OVERDUE" if rb < dl.today() else "due soon"
            rows.append((rb, d.id, d.rel, state, d.meta.get("owner", "?")))
    for rb, i, rel, state, owner in sorted(rows):
        print(f"{rel}:1: {state} review_by {rb} ({i}, owner {owner})")
    overdue = sum(1 for r in rows if r[3] == "OVERDUE")
    print(f"check_docs --due: {overdue} overdue, {len(rows) - overdue} due within 30 days")
    return 1 if (strict and overdue) else 0


CODE_EXT = {".py", ".ts", ".tsx", ".js", ".jsx", ".go", ".rs", ".java", ".kt", ".cs", ".rb", ".php", ".swift",
            ".c", ".h", ".cpp", ".hpp", ".scala", ".feature", ".yaml", ".yml", ".json", ".tla", ".qnt", ".als",
            ".dfy", ".lean", ".v", ".fst", ".sql", ".sh", ".dart", ".m", ".ex", ".exs"}


def trace(root: Path, spec_filter: str | None = None) -> dict[str, list[str]]:
    """REQ id -> files outside docs/ that quote it, for approved or implemented specs."""
    docs = dl.load_all(root)
    reqs: dict[str, list[str]] = {}
    for d in docs:
        if d.type != "spec" or d.status not in ("approved", "implemented"):
            continue
        if spec_filter and d.id != spec_filter:
            continue
        for line in strip_code(d.text).splitlines():
            m = re.match(r"^\|\s*(REQ-\d{4}-\d{2})\s*\|", line)
            if m:
                reqs[m.group(1)] = []
    if not reqs:
        return reqs
    pats = {r: re.compile(rf"{r}|{r.lower().replace('-', '_')}", re.I) for r in reqs}
    import os
    for dirpath, dirnames, filenames in os.walk(root):
        rel_dir = Path(dirpath).relative_to(root).as_posix()
        dirnames[:] = [x for x in dirnames if x not in dl.SKIP_DIRS and not (rel_dir == "." and x in ("docs", "tools"))]
        for f in filenames:
            p = Path(dirpath) / f
            if p.suffix not in CODE_EXT:
                continue
            try:
                text = p.read_text(encoding="utf-8", errors="ignore")
            except OSError:
                continue
            for r, pat in pats.items():
                if pat.search(text):
                    reqs[r].append(p.relative_to(root).as_posix())
    return reqs


def run_trace(root: Path, strict: bool, spec: str | None = None) -> int:
    reqs = trace(root, spec)
    missing = sorted(r for r, files in reqs.items() if not files)
    for r in missing:
        print(f"untraced: {r} (no test, proof, eval or code file quotes it)")
    print(f"check_docs --trace: {len(reqs) - len(missing)}/{len(reqs)} requirements traced")
    return 1 if (strict and missing) else 0


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--root", default=None)
    ap.add_argument("--templates", action="store_true")
    ap.add_argument("--due", action="store_true")
    ap.add_argument("--trace", action="store_true")
    ap.add_argument("--spec", help="with --trace: only this spec")
    ap.add_argument("--strict", action="store_true")
    ap.add_argument("--files", nargs="*")
    a = ap.parse_args(argv)
    root = Path(a.root).resolve() if a.root else dl.repo_root()
    if a.templates:
        return run_templates(root)
    if a.due:
        return run_due(root, a.strict)
    if a.trace:
        return run_trace(root, a.strict, a.spec)
    only = None
    if a.files:
        only = set()
        for f in a.files:
            p = Path(f).resolve()
            try:
                only.add(p.relative_to(root).as_posix())
            except ValueError:
                only.add(f)
    return run_check(root, only)


if __name__ == "__main__":
    sys.exit(main())
