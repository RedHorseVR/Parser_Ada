"""The one smoke test before a build: the critical files exist and are not empty, and the parser parses test_files/TEST.ADA with a perfect round trip.
Run it with the project's own Python:  python app_tree\\tests\\test_smoke.py
The sample is copied to a temporary folder first, so the run leaves nothing in the project."""

import os
import shutil
import sys
import tempfile
import unittest

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
sys.path.insert(0, os.path.join(ROOT, "app"))

import parse_ADA  # noqa: E402

CRITICAL = (
    "app/parse_ADA.py",
    "app/AdaScan.py",
    "app/AdaTree.py",
    "app/AdaToFlow.py",
    "app/FlowToAda.py",
    "app/RoundTrip.py",
    "app_tree/language/ADA/language.json",
    "app_tree/requirements.txt",
    "app_tree/dependencies.json",
    "test_files/TEST.ADA",
    ".zygote/VERSION.txt",
)


class Smoke(unittest.TestCase):
    def test_critical_files_are_there_and_not_empty(self):
        for name in CRITICAL:
            path = os.path.join(ROOT, *name.split("/"))
            self.assertTrue(os.path.isfile(path), "missing: " + name)
            self.assertGreater(os.path.getsize(path), 0, "empty: " + name)

    def test_test_ada_parses_with_a_perfect_round_trip(self):
        with tempfile.TemporaryDirectory() as folder:
            copy = os.path.join(folder, "TEST.ADA")
            shutil.copy(os.path.join(ROOT, "test_files", "TEST.ADA"), copy)
            last = parse_ADA.run(copy)
            self.assertTrue(last.startswith("PARSED:"), last)
            self.assertTrue(os.path.isfile(copy + ".vfc"))


if __name__ == "__main__":
    unittest.main()
