"""Open in the default app: only passive types, only after confirmation, never links or online-only files.
The real launcher is replaced, so no app actually starts during tests."""
import os, sys, unittest

sys.path.insert(0, os.path.dirname(__file__))
from test_server import Base  # noqa: E402
from atlasspace import fs  # noqa: E402


class Open(Base):
    @classmethod
    def setUpClass(cls):
        super().setUpClass()
        for name in ("tool.exe", "run.bat", "go.ps1", "page.html", "pic.svg", "macro.docm", "old.doc", "app.lnk", "bundle.zip", "noext", "Movie.MP4"):
            cls.write(name, b"x")

    def setUp(self):
        self.launched = []
        self._real, fs.LAUNCH = fs.LAUNCH, self.launched.append

    def tearDown(self):
        fs.LAUNCH = self._real

    def test_passive_types_open_after_confirmation(self):
        info = self.get("/api/opener", root="0", path="docs/report.txt")
        self.assertTrue(info["allowed"])
        self.assertIsInstance(info["app"], str)
        self.post("/api/open", {"root": "0", "path": "docs/report.txt"}, 428)
        self.assertEqual(self.launched, [])
        self.post("/api/open", {"root": "0", "path": "docs/report.txt", "confirm": True})
        self.post("/api/open", {"root": "0", "path": "Movie.MP4", "confirm": True})  # extension check ignores case
        self.assertEqual([os.path.basename(p) for p in self.launched], ["report.txt", "Movie.MP4"])

    def test_programs_scripts_and_active_formats_never_open(self):
        for name in ("tool.exe", "run.bat", "go.ps1", "page.html", "pic.svg", "macro.docm", "old.doc", "app.lnk", "bundle.zip", "noext"):
            with self.subTest(name=name):
                self.assertFalse(self.get("/api/opener", root="0", path=name)["allowed"])
                self.post("/api/open", {"root": "0", "path": name, "confirm": True}, 415)
        self.post("/api/open", {"root": "0", "path": "docs", "confirm": True}, 415)
        self.assertEqual(self.launched, [])

    def test_links_traversal_and_cross_site_refused(self):
        if self.has_link:
            self.post("/api/open", {"root": "0", "path": "escape/secret.txt", "confirm": True}, 403)
        self.post("/api/open", {"root": "0", "path": "../outside/secret.txt", "confirm": True}, 400)
        self.post("/api/open", {"root": "0", "path": "docs/report.txt", "confirm": True}, 403, {"Origin": "http://evil.example"})
        self.post("/api/open", {"root": "0", "path": "docs/report.txt", "confirm": True}, 403, {"X-AtlasSpace-CSRF": "nope"})
        self.assertEqual(self.launched, [])

    def test_online_only_file_is_not_opened(self):
        real = fs.is_cloud_only
        fs.is_cloud_only = lambda st: True
        try:
            self.assertIn("Online-only", self.get("/api/opener", root="0", path="docs/report.txt")["reason"])
            self.post("/api/open", {"root": "0", "path": "docs/report.txt", "confirm": True}, 415)
        finally:
            fs.is_cloud_only = real
        self.assertEqual(self.launched, [])


if __name__ == "__main__":
    unittest.main()
