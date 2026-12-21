#!/usr/bin/env python3
# kit-owned: docs-factory
"""Copy the kit into a repository (§16). Stdlib only.

  sync_kit.py TARGET [--mode kit|plugin] [--dry-run]

Rules:
- Kit-owned files are created when missing and overwritten only while the target's copy still carries the
  kit-owned marker. A target copy without the marker was changed locally: it is skipped and reported.
- Repository-specific files are created from docs/templates/repo/ only when missing, with the template's marker
  line removed, and are never overwritten.
- --mode kit (default) also installs the factory skills (.claude/skills and the .agents/skills mirror for Codex and
  other Agent Skills tools) and merges the guard hooks into .claude/settings.json.
- --mode plugin leaves skills and hooks to the docs-factory Claude Code plugin.
"""
from __future__ import annotations

import argparse
import json
import shutil
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import docslib as dl  # noqa: E402

KIT = HERE.parent.parent  # the kit root (this file is <kit>/tools/docs/sync_kit.py)

KIT_OWNED_GLOBS = [
    "docs/DOCS_CONSTITUTION.md",
    "docs/templates/**/*",
    "tools/docs/*.py",
    "tools/docs/*.sh",
    "tools/docs/hooks/*.py",
    ".markdownlint-cli2.jsonc",
    ".github/pull_request_template.md",
]
SKILL_GLOBS = [".claude/skills/factory*/**/*"]

REPO_FILES = {  # template under docs/templates/repo/ -> target path
    "AGENTS.md": "AGENTS.md",
    "CLAUDE.md": "CLAUDE.md",
    "CHANGELOG.md": "CHANGELOG.md",
    "SECURITY.md": "SECURITY.md",
    "docs-README.md": "docs/README.md",
    "pre-commit-config.yaml": ".pre-commit-config.yaml",
    "github/workflows-docs.yml": ".github/workflows/docs.yml",
}
ALWAYS_FOLDERS = ["work", "specs", "adr"]   # folders every repository on the factory line uses from day one

HOOKS = {
    "SessionStart": {"hooks": [{"type": "command", "command": "python3 \"$CLAUDE_PROJECT_DIR/tools/docs/hooks/guard.py\" session-start"}]},
    "PreToolUse": {"matcher": "Write|Edit|MultiEdit|Bash", "hooks": [{"type": "command", "command": "python3 \"$CLAUDE_PROJECT_DIR/tools/docs/hooks/guard.py\" pre-tool"}]},
    "PostToolUse": {"matcher": "Write|Edit|MultiEdit", "hooks": [{"type": "command", "command": "python3 \"$CLAUDE_PROJECT_DIR/tools/docs/hooks/guard.py\" post-tool"}]},
}
DENY = ["Bash(python3 tools/docs/factory.py approve:*)", "Bash(python tools/docs/factory.py approve:*)"]


def strip_template_marker(text: str) -> str:
    lines = [l for l in text.splitlines() if dl.KIT_MARKER not in l and l.strip() not in ("# kit-owned: docs-factory template",)]
    return "\n".join(lines).lstrip("\n") + "\n"


