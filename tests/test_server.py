"""Explorer backend: security boundary and file operations, on synthetic temp folders only.

The Recycle Bin test adds a tiny temp file to your Recycle Bin, so it runs only with ATLASSPACE_TEST_TRASH=1 (CI sets it).
"""
import http.client, json, os, stat, subprocess, sys, tempfile, threading, time, unittest
from urllib.parse import urlencode, urlsplit

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
from atlasspace import fs, server  # noqa: E402

WIN = os.name == "nt"


def junction(link, target):
    if WIN:
        return subprocess.run(["cmd", "/c", "mklink", "/J", link, target], capture_output=True).returncode == 0
    os.symlink(target, link, target_is_directory=True)
    return True


class Base(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.tmp = tempfile.TemporaryDirectory()
        t = cls.tmp.name
        cls.root, cls.outside, cls.state = (os.path.join(t, n) for n in ("root", "outside", "state"))
        os.makedirs(os.path.join(cls.root, "docs", "deep"))
        os.makedirs(os.path.join(cls.root, ".ssh"))
        os.makedirs(cls.outside)
        cls.write("docs/report.txt", b"hello report")
        cls.write("docs/r\u00e9sum\u00e9 \u65e5\u672c \U0001f600.txt", b"unicode")
        cls.write("docs/bank statement.pdf", b"%PDF secret")
        cls.write("pic.png", b"\x89PNG\r\n\x1a\n" + b"0" * 64)
        cls.write(".ssh/id_rsa", b"key")
        with open(os.path.join(cls.outside, "secret.txt"), "wb") as f:
            f.write(b"outside")
        cls.has_link = junction(os.path.join(cls.root, "escape"), cls.outside)
        box = {}
        ev = threading.Event()

        def ready(app, url, httpd):
            box.update(app=app, url=url, httpd=httpd)
            ev.set()
        threading.Thread(target=server.serve, args=([cls.root], cls.state, 0, False, ready), daemon=True).start()
        ev.wait(10)
        cls.app, cls.httpd = box["app"], box["httpd"]
        u = urlsplit(box["url"])
        cls.port = u.port
        r = cls.raw("GET", u.path + "?" + u.query)
        cls.cookie = r.getheader("Set-Cookie").split(";")[0]
        cls.csrf = cls.get("/api/session")["csrf"]

    @classmethod
    def tearDownClass(cls):
        cls.httpd.shutdown()
        cls.tmp.cleanup()

    @classmethod
    def write(cls, rel, data):
        with open(os.path.join(cls.root, *rel.split("/")), "wb") as f:
            f.write(data)

    @classmethod
    def raw(cls, method, path, body=None, headers=None):
        c = http.client.HTTPConnection("127.0.0.1", cls.port, timeout=20)
        h = {"Host": f"127.0.0.1:{cls.port}"}
        h.update(headers or {})
        c.request(method, path, body=body, headers=h)
        r = c.getresponse()
        r.data = r.read()
        c.close()
        return r

    @classmethod
    def get(cls, url, status=200, **q):
        r = cls.raw("GET", url + ("?" + urlencode(q) if q else ""), headers={"Cookie": cls.cookie})
        assert r.status == status, (r.status, r.data)
        return json.loads(r.data) if r.getheader("Content-Type") == "application/json" else r

    @classmethod
    def post(cls, path, body, status=200, headers=None):
        h = {"Cookie": cls.cookie, "X-AtlasSpace-CSRF": cls.csrf, "Content-Type": "application/json",
             "Origin": f"http://127.0.0.1:{cls.port}"}
        h.update(headers or {})
        r = cls.raw("POST", path, json.dumps(body).encode(), h)
        assert r.status == status, (r.status, r.data)
        return json.loads(r.data)

    def wait(self, job_id):
        for _ in range(400):
            j = next(j for j in self.get("/api/jobs")["jobs"] if j["id"] == job_id)
            if j["state"] != "running":
                return j
            time.sleep(0.05)
        self.fail("job did not finish")

    def names(self, rel=""):
        return {e["name"]: e for e in self.get("/api/list", root="0", path=rel)["entries"]}


class Security(Base):
    def test_wrong_host_is_refused(self):
        r = self.raw("GET", "/api/session", headers={"Host": "evil.example:80", "Cookie": self.cookie})
        self.assertEqual(r.status, 421)

    def test_api_needs_session(self):
        self.assertEqual(self.raw("GET", "/api/session").status, 401)
        self.assertEqual(self.raw("GET", "/launch?t=wrong").status, 403)

    def test_cross_site_fetch_is_refused(self):
        r = self.raw("GET", "/api/list?root=0", headers={"Cookie": self.cookie, "Sec-Fetch-Site": "cross-site"})
        self.assertEqual(r.status, 401)

    def test_post_needs_csrf_origin_and_json(self):
        self.post("/api/mkdir", {"root": "0", "path": "", "name": "x"}, 403, {"X-AtlasSpace-CSRF": "nope"})
        self.post("/api/mkdir", {"root": "0", "path": "", "name": "x"}, 403, {"Origin": "http://evil.example"})
        self.post("/api/mkdir", {"root": "0", "path": "", "name": "x"}, 415, {"Content-Type": "text/plain"})
        self.assertNotIn("x", self.names())

    def test_no_cors_headers(self):
        r = self.raw("GET", "/api/session", headers={"Cookie": self.cookie, "Origin": "http://evil.example"})
        self.assertIsNone(r.getheader("Access-Control-Allow-Origin"))

    def test_traversal_and_bad_names(self):
        for bad in ("../outside", "..\\outside", "docs/../../outside", "C:/Windows", "docs/report.txt:ads",
                    "docs/CON", "docs/x\x00y"):
            r = self.raw("GET", "/api/list?" + urlencode({"root": "0", "path": bad}), headers={"Cookie": self.cookie})
            self.assertIn(r.status, (400, 403), bad)
        self.get("/api/list", 404, root="9", path="")

    def test_junction_is_shown_but_not_followed(self):
        if not self.has_link:
            self.skipTest("cannot create a junction here")
        self.assertEqual(self.names()["escape"]["type"], "link")
        self.get("/api/list", 403, root="0", path="escape")
        self.get("/api/preview", 403, root="0", path="escape/secret.txt")
        self.post("/api/copy", {"root": "0", "items": ["docs/report.txt"], "dest": "escape"}, 403)
        self.post("/api/rename", {"root": "0", "path": "escape", "name": "esc2"}, 403)

    def test_protected_folders_hidden_and_refused(self):
        self.assertNotIn(".ssh", self.names())
        self.get("/api/list", 403, root="0", path=".ssh")

    def test_system_roots_refused(self):
        if WIN:
            with self.assertRaises(ValueError):
                fs.Policy([os.environ["WINDIR"]])
            with self.assertRaises(ValueError):
                fs.Policy([os.environ["SystemDrive"] + "\\"])

    def test_static_files(self):
        r = self.raw("GET", "/explorer.html")
        self.assertEqual(r.status, 200)
        self.assertIn("script-src 'self'", r.getheader("Content-Security-Policy"))
        self.assertEqual(self.raw("GET", "/../atlasspace/fs.py").status, 404)
        self.assertEqual(self.raw("GET", "/%2e%2e/atlasspace/fs.py").status, 404)

    def test_explorer_never_parses_data_as_html(self):
        with open(os.path.join(os.path.dirname(server.APP_DIR), "app", "explorer.js"), encoding="utf-8") as f:
            js = f.read()
        for sink in ("innerHTML", "outerHTML", "insertAdjacentHTML", "document.write", "eval(", "new Function"):
            self.assertNotIn(sink, js)

    def test_sensitive_and_raw_previews(self):
        self.assertEqual(self.get("/api/preview", root="0", path="docs/bank statement.pdf")["kind"], "none")
        self.get("/api/raw", 415, root="0", path="docs/report.txt")
        r = self.get("/api/raw", root="0", path="pic.png")
        self.assertEqual(r.getheader("Content-Type"), "image/png")
        self.assertEqual(r.getheader("Content-Security-Policy"), "default-src 'none'")


class Operations(Base):
    def test_browse_unicode_preview_search_size(self):
        n = self.names("docs")
        uni = "r\u00e9sum\u00e9 \u65e5\u672c \U0001f600.txt"
        self.assertIn(uni, n)
        self.assertEqual(n["report.txt"]["size"], 12)
        self.assertTrue(n["bank statement.pdf"]["sensitive"])
        self.assertEqual(self.get("/api/preview", root="0", path="docs/" + uni)["text"], "unicode")
        found = self.get("/api/search", root="0", path="", q="\u65e5\u672c")["results"]
        self.assertEqual([f["path"] for f in found], ["docs/" + uni])
        self.assertGreaterEqual(self.get("/api/size", root="0", path="")["size"], 12 + 7 + 11)

    def test_rename_conflict_reserved_and_undo(self):
        self.write("a.txt", b"a")
        self.write("b.txt", b"b")
        self.post("/api/rename", {"root": "0", "path": "a.txt", "name": "b.txt"}, 409)
        self.post("/api/rename", {"root": "0", "path": "a.txt", "name": "NUL.txt"}, 400)
        self.post("/api/rename", {"root": "0", "path": "a.txt", "name": "x/y"}, 400)
        op = self.post("/api/rename", {"root": "0", "path": "a.txt", "name": "\u00e4 renamed.txt"})["op"]
        self.assertIn("\u00e4 renamed.txt", self.names())
        self.post("/api/undo", {"op": op})
        self.assertIn("a.txt", self.names())
        self.post("/api/undo", {"op": op}, 409)

    def test_copy_conflicts_and_progress(self):
        os.makedirs(os.path.join(self.root, "dst1"))
        self.write("dst1/report.txt", b"existing")
        plan = self.post("/api/plan", {"op": "copy", "root": "0", "items": ["docs/report.txt"], "dest": "dst1"})
        self.assertEqual(plan["conflicts"], ["report.txt"])
        j = self.wait(self.post("/api/copy", {"root": "0", "items": ["docs/report.txt"], "dest": "dst1", "conflict": "skip"})["job"])
        self.assertEqual(j["errors"][0]["error"], "skipped (name exists)")
        with open(os.path.join(self.root, "dst1", "report.txt"), "rb") as f:
            self.assertEqual(f.read(), b"existing")  # never overwritten
        j = self.wait(self.post("/api/copy", {"root": "0", "items": ["docs/report.txt", "docs/deep"], "dest": "dst1",
                                             "conflict": "keep_both"})["job"])
        self.assertEqual(j["state"], "done")
        self.assertEqual(j["bytes_done"], 12)
        self.assertIn("report (2).txt", self.names("dst1"))
        self.assertIn("deep", self.names("dst1"))

    def test_folder_into_itself_refused(self):
        self.post("/api/move", {"root": "0", "items": ["docs"], "dest": "docs/deep"}, 409)

    def test_move_and_undo(self):
        os.makedirs(os.path.join(self.root, "m_src"))
        os.makedirs(os.path.join(self.root, "m_dst"))
        self.write("m_src/one.txt", b"1")
        j = self.wait(self.post("/api/move", {"root": "0", "items": ["m_src/one.txt"], "dest": "m_dst"})["job"])
        self.assertEqual(j["state"], "done")
        self.assertIn("one.txt", self.names("m_dst"))
        self.post("/api/undo", {"op": j["op_id"]})
        self.assertIn("one.txt", self.names("m_src"))
        self.assertNotIn("one.txt", self.names("m_dst"))

    def test_copy_undo_needs_confirmation(self):
        os.makedirs(os.path.join(self.root, "c_dst"))
        j = self.wait(self.post("/api/copy", {"root": "0", "items": ["pic.png"], "dest": "c_dst"})["job"])
        self.post("/api/undo", {"op": j["op_id"]}, 428)
        self.assertIn("pic.png", self.names("c_dst"))

    def test_cancel_removes_partial_copy(self):
        os.makedirs(os.path.join(self.root, "cx"))
        self.write("big.bin", b"z" * (1 << 20))
        old_chunk, old_add = fs.CHUNK, fs.Job.add_bytes
        fs.CHUNK = 4096
        fs.Job.add_bytes = lambda self, n: (time.sleep(0.005), old_add(self, n))
        try:
            jid = self.post("/api/copy", {"root": "0", "items": ["big.bin"], "dest": "cx"})["job"]
            time.sleep(0.2)
            self.post("/api/cancel", {"job": jid})
            j = self.wait(jid)
        finally:
            fs.CHUNK, fs.Job.add_bytes = old_chunk, old_add
        self.assertEqual(j["state"], "cancelled")
        self.assertEqual(os.listdir(os.path.join(self.root, "cx")), [])

    def test_mkdir_and_favorites(self):
        name = self.post("/api/mkdir", {"root": "0", "path": "", "name": "New folder"})["name"]
        name2 = self.post("/api/mkdir", {"root": "0", "path": "", "name": "New folder"})["name"]
        self.assertEqual((name, name2), ("New folder", "New folder (2)"))
        favs = self.post("/api/favorite", {"root": "0", "path": "docs", "on": True})["favorites"]
        self.assertEqual(favs, [{"root": "0", "path": "docs"}])
        self.assertEqual(self.get("/api/session")["favorites"], favs)

    def test_trash_needs_confirmation(self):
        self.write("t1.txt", b"t")
        self.post("/api/trash", {"root": "0", "items": ["t1.txt"]}, 428)
        self.post("/api/trash", {"root": "0", "items": [""], "confirm": True}, 403 if WIN else 501)
        self.assertIn("t1.txt", self.names())

    @unittest.skipUnless(WIN and os.environ.get("ATLASSPACE_TEST_TRASH") == "1", "set ATLASSPACE_TEST_TRASH=1")
    def test_trash_to_recycle_bin(self):
        self.write("t2.txt", b"atlasspace test file, safe to delete")
        j = self.wait(self.post("/api/trash", {"root": "0", "items": ["t2.txt"], "confirm": True})["job"])
        self.assertEqual(j["state"], "done")
        self.assertNotIn("t2.txt", self.names())

    def test_readonly_file_and_locked_folder(self):
        self.write("ro.txt", b"r")
        p = os.path.join(self.root, "ro.txt")
        os.chmod(p, stat.S_IREAD)
        try:
            self.assertTrue(self.names()["ro.txt"]["readonly"])
        finally:
            os.chmod(p, stat.S_IREAD | stat.S_IWRITE)
        if not WIN:
            return
        locked = os.path.join(self.root, "locked")
        os.makedirs(locked)
        user = os.environ["USERNAME"]
        subprocess.run(["icacls", locked, "/deny", f"{user}:(RD)"], capture_output=True, check=True)
        try:
            r = self.get("/api/list", 403, root="0", path="locked")
            self.assertIn("permission", r["error"])
        finally:
            subprocess.run(["icacls", locked, "/remove:d", user], capture_output=True, check=True)


if __name__ == "__main__":
    unittest.main()
