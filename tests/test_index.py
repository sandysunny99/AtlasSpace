"""Index, storage and duplicate endpoints on a synthetic tree."""
import os, shutil, sys, time, unittest

sys.path.insert(0, os.path.dirname(__file__))
from test_server import Base  # noqa: E402


class Index(Base):
    def setUp(self):
        super().setUp()
        d = os.path.join(self.root, "dups")
        os.makedirs(os.path.join(d, "a"), exist_ok=True)
        os.makedirs(os.path.join(d, "b"), exist_ok=True)
        big = os.urandom(200_000)
        for rel, data in {"a/big.bin": big, "b/big copy.bin": big, "b/near.bin": big[:-1] + b"x",
                          "a/small.txt": b"same", "b/small.txt": b"same", "b/empty1.txt": b"", "a/empty2.txt": b"",
                          "a/secret password.txt": b"same"}.items():
            with open(os.path.join(d, *rel.split("/")), "wb") as f:
                f.write(data)

    def tearDown(self):
        shutil.rmtree(os.path.join(self.root, "dups"), ignore_errors=True)
        super().tearDown()

    def build(self):
        job = self.post("/api/index", {"root": "0"})["job"]
        for _ in range(300):
            j = next(j for j in self.get("/api/jobs")["jobs"] if j["id"] == job)
            if j["state"] != "running":
                return j
            time.sleep(0.05)
        self.fail("index job did not finish")

    def test_a_needs_index_first(self):
        self.assertEqual(self.get("/api/duplicates", 409, root="0", path="")["error"] and 409, 409)

    def test_duplicates_storage_and_reuse(self):
        j = self.build()
        self.assertEqual(j["state"], "done", j)
        d = self.get("/api/duplicates", root="0", path="dups")
        sets = sorted(sorted(i["path"] for i in g["items"]) for g in d["groups"])
        # near.bin differs only in its last byte: same size and head, different full hash -> not a duplicate
        # empty files and sensitive names are never grouped (never opened)
        self.assertEqual(sets, [["dups/a/big.bin", "dups/b/big copy.bin"], ["dups/a/small.txt", "dups/b/small.txt"]])
        self.assertEqual(d["wasted"], 200_000 + 4)
        s = self.get("/api/storage", root="0", path="dups")
        self.assertEqual(s["files"], 8)
        self.assertEqual(s["size"], 3 * 200_000 + 3 * 4)
        self.assertEqual({c["name"] for c in s["children"]}, {"a", "b"})
        self.assertEqual(s["largest"][0]["size"], 200_000)
        self.assertEqual(sum(c["size"] for c in s["categories"]), s["size"])
        # second build: nothing changed, so no file is hashed again
        self.assertIn("; 0 hashed,", self.build()["message"])
        # change one copy: it is re-hashed and drops out of its group
        p = os.path.join(self.root, "dups", "b", "small.txt")
        with open(p, "wb") as f:
            f.write(b"diff")
        os.utime(p, (time.time() + 5, time.time() + 5))
        self.build()
        sets = [sorted(i["path"] for i in g["items"]) for g in self.get("/api/duplicates", root="0", path="dups")["groups"]]
        self.assertEqual(sets, [["dups/a/big.bin", "dups/b/big copy.bin"]])

    def test_scope_and_traversal(self):
        self.build()
        self.assertEqual(self.get("/api/duplicates", root="0", path="dups/a")["groups"], [])  # copies span a and b
        self.assertEqual(bool(self.get("/api/storage", 400, root="0", path="../x")), True)

    def test_dedupe_refuses_bad_requests(self):
        self.build()
        g = next(g for g in self.get("/api/duplicates", root="0", path="dups")["groups"] if g["size"] == 4)
        keep, other = (i["path"] for i in g["items"])
        body = {"root": "0", "sha": g["sha"], "keep": keep, "items": [other]}
        self.assertEqual(bool(self.post("/api/dedupe", body, 428)), True)
        self.assertEqual(bool(self.post("/api/dedupe", {**body, "confirm": True, "items": [keep]}, 400)), True)
        self.assertEqual(bool(self.post("/api/dedupe", {**body, "confirm": True, "items": ["dups/b/near.bin"]}, 409)), True)
        # the kept copy changed since indexing: the job fails and nothing is recycled
        with open(os.path.join(self.root, *keep.split("/")), "wb") as f:
            f.write(b"edit")
        job = self.post("/api/dedupe", {**body, "confirm": True})["job"]
        for _ in range(100):
            j = next(j for j in self.get("/api/jobs")["jobs"] if j["id"] == job)
            if j["state"] != "running":
                break
            time.sleep(0.05)
        self.assertEqual(j["state"], "failed")
        self.assertIn("no longer matches", j["message"])
        self.assertTrue(os.path.exists(os.path.join(self.root, *other.split("/"))))

    @unittest.skipUnless(os.environ.get("ATLASSPACE_TEST_TRASH") == "1", "sends a temp file to the Recycle Bin")
    def test_dedupe_recycles_copy(self):
        self.build()
        g = next(g for g in self.get("/api/duplicates", root="0", path="dups")["groups"] if g["size"] == 4)
        keep, other = (i["path"] for i in g["items"])
        job = self.post("/api/dedupe", {"root": "0", "sha": g["sha"], "keep": keep, "items": [other], "confirm": True})["job"]
        for _ in range(200):
            j = next(j for j in self.get("/api/jobs")["jobs"] if j["id"] == job)
            if j["state"] != "running":
                break
            time.sleep(0.05)
        self.assertEqual(j["state"], "done", j)
        self.assertFalse(os.path.exists(os.path.join(self.root, *other.split("/"))))
        self.assertTrue(os.path.exists(os.path.join(self.root, *keep.split("/"))))
        groups = self.get("/api/duplicates", root="0", path="dups")["groups"]
        self.assertFalse(any(g2["sha"] == g["sha"] for g2 in groups))


if __name__ == "__main__":
    unittest.main()
