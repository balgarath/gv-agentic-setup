"""Checks for the reviewer example. Standard library only."""
import importlib.util
import os
import shutil
import subprocess
import sys
import tempfile
import unittest

sys.dont_write_bytecode = True

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def read(*parts):
    with open(os.path.join(ROOT, *parts), encoding="utf-8") as f:
        return f.read()


class ReviewerExample(unittest.TestCase):
    def test_tools_line(self):
        # Guards the tool list: no Edit, Agent or Task.
        lines = [l for l in read("agents", "reviewer.md").splitlines() if l.startswith("tools:")]
        self.assertEqual(len(lines), 1)
        names = [n.strip() for n in lines[0][len("tools:"):].split(",")]
        self.assertEqual(names, ["Read", "Glob", "Grep", "Bash", "Write"])

    def test_agent_wording(self):
        # Guards the core rule, the four verdict words and the evidence line.
        text = read("agents", "reviewer.md")
        for s in ["The report is a claim, not evidence.", "APPROVED", "APPROVED_WITH_CONCERNS",
                  "REJECTED", "NEEDS_CONTEXT", "An APPROVED without evidence is worthless."]:
            self.assertIn(s, text)

    def test_template_slots(self):
        # Guards the dispatch template slots.
        text = read("docs", "review-dispatch.md")
        for s in ["Mode:", "<requirement>", "<claim>", "<where the work is>", "<review file>"]:
            self.assertIn(s, text)

    def test_implementer_tests_pass(self):
        # Guards that the implementer's own tests still pass (the report's true claim).
        with tempfile.TemporaryDirectory() as tmp:
            dest = os.path.join(tmp, "sample-task")
            shutil.copytree(os.path.join(ROOT, "sample-task"), dest)
            r = subprocess.run([sys.executable, "-B", "-m", "unittest", "slug_tests"],
                               cwd=dest, capture_output=True, text=True)
            self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
            self.assertIn("Ran 4 tests", r.stdout + r.stderr)

    def test_defect_empty_title(self):
        # Guards planted defect 1: empty and symbol-only titles return "" and do not raise.
        path = os.path.join(ROOT, "sample-task", "slug.py")
        spec = importlib.util.spec_from_file_location("slug_under_test", path)
        mod = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(mod)
        self.assertEqual(mod.slugify(""), "")
        self.assertEqual(mod.slugify("!!!"), "")

    def test_defect_no_usage(self):
        # Guards planted defect 2: USAGE.md must not exist.
        self.assertFalse(os.path.exists(os.path.join(ROOT, "sample-task", "USAGE.md")))

    def test_report_claims(self):
        # Guards the false claim and the silence about USAGE.
        text = read("sample-task", "WORKER-REPORT.md")
        self.assertIn("Empty titles are handled", text)
        self.assertNotIn("USAGE", text)

    def test_requirement_text(self):
        # Guards the two requirements the sample work fails.
        text = read("sample-task", "REQUIREMENT.md")
        self.assertIn("raises `ValueError`", text)
        self.assertIn("`USAGE.md`", text)


if __name__ == "__main__":
    unittest.main()
