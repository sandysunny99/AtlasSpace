"""Live spatial view: built from the approved locations into the state folder, protected folders and links skipped."""
import json, os, sys, unittest

sys.path.insert(0, os.path.dirname(__file__))
from test_server import Base  # noqa: E402


class Spatial(Base):
    # the server works with real paths; CI temp folders can be 8.3 short names (C:\Users\RUNNER~1\...)
    @property
    def real(self):
        return os.path.realpath(self.root)

    def test_build_serve_and_locate(self):
        self.assertIsNone(self.get("/api/spatial")["info"])
        self.get("/api/spatialdata", 409)
        j = self.wait(self.post("/api/spatial", {})["job"])
        self.assertEqual(j["state"], "done", j)
        info = self.get("/api/spatial")["info"]
        self.assertGreater(info["files"], 0)
        r = self.raw("GET", "/api/spatialdata", headers={"Cookie": self.cookie})
        self.assertEqual(r.status, 200)
        d = json.loads(r.data)
        folders = [f["path"] for f in d["folders"]]
        names = {f["n"] for f in d["files"]}
        self.assertIn("report.txt", names)
        self.assertFalse(any(".ssh" in p.lower().split(os.sep) for p in folders))  # protected folder skipped
        self.assertNotIn("secret.txt", names)  # the junction to an outside folder is not followed
        self.assertTrue(all(p.startswith(self.real) for p in folders))
        # everything it writes stays in the state folder
        self.assertTrue(os.path.isfile(os.path.join(self.state, "spatial", "universe_data.json")))
        # and needs the session like every other API call
        self.assertEqual(self.raw("GET", "/api/spatialdata").status, 401)

    def test_locate_maps_absolute_paths_with_the_same_checks(self):
        self.assertEqual(self.get("/api/locate", abs=os.path.join(self.real, "docs", "report.txt")), {"root": "0", "path": "docs/report.txt"})
        self.assertEqual(self.get("/api/locate", abs=self.real), {"root": "0", "path": ""})
        self.get("/api/locate", 403, abs=os.path.join(self.outside, "secret.txt"))
        self.get("/api/locate", 403, abs=os.path.join(self.real, ".ssh", "id_rsa"))
        if self.has_link:
            self.get("/api/locate", 403, abs=os.path.join(self.real, "escape", "secret.txt"))


if __name__ == "__main__":
    unittest.main()
