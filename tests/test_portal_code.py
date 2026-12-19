from __future__ import annotations

import sys
import tempfile
import unittest
from pathlib import Path
from unittest import mock

OPERATOR_DIR = Path(__file__).resolve().parent.parent
if str(OPERATOR_DIR) not in sys.path:
    sys.path.insert(0, str(OPERATOR_DIR))

import mentor_portal  # noqa: E402

from swarm.approvals import load_approvals  # noqa: E402


class CodeProposalTests(unittest.TestCase):
    def _valid_form(self, **overrides):
        form = {
            "title": "Fehlende Zeile korrigieren",
            "language": "python",
            "file_path": "scripts/qna_eval.py",
            "description": "Ergänzt die fehlende Prüfung für den Judge-Fallback.",
            "code": "def check():\n    return True\n",
            "test_idea": "Unit-Test mit leerem Judge-Ergebnis",
        }
        form.update(overrides)
        return form

    def test_submit_creates_pending_mentor_code_proposal(self):
        with tempfile.TemporaryDirectory() as tmp:
            approvals = Path(tmp) / "approvals.json"
            with mock.patch.object(mentor_portal, "APPROVALS_PATH", approvals):
                proposal_id, errors = mentor_portal.submit_code_proposal(
                    "alice", self._valid_form()
                )
                self.assertEqual(errors, [])
                self.assertTrue(proposal_id)
                store = load_approvals(approvals)
                item = store["items"][proposal_id]
                self.assertEqual(item["status"], "pending")
                self.assertEqual(item["kind"], "mentor_code")
                self.assertEqual(item["source"], "mentor:alice")
                self.assertEqual(item["submitted_by"], "alice")
                self.assertEqual(item["language"], "python")
                self.assertIn("def check", item["code"])
                self.assertTrue(item["human_approval_required"])
                self.assertEqual(item["changes"][0]["code_preview"], item["code"])

                mine = mentor_portal.mentor_code_proposals("alice")
                self.assertEqual(len(mine), 1)
                self.assertEqual(mine[0]["status"], "pending")
                self.assertEqual(mentor_portal.mentor_code_proposals("bob"), [])

    def test_submit_validates_fields(self):
        with tempfile.TemporaryDirectory() as tmp:
            approvals = Path(tmp) / "approvals.json"
            with mock.patch.object(mentor_portal, "APPROVALS_PATH", approvals):
                _, errors = mentor_portal.submit_code_proposal(
                    "alice",
                    self._valid_form(title="x", language="cobol", code="", description="kurz"),
                )
                self.assertEqual(
                    set(errors), {"title", "language", "description", "code"}
                )
                _, errors2 = mentor_portal.submit_code_proposal(
                    "alice", self._valid_form(code="x" * 20001, file_path="a" * 161)
                )
                self.assertEqual(set(errors2), {"code", "file"})
                self.assertFalse(approvals.exists())

    def test_render_form_has_fields_and_escapes_code(self):
        with tempfile.TemporaryDirectory() as tmp:
            approvals = Path(tmp) / "approvals.json"
            with mock.patch.object(mentor_portal, "APPROVALS_PATH", approvals):
                proposal_id, _ = mentor_portal.submit_code_proposal(
                    "alice", self._valid_form(code="<script>alert(1)</script>")
                )
                self.assertTrue(proposal_id)
                html_de = mentor_portal.render_code_proposal_form("alice", "de")
                self.assertIn("Code vorschlagen", html_de)
                self.assertIn('name="code"', html_de)
                self.assertIn('name="language"', html_de)
                self.assertIn("In Prüfung", html_de)
                html_en = mentor_portal.render_code_proposal_form("alice", "en")
                self.assertIn("Suggest code", html_en)
                self.assertIn("In review", html_en)

    def test_render_escapes_invalid_values(self):
        with tempfile.TemporaryDirectory() as tmp:
            approvals = Path(tmp) / "approvals.json"
            with mock.patch.object(mentor_portal, "APPROVALS_PATH", approvals):
                html_de = mentor_portal.render_code_proposal_form(
                    "alice",
                    "de",
                    values={"title": "<b>x</b>", "code": "<script>bad</script>"},
                    errors=["code"],
                )
                self.assertIn("&lt;b&gt;x&lt;/b&gt;", html_de)
                self.assertNotIn("<script>bad</script>", html_de)
                self.assertIn("Bitte Code einfügen", html_de)


if __name__ == "__main__":
    unittest.main()
