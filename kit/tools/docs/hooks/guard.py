#!/usr/bin/env python3
# kit-owned: docs-factory
"""Claude Code hooks that make the hard rules true (§9.9). Stdlib only.

  guard.py session-start   print the factory board so every session starts knowing the state (§21: short)
  guard.py pre-tool        block what an agent must never do: approve, edit an accepted ADR, rewrite the gate log,
                           change kit-owned files outside the kit, skip the commit checks
  guard.py post-tool       run the document checker on a document the agent just changed and feed errors back

Hooks read one JSON object on stdin. A hook that fails for its own reasons never blocks work: it allows.
"""
from __future__ import annotations

import json
import re
import subprocess
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))
import docslib as dl  # noqa: E402

KIT_OWNED = (
    re.compile(r"^docs/DOCS_CONSTITUTION\.md$"),
    re.compile(r"^docs/templates/"),
    re.compile(r"^tools/docs/"),
    re.compile(r"^\.claude/skills/factory[^/]*/"),
    re.compile(r"^\.agents/skills/factory[^/]*/"),
    re.compile(r"^\.markdownlint-cli2\.jsonc$"),
    re.compile(r"^\.github/pull_request_template\.md$"),
)

APPROVE_HINT = "Only a person approves (§8). Ask the owner to run, in their own terminal: python3 tools/docs/factory.py approve {id}"


def deny(reason: str):
    print(json.dumps({"hookSpecificOutput": {"hookEventName": "PreToolUse", "permissionDecision": "deny",
                                             "permissionDecisionReason": reason}}))
    sys.exit(0)


def rel_path(root: Path, file_path: str) -> str | None:
    try:
        return Path(file_path).resolve().relative_to(root.resolve()).as_posix()
    except (ValueError, OSError):
        return None


def proposed_text(tool: str, ti: dict, old: str | None) -> str | None:
    if tool == "Write":
        return ti.get("content", "")
    if tool == "Edit":
        if old is None:
            return None
        o, n = ti.get("old_string", ""), ti.get("new_string", "")
        return old.replace(o, n) if ti.get("replace_all") else old.replace(o, n, 1)
    if tool == "MultiEdit":
        if old is None:
            return None
        text = old
        for e in ti.get("edits", []):
            o, n = e.get("old_string", ""), e.get("new_string", "")
            text = text.replace(o, n) if e.get("replace_all") else text.replace(o, n, 1)
        return text
    return None


def meta_of(text: str | None) -> dict | None:
    if text is None:
        return None
    try:
        return dl.split_front_matter(text)[0]
    except dl.FrontMatterError:
        return None


def pre_tool(data: dict):
    tool = data.get("tool_name", "")
    ti = data.get("tool_input", {}) or {}
    root = dl.repo_root(Path(data.get("cwd") or "."))
    if tool == "Bash":
        cmd = ti.get("command", "")
        if re.search(r"factory\.py[\"']?\s+approve\b", cmd):
            deny("Agents never approve (§8, §9.4). " + APPROVE_HINT.format(id="<ID>"))
        if re.search(r"\bgit\b.*\s(--no-verify|-n)\b", cmd) and re.search(r"\bgit\s+(commit|push)\b", cmd):
            deny("Commit checks are never skipped (§14). Fix what the pre-commit check reports instead.")
        return
    if tool not in ("Write", "Edit", "MultiEdit"):
        return
    rel = rel_path(root, ti.get("file_path", ""))
    if rel is None:
        return
    if not (root / ".kit-source").exists() and any(p.match(rel) for p in KIT_OWNED):
        deny(f"{rel} is kit-owned (§16). Change it in the kit repository and run sync_kit.sh (§17); "
             "or, if this repository needs a local rule, propose it as an RFC.")
    if not (rel.startswith("docs/") and rel.endswith(".md")):
        return
    path = root / rel
    old = path.read_text(encoding="utf-8") if path.exists() else None
    new = proposed_text(tool, ti, old)
    if new is None:
        return
    om, nm = meta_of(old), meta_of(new)
    if nm is None:
        return
    doc_type = str(nm.get("type") or (om or {}).get("type") or "")
    doc_id = str(nm.get("id") or "<ID>")
    old_status = str((om or {}).get("status", ""))
    new_status = str(nm.get("status", ""))
    if om and om.get("type") == "adr" and old_status == "accepted" and old != new:
        deny(f"{doc_id} is an accepted ADR and is never edited (§8). Write a new ADR that supersedes it "
             "(/factory-adr), then a person marks this one superseded.")
    if new_status and new_status != old_status and not dl.agent_may_set(doc_type, new_status):
        deny(f"Setting {doc_id} to '{new_status}' is a person's decision. " + APPROVE_HINT.format(id=doc_id)
             + (f" --status {new_status}" if new_status != dl.default_approved_status(doc_type) else ""))
    for k in dl.APPROVAL_KEYS:
        if str(nm.get(k) or "") != str((om or {}).get(k) or "") and nm.get(k):
            deny(f"'{k}' is filled only by the approving person (§8). " + APPROVE_HINT.format(id=doc_id))
    if doc_type == "work-item" and old is not None:
        og = dl.get_section(dl.split_front_matter(old)[2], "Gate log").strip()
        ng = dl.get_section(dl.split_front_matter(new)[2], "Gate log").strip()
        if og != ng:
            deny("The gate log is append-only and written by tools/docs/factory.py (pass for agent gates, "
                 "approve for a person's gates). Do not edit it by hand.")


def post_tool(data: dict):
    ti = data.get("tool_input", {}) or {}
    root = dl.repo_root(Path(data.get("cwd") or "."))
    rel = rel_path(root, ti.get("file_path", ""))
    if not rel or not rel.endswith(".md") or not (rel.startswith("docs/") or rel in ("AGENTS.md", "README.md", "CHANGELOG.md")):
        return
    if rel.startswith("docs/templates/"):
        return
    r = subprocess.run([sys.executable, str(HERE.parent / "check_docs.py"), "--root", str(root), "--files", rel],
                       capture_output=True, text=True, timeout=60)
    errors = [l for l in r.stdout.splitlines() if re.search(r": DOC\d{3} ", l)]
    if errors:
        print(json.dumps({"decision": "block", "reason": "Document checks failed; fix before moving on:\n" + "\n".join(errors[:12])}))


def session_start(data: dict):
    root = dl.repo_root(Path(data.get("cwd") or "."))
    r = subprocess.run([sys.executable, str(HERE.parent / "factory.py"), "--root", str(root), "status", "--brief"],
                       capture_output=True, text=True, timeout=60)
    out = r.stdout.strip()
    if out:
        print("Documentation factory board (from tools/docs/factory.py status --brief). "
              "Use /factory to pick up the next step; write /factory-handover before you stop.\n" + "\n".join(out.splitlines()[:30]))


def main():
    mode = sys.argv[1] if len(sys.argv) > 1 else ""
    try:
        data = json.load(sys.stdin) if not sys.stdin.isatty() else {}
    except json.JSONDecodeError:
        data = {}
    try:
        {"pre-tool": pre_tool, "post-tool": post_tool, "session-start": session_start}[mode](data)
    except SystemExit:
        raise
    except Exception as e:  # never block work because the guard itself broke
        print(f"guard.py {mode}: internal error ignored: {e}", file=sys.stderr)
    sys.exit(0)


if __name__ == "__main__":
    main()
