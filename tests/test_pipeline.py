"""End-to-end check of the scanner on a synthetic folder tree (no personal data).

Run: python -I -m unittest discover -s tests -v
"""
import csv, hashlib, json, os, subprocess, sys, tempfile, unittest

HERE = os.path.dirname(os.path.abspath(__file__))
SCANNER = os.path.join(HERE, "..", "scanner")


def run(script, *args):
    return subprocess.run([sys.executable, "-I", os.path.join(SCANNER, script), *args],
                          capture_output=True, text=True, check=True).stdout


def snapshot(root):
    """path -> (size, mtime, sha256) for every file under root."""
    out = {}
    for d, _, fs in os.walk(root):
        for f in fs:
            p = os.path.join(d, f)
            out[p] = (os.path.getsize(p), os.stat(p).st_mtime_ns, hashlib.sha256(open(p, "rb").read()).hexdigest())
    return out


class Pipeline(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.tmp = tempfile.TemporaryDirectory()
        t = cls.tmp.name
        cls.root, cls.out = os.path.join(t, "root"), os.path.join(t, "out")
        files = {
            "Projects/rag-demo/main.py": b"print('hi')\n",
            "Projects/rag-demo/notes.md": b"# notes\n",
            "Downloads/report.pdf": b"%PDF-1.4 same bytes" * 50,
            "Downloads/report (1).pdf": b"%PDF-1.4 same bytes" * 50,   # exact duplicate
            "Downloads/holiday.jpg": b"\xff\xd8\xff" + b"x" * 300,
            "Downloads/bank statement.pdf": b"%PDF sensitive" * 10,    # sensitive by name
            "Downloads/New folder/thing.txt": b"generic folder",
            "Docs/Resume 2026.docx": b"PK resume" * 20,
            "Docs/empty/.keep": b"",
        }
        for rel, data in files.items():
            p = os.path.join(cls.root, *rel.split("/"))
            os.makedirs(os.path.dirname(p), exist_ok=True)
            open(p, "wb").write(data)
        os.remove(os.path.join(cls.root, "Docs", "empty", ".keep"))
        cls.n_files = len(files) - 1
        cls.before = snapshot(cls.root)
        run("scan_universe.py", cls.out, cls.root)
        run("analyze_universe.py", cls.out)
        cls.data = json.load(open(os.path.join(cls.out, "universe_data.json"), encoding="utf-8"))

    @classmethod
    def tearDownClass(cls):
        cls.tmp.cleanup()

    def test_1_scan_and_analyze_leave_files_untouched(self):
        self.assertEqual(snapshot(self.root), self.before)

    def test_2_totals_match_the_tree(self):
        self.assertEqual(self.data["totals"]["files"], self.n_files)
        self.assertEqual(self.data["totals"]["bytes"], sum(v[0] for v in self.before.values()))

    def test_3_exact_duplicate_found_by_hash(self):
        self.assertEqual(self.data["totals"]["dupGroups"], 1)
        self.assertEqual(self.data["totals"]["dupExtra"], 1)

    def test_4_sensitive_name_flagged_and_hidden(self):
        self.assertGreaterEqual(self.data["totals"]["sensitive"], 1)
        self.assertNotIn("bank statement.pdf", json.dumps(self.data))

    def test_5_generic_and_empty_folders(self):
        self.assertTrue(any(p.endswith("New folder") for p in self.data["genericFolders"]))
        self.assertTrue(any(p.endswith("empty") for p in self.data["emptyFolders"]))

    def test_6_apply_moves_safety(self):
        dl = os.path.join(self.root, "Downloads")
        size = os.path.getsize(os.path.join(dl, "holiday.jpg"))
        outside = os.path.join(self.tmp.name, "elsewhere")
        rows = [  # id, file, from, to, size
            ("M1", "holiday.jpg", dl, os.path.join(self.root, "Pictures"), size),            # allowed
            ("M2", "report.pdf", dl, outside, os.path.getsize(os.path.join(dl, "report.pdf"))),  # outside roots
            ("M3", "notes.md", os.path.join(self.root, "Projects", "rag-demo"), dl, 999),     # recorded size differs -> changed since scan
            ("M4", "report (1).pdf", dl, dl, os.path.getsize(os.path.join(dl, "report (1).pdf"))),  # exists already
            ("M5", "missing.txt", dl, dl, 1),                                                   # source missing
            ("M6", "thing.txt", os.path.join(dl, "New folder"), dl, 14),                        # not approved
        ]
        man = os.path.join(self.out, "test_manifest.csv")
        with open(man, "w", newline="", encoding="utf-8") as f:
            w = csv.writer(f)
            w.writerow(["id", "file", "from_folder", "to_folder", "size", "status"])
            for r in rows:
                w.writerow([*r, "PROPOSED"])
        ids = os.path.join(self.out, "ids.txt")
        open(ids, "w").write("M1\nM2\nM3\nM4\nM5\n")
        dry = run("apply_moves.py", self.out, ids, "test_manifest.csv", "--dry-run")
        self.assertEqual(snapshot(self.root), self.before, "dry run must not change anything")
        self.assertEqual(dry.count("ok (dry run)"), 1)
        out = run("apply_moves.py", self.out, ids, "test_manifest.csv")
        self.assertIn("moved | holiday.jpg", out)
        self.assertIn("destination not authorized", out)
        self.assertIn("source changed since scan", out)
        self.assertIn("name already exists at destination", out)
        self.assertIn("source missing", out)
        self.assertNotIn("thing.txt", out)
        self.assertTrue(os.path.isfile(os.path.join(self.root, "Pictures", "holiday.jpg")))
        self.assertFalse(os.path.exists(outside))
        log = list(csv.DictReader(open(os.path.join(self.out, "movement_log.csv"), encoding="utf-8")))
        moved = [r for r in log if r["result"] == "moved"]
        self.assertEqual(len(moved), 1)
        self.assertTrue(moved[0]["to"].endswith("holiday.jpg"))  # log holds both paths, so the move can be undone


if __name__ == "__main__":
    unittest.main()
