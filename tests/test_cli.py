"""Scripts reject bad arguments with a usage message instead of a traceback."""
import os, subprocess, sys, tempfile, unittest

SCANNER = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "scanner")


def run(script, *args):
    return subprocess.run([sys.executable, "-I", os.path.join(SCANNER, script), *args], capture_output=True, text=True)


class Cli(unittest.TestCase):
    def test_missing_arguments(self):
        for s in ("scan_universe.py", "analyze_universe.py", "apply_moves.py"):
            p = run(s)
            self.assertEqual(p.returncode, 2, s)
            self.assertIn("usage:", p.stderr, s)
            self.assertNotIn("Traceback", p.stderr, s)

    def test_scan_rejects_missing_root(self):
        with tempfile.TemporaryDirectory() as t:
            p = run("scan_universe.py", os.path.join(t, "out"), os.path.join(t, "nope"))
            self.assertEqual(p.returncode, 2)
            self.assertIn("not a folder", p.stderr)

    def test_analyze_rejects_folder_without_scan(self):
        with tempfile.TemporaryDirectory() as t:
            p = run("analyze_universe.py", t)
            self.assertEqual(p.returncode, 2)
            self.assertIn("run scan_universe.py first", p.stderr)


if __name__ == "__main__":
    unittest.main()
