"""Check the licence filter against both published question banks."""

import json
from pathlib import Path
import subprocess
import sys
import unittest


ROOT = Path(__file__).resolve().parent
SCRIPT = ROOT / "filter_questions.py"


def run_filter(*args):
    return subprocess.check_output([sys.executable, SCRIPT, *args], cwd=ROOT)


class LicenseFilterTests(unittest.TestCase):
    def test_published_class_b(self):
        for suffix in ("", "_de"):
            with self.subTest(language=suffix or "en"):
                stem = "driving_theory_questions" + suffix
                expected = json.loads((ROOT / (stem + "_b.json")).read_bytes())
                actual = json.loads(run_filter("b", "--bank", stem + ".json"))
                self.assertEqual(len(actual), len(expected))
                self.assertTrue(actual == expected, "Class B differs from the published bank")

    def test_classes_and_question_order(self):
        from filter_questions import filter_questions, license_classes

        for suffix in ("", "_de"):
            path = ROOT / f"driving_theory_questions{suffix}.json"
            bank = json.loads(path.read_bytes())
            counts = dict(line.split() for line in run_filter("--list", "--bank", path).decode().splitlines())
            classes = {tag for q in bank if q["question_id"].startswith("2.") for tag in q["licenses"]}
            self.assertEqual(set(counts), classes)
            self.assertEqual(license_classes(bank), sorted(classes))
            for tag in classes:
                with self.subTest(language=suffix or "en", license=tag):
                    selected = filter_questions(bank, tag)
                    self.assertEqual(len(selected), int(counts[tag]))
                    self.assertEqual(selected, [
                        q for q in bank if q["question_id"].startswith("1.") or tag in q["licenses"]
                    ])
                    self.assertEqual(filter_questions(bank, tag, specific_only=True), [
                        q for q in bank if tag in q["licenses"]
                    ])

    def test_specific_only_cli(self):
        items = json.loads(run_filter("a1", "--specific-only"))
        self.assertTrue(items)
        self.assertTrue(all(q["question_id"].startswith("2.") and "A1" in q["licenses"] for q in items))

    def test_unknown_class_never_returns_just_the_common_questions(self):
        result = subprocess.run([sys.executable, SCRIPT, "unknown"], cwd=ROOT, capture_output=True)
        self.assertEqual(result.returncode, 2)
        self.assertIn(b"Choose one of", result.stderr)
        self.assertEqual(result.stdout, b"")


if __name__ == "__main__":
    unittest.main()
