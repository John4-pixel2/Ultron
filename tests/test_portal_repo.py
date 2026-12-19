from __future__ import annotations

import sys
import unittest
from pathlib import Path

OPERATOR_DIR = Path(__file__).resolve().parent.parent
if str(OPERATOR_DIR) not in sys.path:
    sys.path.insert(0, str(OPERATOR_DIR))

import mentor_portal  # noqa: E402


class PortalRepoTests(unittest.TestCase):
    def test_german_welcome_links_ultron_and_project_repo(self):
        html_text = mentor_portal.render_welcome(None, lang="de")
        self.assertIn("Projekt &amp; Setup", html_text)
        self.assertIn("https://github.com/John4-pixel2/Ultron", html_text)
        self.assertIn("https://github.com/John4-pixel2/master-sommelier-hybrid", html_text)
        self.assertIn("git clone https://github.com/John4-pixel2/Ultron.git", html_text)
        self.assertIn("python3.13 -m venv .venv", html_text)
        self.assertIn("python setup.py", html_text)
        self.assertIn("python main.py", html_text)
        self.assertIn("Universal Installment Agent", html_text)
        self.assertIn("kein Submodul", html_text)

    def test_english_welcome_links_ultron_and_project_repo(self):
        html_text = mentor_portal.render_welcome(None, lang="en")
        self.assertIn("Project &amp; setup", html_text)
        self.assertIn("https://github.com/John4-pixel2/Ultron", html_text)
        self.assertIn("https://github.com/John4-pixel2/master-sommelier-hybrid", html_text)
        self.assertIn("git clone https://github.com/John4-pixel2/Ultron.git", html_text)
        self.assertIn("python setup.py", html_text)
        self.assertIn("Universal Installment Agent", html_text)
        self.assertIn("not a submodule", html_text)

    def test_terms_page_greets_mentor_in_de_and_en(self):
        html_de = mentor_portal.render_terms(mentor_portal.load_terms("de"), "de")
        self.assertIn("Hallo Master", html_de)
        self.assertIn("willkommen im Projekt", html_de)
        self.assertIn("Zurück zum Mentor-Portal", html_de)
        html_en = mentor_portal.render_terms(mentor_portal.load_terms("en"), "en")
        self.assertIn("Hello Master", html_en)
        self.assertIn("welcome to the project", html_en)
        self.assertIn("Back to the Mentor Portal", html_en)


if __name__ == "__main__":
    unittest.main()
