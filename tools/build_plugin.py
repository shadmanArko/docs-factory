#!/usr/bin/env python3
"""Build the Claude Code plugin in plugin/ from the kit in kit/ (one source of truth for the skills).

  python3 tools/build_plugin.py          regenerate plugin/
  python3 tools/build_plugin.py --check  fail if plugin/ is out of date (CI)

The kit's skills are named factory-<station> and invoked as /factory-<station>. In the plugin, named "factory",
they become /factory:<station>; the conductor "factory" becomes /factory:next.
"""
from __future__ import annotations

import filecmp
import json
import re
import shutil
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
KIT = ROOT / "kit"
PLUGIN = ROOT / "plugin"
sys.path.insert(0, str(KIT / "tools" / "docs"))
import docslib as dl  # noqa: E402

CONDUCTOR = "next"


def plugin_name(skill_dir: str) -> str:
    return CONDUCTOR if skill_dir == "factory" else skill_dir.removeprefix("factory-")


SLASH_RE = re.compile(r"(?<![\w./])/factory(?:-([a-z]+))?(?![-/*:\w])")


def rewrite(text: str) -> str:
    text = re.sub(r"^name: (factory(?:-[a-z]+)?)$", lambda m: f"name: {plugin_name(m.group(1))}", text, count=1, flags=re.M)
    return SLASH_RE.sub(lambda m: f"/factory:{m.group(1) or CONDUCTOR}", text)


RUN_GUARD = """#!/usr/bin/env sh
# Runs the repository's own guard hook (tools/docs/hooks/guard.py), so the kit version pinned in the repository
# decides the rules. Quiet when the repository installed the skills itself (kit mode) or is not on the kit.
mode="$1"
dir="${CLAUDE_PROJECT_DIR:-$PWD}"
if [ -d "$dir/.claude/skills/factory" ]; then exit 0; fi
if [ -f "$dir/tools/docs/hooks/guard.py" ]; then exec python3 "$dir/tools/docs/hooks/guard.py" "$mode"; fi
if [ "$mode" = "session-start" ]; then
  echo "This repository is not on the docs factory yet. Run /factory:init to adopt the kit."
fi
exit 0
"""


def build(out: Path):
    version = dl.kit_version(KIT)
    (out / ".claude-plugin").mkdir(parents=True)
    (out / ".claude-plugin" / "plugin.json").write_text(json.dumps({
        "name": "factory",
        "version": version,
        "description": "Documentation-first software factory: one skill per station of the factory line (intake, shape, "
                       "specify, design, decide, plan, build, verify, review, release, operate, learn), handovers between "
                       "people and agents, and guard hooks that keep approvals with people.",
        "author": {"name": "Shadman Arko"},
        "keywords": ["documentation", "sdlc", "spec-driven", "adr", "handover", "docs-as-code"],
    }, indent=2) + "\n")
    for skill in sorted((KIT / ".claude" / "skills").iterdir()):
        if not skill.is_dir():
            continue
        dst = out / "skills" / plugin_name(skill.name)
        shutil.copytree(skill, dst)
        for f in dst.rglob("*.md"):
            f.write_text(rewrite(f.read_text(encoding="utf-8")), encoding="utf-8")
    hooks = out / "hooks"
    hooks.mkdir()
    (hooks / "run_guard.sh").write_text(RUN_GUARD)
    (hooks / "run_guard.sh").chmod(0o755)
    cmd = lambda mode: {"type": "command", "command": f"\"${{CLAUDE_PLUGIN_ROOT}}/hooks/run_guard.sh\" {mode}"}  # noqa: E731
    (hooks / "hooks.json").write_text(json.dumps({"hooks": {
        "SessionStart": [{"hooks": [cmd("session-start")]}],
        "PreToolUse": [{"matcher": "Write|Edit|MultiEdit|Bash", "hooks": [cmd("pre-tool")]}],
        "PostToolUse": [{"matcher": "Write|Edit|MultiEdit", "hooks": [cmd("post-tool")]}],
    }}, indent=2) + "\n")
    shutil.copytree(KIT, out / "kit", ignore=shutil.ignore_patterns("__pycache__"))
    (out / "README.md").write_text(
        f"# factory plugin {version}\n\nGenerated from `kit/` by `tools/build_plugin.py`; do not edit here.\n"
        "Install: `/plugin marketplace add shadmanArko/docs-factory`, then `/plugin install factory@docs-factory`.\n"
        "Start with `/factory:init` in a repository, then `/factory:intake` for new work and `/factory:next` to continue.\n")


def same_tree(a: Path, b: Path) -> bool:
    cmp = filecmp.dircmp(a, b, ignore=["__pycache__"])
    if cmp.left_only or cmp.right_only or cmp.diff_files or cmp.funny_files:
        print(f"differs: {a} {cmp.left_only + cmp.right_only + cmp.diff_files}")
        return False
    return all(same_tree(a / d, b / d) for d in cmp.common_dirs)


def main() -> int:
    check = "--check" in sys.argv
    with tempfile.TemporaryDirectory() as tmp:
        out = Path(tmp) / "plugin"
        build(out)
        if check:
            ok = PLUGIN.exists() and same_tree(out, PLUGIN)
            print("plugin/ is up to date" if ok else "plugin/ is out of date: run python3 tools/build_plugin.py")
            return 0 if ok else 1
        if PLUGIN.exists():
            shutil.rmtree(PLUGIN)
        shutil.copytree(out, PLUGIN)
    market = ROOT / ".claude-plugin" / "marketplace.json"
    market.parent.mkdir(exist_ok=True)
    market.write_text(json.dumps({
        "name": "docs-factory",
        "description": "Documentation-first software factory for Claude Code: station skills, handovers and guard hooks",
        "owner": {"name": "Shadman Arko"},
        "plugins": [{"name": "factory", "source": "./plugin", "description": "Documentation-first software factory skills and guard hooks",
                     "version": dl.kit_version(KIT)}],
    }, indent=2) + "\n")
    print(f"built plugin/ (kit {dl.kit_version(KIT)}) and .claude-plugin/marketplace.json")
    return 0


if __name__ == "__main__":
    sys.exit(main())
