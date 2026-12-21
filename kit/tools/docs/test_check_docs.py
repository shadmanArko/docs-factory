# kit-owned: docs-factory
"""Tests of the document checker. Run: python3 -m unittest discover -s tools/docs -p "test_*.py" -q"""
from __future__ import annotations

import io
import os
import sys
import tempfile
import textwrap
import unittest
from contextlib import redirect_stdout
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import check_docs  # noqa: E402
import docslib as dl  # noqa: E402

os.environ["FACTORY_TODAY"] = "2026-12-21"


def fm(**kw) -> str:
    base = dict(id="ADR-0001", title="Use events", type="adr", status="proposed", owner="Ana",
                created="2026-12-01", last_reviewed="2026-12-01")
    base.update(kw)
    lines = ["---"] + [f"{k}: {v}" for k, v in base.items() if v is not None] + ["---", "", f"# {base['title']}", "", "Body."]
    return "\n".join(lines) + "\n"


class Repo:
    def __init__(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.root = Path(self.tmp.name)
        (self.root / "docs").mkdir()
        (self.root / "docs" / "DOCS_CONSTITUTION.md").write_text(fm(id="DOC-0001", title="Rules", type="standard", status="draft"))

    def write(self, rel: str, text: str):
        p = self.root / rel
        p.parent.mkdir(parents=True, exist_ok=True)
        p.write_text(textwrap.dedent(text) if text.startswith("\n") else text)
        return p

    def check(self, *args) -> tuple[int, str]:
        buf = io.StringIO()
        with redirect_stdout(buf):
            code = check_docs.main(["--root", str(self.root), *args])
        return code, buf.getvalue()


class FrontMatterTests(unittest.TestCase):
    def test_parse_list_and_comment(self):
        meta, _, body, _ = dl.split_front_matter("---\nlinks: [A-0001, B-0002]  # c\ntitle: A # B\n---\n# A\n")
        self.assertEqual(meta["links"], ["A-0001", "B-0002"])
        self.assertEqual(meta["title"], "A")

    def test_nested_rejected(self):
        with self.assertRaises(dl.FrontMatterError):
            dl.split_front_matter("---\na:\n  b: 1\n---\n")

    def test_set_keys_keeps_order(self):
        out = dl.set_front_matter_keys("---\nid: X\nstatus: draft\n---\n# T\n", {"status": "approved", "new": "v"})
        self.assertIn("status: approved\nnew: v\n---", out)


class CheckerTests(unittest.TestCase):
    def setUp(self):
        self.r = Repo()

    def tearDown(self):
        self.r.tmp.cleanup()

    def test_clean_adr(self):
        self.r.write("docs/adr/ADR-0001-use-events.md", fm())
        code, out = self.r.check()
        self.assertEqual(code, 0, out)

    def test_missing_front_matter(self):
        self.r.write("docs/adr/ADR-0001-x.md", "# X\n")
        self.assertIn("DOC001", self.r.check()[1])

    def test_status_not_allowed(self):
        self.r.write("docs/adr/ADR-0001-use-events.md", fm(status="approved"))
        self.assertIn("DOC005", self.r.check()[1])

    def test_wrong_prefix_and_duplicate(self):
        self.r.write("docs/adr/ADR-0001-a.md", fm(title="A"))
        self.r.write("docs/adr/ADR-0001-b.md", fm(title="B"))
        self.r.write("docs/adr/SPEC-0002-c.md", fm(id="SPEC-0002", title="C"))
        out = self.r.check()[1]
        self.assertIn("DOC007", out)
        self.assertIn("DOC006", out)

    def test_file_name_mismatch(self):
        self.r.write("docs/adr/ADR-0002-use-events.md", fm())
        self.assertIn("DOC008", self.r.check()[1])

    def test_accepted_adr_needs_decision_makers(self):
        self.r.write("docs/adr/ADR-0001-use-events.md", fm(status="accepted"))
        out = self.r.check()[1]
        self.assertIn("DOC009", out)
        self.assertIn("decision_makers", out)

    def test_superseded_needs_target(self):
        self.r.write("docs/adr/ADR-0001-use-events.md", fm(status="superseded", superseded_by="ADR-0009"))
        self.assertIn("DOC010", self.r.check()[1])

    def test_unknown_link_and_cross_repo_link(self):
        self.r.write("docs/adr/ADR-0001-use-events.md", fm(links="[RFC-0004, platform-base:ADR-0001]"))
        out = self.r.check()[1]
        self.assertIn("unknown id RFC-0004", out)
        self.assertNotIn("platform-base", out)

    def test_broken_relative_link_ignores_code(self):
        body = fm().replace("Body.", "See [x](missing.md) and `[y](also-missing.md)`.\n\n```\n[z](nope.md)\n```")
        self.r.write("docs/adr/ADR-0001-use-events.md", body)
        out = self.r.check()[1]
        self.assertIn("missing.md", out)
        self.assertNotIn("also-missing", out)
        self.assertNotIn("nope.md", out)

    def test_review_period(self):
        self.r.write("docs/runbooks/RB-0001-x.md", fm(id="RB-0001", title="X", type="runbook", status="active",
                                                      last_reviewed="2026-01-01", review_by="2026-12-01"))
        self.assertIn("DOC014", self.r.check()[1])

    def test_title_heading_mismatch(self):
        self.r.write("docs/adr/ADR-0001-use-events.md", fm().replace("# Use events", "# Something else"))
        self.assertIn("DOC015", self.r.check()[1])

    def test_template_marker_warns_in_draft_fails_in_review(self):
        marker = dl.KIT_MARKER + " template -->\n"
        self.r.write("docs/adr/ADR-0001-use-events.md", fm().replace("Body.", marker))
        code, out = self.r.check()
        self.assertEqual(code, 0, out)
        self.assertIn("DOC016 (warning)", out)
        self.r.write("docs/product/PRFAQ-0001-x.md", fm(id="PRFAQ-0001", title="X", type="prfaq", status="in-review").replace("Body.", marker))
        self.assertIn("DOC016 template", self.r.check()[1])

    def test_requirements_defined_once_in_own_spec(self):
        spec = fm(id="SPEC-0004", title="Inbox", type="spec", status="draft", assurance_level="AL1") + textwrap.dedent("""
            | ID | Requirement | Verification | Priority |
            |---|---|---|---|
            | REQ-0004-01 | The app shall list. | test | must |
            | REQ-0004-01 | Again. | test | must |
            | REQ-0005-01 | Wrong spec. | test | must |

            Traceability: REQ-0004-01: list; REQ-0004-09 is unknown.
            """)
        self.r.write("docs/specs/SPEC-0004-inbox/spec.md", spec)
        out = self.r.check()[1]
        self.assertIn("defined twice", out)
        self.assertIn("its number must be", out)
        self.assertIn("REQ-0004-09 is not defined", out)

    def test_work_item_needs_change_kind(self):
        self.r.write("docs/work/WI-0001-x.md", fm(id="WI-0001", title="X", type="work-item", status="proposed", assurance_level="AL1"))
        self.assertIn("DOC020", self.r.check()[1])

    def test_trace(self):
        spec = fm(id="SPEC-0004", title="Inbox", type="spec", status="approved", assurance_level="AL1",
                  approved_by="Ana", approved_on="2026-12-02", review_by="2027-12-01") + \
            "\n| ID | R | V | P |\n|---|---|---|---|\n| REQ-0004-01 | a | test | must |\n| REQ-0004-02 | b | test | must |\n"
        self.r.write("docs/specs/SPEC-0004-inbox/spec.md", spec)
        self.r.write("tests/test_inbox.py", "def test_req_0004_01_lists():\n    pass\n")
        code, out = self.r.check("--trace", "--strict")
        self.assertEqual(code, 1)
        self.assertIn("untraced: REQ-0004-02", out)
        self.assertIn("1/2", out)

    def test_due(self):
        self.r.write("docs/runbooks/RB-0001-x.md", fm(id="RB-0001", title="X", type="runbook", status="active",
                                                      last_reviewed="2026-09-01", review_by="2026-12-01"))
        code, out = self.r.check("--due", "--strict")
        self.assertEqual(code, 1)
        self.assertIn("OVERDUE", out)


class KitTemplateTests(unittest.TestCase):
    def test_kit_templates_are_valid(self):
        kit = Path(__file__).resolve().parent.parent.parent
        if not (kit / "docs" / "templates").exists():
            self.skipTest("no templates next to the checker")
        buf = io.StringIO()
        with redirect_stdout(buf):
            code = check_docs.main(["--root", str(kit), "--templates"])
        self.assertEqual(code, 0, buf.getvalue())


if __name__ == "__main__":
    unittest.main()
