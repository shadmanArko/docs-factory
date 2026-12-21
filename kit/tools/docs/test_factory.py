# kit-owned: docs-factory
"""Tests of the factory CLI and the guard hooks, end to end in a throwaway repository."""
from __future__ import annotations

import io
import json
import os
import subprocess
import sys
import tempfile
import unittest
from contextlib import redirect_stdout, redirect_stderr
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import docslib as dl  # noqa: E402
import factory  # noqa: E402

KIT = HERE.parent.parent


def run(root: Path, *args, env=None) -> tuple[int, str]:
    out, err = io.StringIO(), io.StringIO()
    old = dict(os.environ)
    os.environ.update(env or {})
    try:
        with redirect_stdout(out), redirect_stderr(err):
            try:
                code = factory.main(["--root", str(root), *args])
            except SystemExit as e:
                code = e.code if isinstance(e.code, int) else 1
    finally:
        os.environ.clear()
        os.environ.update(old)
    return code, out.getvalue() + err.getvalue()


def guard(root: Path, mode: str, payload: dict) -> str:
    p = subprocess.run([sys.executable, str(HERE / "hooks" / "guard.py"), mode], input=json.dumps({"cwd": str(root), **payload}),
                       capture_output=True, text=True)
    return p.stdout


@unittest.skipUnless((KIT / "docs" / "templates" / "work-item.md").exists(), "needs the kit's templates")
class FactoryFlowTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.root = Path(self.tmp.name)
        subprocess.run(["git", "init", "-q"], cwd=self.root)
        subprocess.run(["git", "config", "user.name", "Ana Tester"], cwd=self.root)
        subprocess.run([sys.executable, str(KIT / "tools" / "docs" / "sync_kit.py"), str(self.root)], capture_output=True)
        os.environ["FACTORY_TODAY"] = "2026-12-21"
        for var in ("CLAUDECODE", "CLAUDE_CODE_ENTRYPOINT"):
            os.environ.pop(var, None)
        self.approve_env = {"FACTORY_TEST": "1", "FACTORY_TEST_APPROVER": "Ana Tester"}

    def tearDown(self):
        self.tmp.cleanup()

    def wi_path(self):
        return next((self.root / "docs" / "work").glob("WI-0001-*.md"))

    def test_route_by_kind_and_level(self):
        self.assertEqual(dl.route_for("bugfix", "AL1"), ["intake", "fix-test", "verify", "review", "release"])
        r = dl.route_for("feature", "AL3", new_capability=True)
        for k in ("shape", "rfc", "architecture", "threat-model", "acceptance-tests", "runbook", "slo"):
            self.assertIn(k, r)
        self.assertNotIn("threat-model", dl.route_for("feature", "AL1"))

    def test_full_feature_flow(self):
        code, out = run(self.root, "intake", "Phone approvals", "--kind", "feature", "--al", "AL1", "--need", "Managers need it.")
        self.assertEqual(code, 0, out)
        self.assertIn("WI-0001", out)
        # an agent may not approve
        code, out = run(self.root, "approve", "WI-0001", env={"CLAUDECODE": "1"})
        self.assertEqual(code, 3, out)
        # the person approves intake
        code, out = run(self.root, "approve", "WI-0001", env=self.approve_env)
        self.assertEqual(code, 0, out)
        code, out = run(self.root, "new", "spec", "Phone approvals", "--wi", "WI-0001")
        self.assertIn("SPEC-0001", out)
        spec = next((self.root / "docs" / "specs").glob("SPEC-0001-*/spec.md"))
        self.assertIn("REQ-0001-01", spec.read_text())
        self.assertIn("SPEC-0001", dl.load_doc(self.root, self.wi_path()).links())
        # agent gates cannot close a person's gate
        code, out = run(self.root, "pass", "WI-0001", "plan", "--evidence", "x")
        self.assertNotEqual(code, 0)
        self.assertIn("person's gate", out)
        # claim / one task at a time / done
        self.assertEqual(run(self.root, "claim", "SPEC-0001", "T-01", "--who", "Ana/claude")[0], 0)
        code, out = run(self.root, "claim", "SPEC-0001", "T-01", "--who", "Bo")
        self.assertIn("already", out)
        self.assertEqual(run(self.root, "done", "SPEC-0001", "T-01")[0], 0)
        self.assertIn("- [x] T-01", (spec.parent / "tasks.md").read_text())
        # an unfinished draft (template marker still there) cannot be approved
        code, out = run(self.root, "approve", "SPEC-0001", env=self.approve_env)
        self.assertNotEqual(code, 0)
        self.assertIn("template marker", out)
        spec.write_text("\n".join(l for l in spec.read_text().splitlines() if dl.KIT_MARKER not in l) + "\n")
        # spec approval fills keys and review_by
        code, out = run(self.root, "approve", "SPEC-0001", env=self.approve_env)
        self.assertEqual(code, 0, out)
        meta = dl.load_doc(self.root, spec).meta
        self.assertEqual(meta["status"], "approved")
        self.assertEqual(meta["approved_by"], "Ana Tester")
        self.assertEqual(meta["review_by"], "2027-12-21")
        # handover appears on the board
        run(self.root, "handover", "WI-0001", "--did", "Drafted spec", "--next", "/factory-plan SPEC-0001", "--agent", "claude")
        code, out = run(self.root, "status", "--brief")
        self.assertIn("next: /factory-plan SPEC-0001", out)
        self.assertIn("WI-0001 Phone approvals", out)
        route = dl.get_section(dl.load_doc(self.root, self.wi_path()).body, "Route")
        self.assertIn("- [x] **specify**", route)
        self.assertIn("- [ ] **plan**", route)

    def test_handover_block_sets_blocked(self):
        run(self.root, "intake", "X", "--kind", "bugfix", "--al", "AL1")
        run(self.root, "approve", "WI-0001", env=self.approve_env)
        run(self.root, "handover", "WI-0001", "--did", "a", "--next", "b", "--blocked", "waiting for Ana")
        self.assertEqual(dl.load_doc(self.root, self.wi_path()).status, "blocked")

    def test_next_id_never_reuses_deleted_numbers(self):
        run(self.root, "new", "adr", "First decision")
        subprocess.run(["git", "add", "-A"], cwd=self.root)
        subprocess.run(["git", "commit", "-qm", "x", "--no-gpg-sign"], cwd=self.root, env={**os.environ, "GIT_AUTHOR_EMAIL": "a@b", "GIT_COMMITTER_EMAIL": "a@b"})
        next(self.root.glob("docs/adr/ADR-0001-*.md")).unlink()
        self.assertEqual(run(self.root, "next-id", "adr")[1].strip(), "ADR-0002")

    def test_guard_blocks_agent_approval_and_gate_log(self):
        run(self.root, "intake", "X", "--kind", "feature", "--al", "AL1")
        wi = self.wi_path()
        text = wi.read_text()
        out = guard(self.root, "pre-tool", {"tool_name": "Edit", "tool_input": {"file_path": str(wi), "old_string": "status: proposed", "new_string": "status: active"}})
        self.assertIn('"deny"', out)
        out = guard(self.root, "pre-tool", {"tool_name": "Bash", "tool_input": {"command": "python3 tools/docs/factory.py approve WI-0001"}})
        self.assertIn('"deny"', out)
        out = guard(self.root, "pre-tool", {"tool_name": "Edit", "tool_input": {"file_path": str(wi), "old_string": "## Gate log\n", "new_string": "## Gate log\n\n- 2026-12-21 · plan · approved · me\n"}})
        self.assertIn('"deny"', out)
        out = guard(self.root, "pre-tool", {"tool_name": "Edit", "tool_input": {"file_path": str(self.root / "tools/docs/factory.py"), "old_string": "a", "new_string": "b"}})
        self.assertIn("kit-owned", out)
        ok = guard(self.root, "pre-tool", {"tool_name": "Edit", "tool_input": {"file_path": str(wi), "old_string": "## Need", "new_string": "## Need\n\nMore."}})
        self.assertEqual(ok.strip(), "")
        self.assertIn("## Need", text)

    def test_guard_post_tool_reports_errors(self):
        p = self.root / "docs" / "adr" / "ADR-0001-x.md"
        p.parent.mkdir(parents=True, exist_ok=True)
        p.write_text("# no front matter\n")
        out = guard(self.root, "post-tool", {"tool_name": "Write", "tool_input": {"file_path": str(p)}})
        self.assertIn("DOC001", out)

    def test_session_start_prints_board(self):
        run(self.root, "intake", "X", "--kind", "feature", "--al", "AL1")
        out = guard(self.root, "session-start", {})
        self.assertIn("WI-0001", out)


if __name__ == "__main__":
    unittest.main()