class Sync:
    def __init__(self, target: Path, mode: str, dry: bool):
        self.t, self.mode, self.dry = target, mode, dry
        self.log: list[str] = []

    def write(self, dst: Path, data: bytes, action: str):
        self.log.append(f"{action:<10} {dst.relative_to(self.t).as_posix()}")
        if not self.dry:
            dst.parent.mkdir(parents=True, exist_ok=True)
            dst.write_bytes(data)
            if dst.suffix in (".py", ".sh"):
                dst.chmod(0o755)

    def kit_file(self, src: Path, rel: str):
        dst = self.t / rel
        data = src.read_bytes()
        if not dst.exists():
            self.write(dst, data, "create")
        elif dst.read_bytes() == data:
            return
        elif dl.KIT_OWNED_MARK.encode() in dst.read_bytes():
            self.write(dst, data, "update")
        else:
            self.log.append(f"{'skip':<10} {rel} (changed locally: no kit-owned marker; merge by hand)")

    def repo_file(self, src: Path, rel: str):
        dst = self.t / rel
        if dst.exists():
            return
        self.write(dst, strip_template_marker(src.read_text(encoding="utf-8")).encode(), "create")

    def run(self):
        globs = KIT_OWNED_GLOBS + (SKILL_GLOBS if self.mode == "kit" else [])
        for g in globs:
            for src in sorted(KIT.glob(g)):
                if src.is_file() and "__pycache__" not in src.parts:
                    self.kit_file(src, src.relative_to(KIT).as_posix())
        if self.mode == "kit":   # Codex and other Agent Skills tools read .agents/skills (identical copies)
            for src in sorted(KIT.glob(".claude/skills/factory*/**/*")):
                if src.is_file():
                    rel = src.relative_to(KIT / ".claude").as_posix()
                    self.kit_file(src, ".agents/" + rel)
        repo_tpl = KIT / "docs/templates/repo"
        for name, rel in REPO_FILES.items():
            if (repo_tpl / name).exists():
                self.repo_file(repo_tpl / name, rel)
        for folder in sorted((self.t / "docs").iterdir()) if (self.t / "docs").exists() else []:
            if folder.is_dir() and folder.name != "templates":
                f = repo_tpl / "folders" / f"{folder.name}.md"
                if f.exists():
                    self.repo_file(f, f"docs/{folder.name}/README.md")
        for name in ALWAYS_FOLDERS:
            f = repo_tpl / "folders" / f"{name}.md"
            if f.exists():
                self.repo_file(f, f"docs/{name}/README.md")
        if self.mode == "kit":
            self.settings()
        if not (KIT / "docs/DOCS_CONSTITUTION.md").exists():
            self.log.append("warning    the kit has no docs/DOCS_CONSTITUTION.md; copy yours into the kit first")

    def settings(self):
        p = self.t / ".claude" / "settings.json"
        try:
            cfg = json.loads(p.read_text(encoding="utf-8")) if p.exists() else {}
        except json.JSONDecodeError:
            self.log.append("skip       .claude/settings.json (not valid JSON; add the hooks from the README by hand)")
            return
        changed = False
        hooks = cfg.setdefault("hooks", {})
        for event, entry in HOOKS.items():
            lst = hooks.setdefault(event, [])
            cmd = entry["hooks"][0]["command"]
            if not any(h.get("command") == cmd for e in lst for h in e.get("hooks", [])):
                lst.append(entry)
                changed = True
        deny = cfg.setdefault("permissions", {}).setdefault("deny", [])
        for d in DENY:
            if d not in deny:
                deny.append(d)
                changed = True
        plugins = cfg.setdefault("enabledPlugins", {})
        if plugins.get("factory@docs-factory") is not False:   # the kit copy wins; avoid duplicate skills
            plugins["factory@docs-factory"] = False
            changed = True
        if changed:
            self.write(p, (json.dumps(cfg, indent=2) + "\n").encode(), "update" if p.exists() else "create")


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("target")
    ap.add_argument("--mode", choices=("kit", "plugin"), default="kit")
    ap.add_argument("--dry-run", action="store_true")
    a = ap.parse_args(argv)
    target = Path(a.target).resolve()
    if target == KIT.resolve():
        print("sync_kit: the target is the kit itself", file=sys.stderr)
        return 2
    if not target.is_dir():
        print(f"sync_kit: {target} is not a directory", file=sys.stderr)
        return 2
    s = Sync(target, a.mode, a.dry_run)
    s.run()
    for line in s.log:
        print(line)
    print(f"sync_kit: {len([l for l in s.log if l.startswith(('create', 'update'))])} file(s) {'would change' if a.dry_run else 'changed'} in {target}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
