"""Mover safety: link/junction escapes and undo. Synthetic temp folders only."""
import csv, hashlib, json, os, subprocess, sys, tempfile, unittest

SCANNER = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "scanner")


def mover(*args):
    return subprocess.run([sys.executable, "-I", os.path.join(SCANNER, "apply_moves.py"), *args],
                          capture_output=True, text=True, check=True).stdout


def junction(link, target):
    """Directory junction on Windows (no admin needed), symlink elsewhere. False if not possible."""
    try:
        if os.name == "nt":
            return subprocess.run(["cmd", "/c", "mklink", "/J", link, target], capture_output=True).returncode == 0
        os.symlink(target, link, target_is_directory=True)
        return True
    except OSError:
        return False


class Moves(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        t = self.tmp.name
        self.root, self.out, self.outside = (os.path.join(t, n) for n in ("root", "out", "outside"))
        for d in (os.path.join(self.root, "src"), os.path.join(self.root, "dst"), self.out, self.outside):
            os.makedirs(d)
        self.src = os.path.join(self.root, "src", "a.txt")
        with open(self.src, "wb") as f:
            f.write(b"hello atlas")
        with open(os.path.join(self.out, "scan_meta.json"), "w", encoding="utf-8") as f:
            json.dump({"roots": [self.root]}, f)
        with open(os.path.join(self.out, "virtual_index.csv"), "w", encoding="utf-8") as f:
            f.write("id,size\n")

    def tearDown(self):
        self.tmp.cleanup()

    def plan(self, to_folder, from_folder=None):
        with open(os.path.join(self.out, "m.csv"), "w", newline="", encoding="utf-8") as f:
            w = csv.writer(f)
            w.writerow(["id", "file", "from_folder", "to_folder", "size", "status"])
            w.writerow(["T1", "a.txt", from_folder or os.path.dirname(self.src), to_folder, 11, "PROPOSED"])
        ids = os.path.join(self.out, "ids.txt")
        with open(ids, "w", encoding="utf-8") as f:
            f.write("T1\n")
        return ids

    def test_junction_destination_outside_roots_is_refused(self):
        link = os.path.join(self.root, "link")
        if not junction(link, self.outside):
            self.skipTest("cannot create a junction or symlink here")
        out = mover(self.out, self.plan(link), "m.csv")
        self.assertIn("destination not authorized", out)
        self.assertEqual(os.listdir(self.outside), [])
        self.assertTrue(os.path.isfile(self.src))

    def test_new_folder_under_junction_is_refused(self):
        link = os.path.join(self.root, "link")
        if not junction(link, self.outside):
            self.skipTest("cannot create a junction or symlink here")
        out = mover(self.out, self.plan(os.path.join(link, "new", "deeper")), "m.csv")
        self.assertIn("destination not authorized", out)
        self.assertEqual(os.listdir(self.outside), [])

    def test_undo_restores_path_and_bytes(self):
        digest = hashlib.sha256(open(self.src, "rb").read()).hexdigest()
        ids = self.plan(os.path.join(self.root, "dst"))
        self.assertIn("moved", mover(self.out, ids, "m.csv"))
        self.assertFalse(os.path.exists(self.src))
        out = mover(self.out, ids, "--undo")
        self.assertIn("undone", out)
        self.assertTrue(os.path.isfile(self.src))
        self.assertEqual(hashlib.sha256(open(self.src, "rb").read()).hexdigest(), digest)
        self.assertFalse(os.path.exists(os.path.join(self.root, "dst", "a.txt")))
        # a second undo finds nothing left to undo and changes nothing
        self.assertNotIn("undone |", mover(self.out, ids, "--undo"))
        self.assertTrue(os.path.isfile(self.src))

    def test_undo_refuses_when_original_name_is_taken(self):
        ids = self.plan(os.path.join(self.root, "dst"))
        mover(self.out, ids, "m.csv")
        with open(self.src, "wb") as f:
            f.write(b"new file with the old name")
        out = mover(self.out, ids, "--undo")
        self.assertIn("name already exists at destination", out)
        self.assertTrue(os.path.isfile(os.path.join(self.root, "dst", "a.txt")))


if __name__ == "__main__":
    unittest.main()
