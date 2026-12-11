"""AtlasSpace local server: the explorer UI plus a JSON API over the user's approved folders.

Usage: python -I atlasspace/server.py --root "C:\\Users\\me\\Documents" [--root ...] [--port 8765] [--open]

Security: binds 127.0.0.1 only. Open the printed launch link once; it sets an HttpOnly SameSite=Strict
session cookie. Every request must carry an exact loopback Host header (blocks DNS rebinding). API writes
also need the CSRF header and a same-origin Origin. No CORS headers, no shell execution, no other hosts.
"""
import argparse, hmac, json, os, secrets, sys, threading, webbrowser
from http import cookies
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from urllib.parse import parse_qs, unquote, urlsplit

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from atlasspace import fs, index, spatial  # noqa: E402

APP_DIR = os.path.realpath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "app"))
STATIC_TYPES = {".html": "text/html; charset=utf-8", ".js": "text/javascript; charset=utf-8",
                ".css": "text/css; charset=utf-8", ".json": "application/json", ".txt": "text/plain; charset=utf-8",
                ".png": "image/png", ".svg": "image/svg+xml"}
CSP = ("default-src 'self'; script-src 'self'; style-src 'self'; img-src 'self' blob: data:; connect-src 'self'; "
       "font-src 'self'; object-src 'none'; base-uri 'none'; frame-ancestors 'none'; form-action 'none'")
MAX_BODY = 1 << 20


class App:
    def __init__(self, roots, state_dir, port):
        self.policy = fs.Policy(roots)
        self.store = fs.Store(state_dir)
        self.index = index.Index(state_dir, self.policy)
        self.state_dir = state_dir
        self.port = port
        self.launch = secrets.token_urlsafe(24)
        self.session = secrets.token_urlsafe(32)
        self.csrf = secrets.token_urlsafe(32)


class Handler(BaseHTTPRequestHandler):
    server_version = "AtlasSpace"
    sys_version = ""
    app: App = None

    def log_message(self, fmt, *args):  # no paths or names in logs
        pass

    # ---------- plumbing ----------
    def send(self, status, body=b"", ctype="application/json", extra=()):
        self.send_response(status)
        self.send_header("Content-Type", ctype)
        self.send_header("Content-Length", str(len(body)))
        self.send_header("Cache-Control", "no-store")
        self.send_header("X-Content-Type-Options", "nosniff")
        self.send_header("Referrer-Policy", "no-referrer")
        self.send_header("X-Frame-Options", "DENY")
        self.send_header("Cross-Origin-Resource-Policy", "same-origin")
        for k, v in extra:
            self.send_header(k, v)
        self.end_headers()
        if self.command != "HEAD":
            self.wfile.write(body)

    def json(self, obj, status=200):
        self.send(status, json.dumps(obj).encode())

    def fail(self, status, message):
        self.json({"error": message}, status)

    def host_ok(self):
        port = self.app.port
        return self.headers.get("Host", "") in (f"127.0.0.1:{port}", f"localhost:{port}")

    def origin(self):
        return f"http://{self.headers.get('Host')}"

    def authed(self):
        c = cookies.SimpleCookie()
        try:
            c.load(self.headers.get("Cookie", ""))
        except cookies.CookieError:
            return False
        v = c.get("atlasspace_session")
        return bool(v) and hmac.compare_digest(v.value, self.app.session)

    def cross_site(self):
        site = self.headers.get("Sec-Fetch-Site")
        return site not in (None, "same-origin", "none")

    def params(self):
        return {k: v[0] for k, v in parse_qs(urlsplit(self.path).query).items()}

    # ---------- routing ----------
    def do_GET(self):
        if not self.host_ok():
            return self.fail(421, "Wrong host.")
        url = urlsplit(self.path)
        if url.path.startswith("/api/"):
            if not self.authed() or self.cross_site():
                return self.fail(401, "Open the launch link printed by the server.")
            return self.route(url.path, self.params(), None)
        if url.path == "/launch":
            t = self.params().get("t", "")
            if not hmac.compare_digest(t, self.app.launch):
                return self.send(403, b"Invalid launch link.", "text/plain; charset=utf-8")
            cookie = f"atlasspace_session={self.app.session}; HttpOnly; SameSite=Strict; Path=/"
            return self.send(303, b"", "text/plain", [("Set-Cookie", cookie), ("Location", "/explorer.html")])
        return self.static(url.path)

    do_HEAD = do_GET

    def do_POST(self):
        if not self.host_ok():
            return self.fail(421, "Wrong host.")
        url = urlsplit(self.path)
        if not url.path.startswith("/api/") or not self.authed():
            return self.fail(401, "Not signed in.")
        if self.headers.get("Origin") not in (None, self.origin()) or self.cross_site():
            return self.fail(403, "Cross-site request refused.")
        if not hmac.compare_digest(self.headers.get("X-AtlasSpace-CSRF", ""), self.app.csrf):
            return self.fail(403, "Missing CSRF token.")
        if not self.headers.get("Content-Type", "").startswith("application/json"):
            return self.fail(415, "JSON only.")
        n = int(self.headers.get("Content-Length") or 0)
        if n > MAX_BODY:
            return self.fail(413, "Request too large.")
        try:
            body = json.loads(self.rfile.read(n) or b"{}")
            if not isinstance(body, dict):
                raise ValueError
        except ValueError:
            return self.fail(400, "Bad JSON.")
        return self.route(url.path, None, body)

    def static(self, path):
        if path in ("/", ""):
            path = "/explorer.html"
        target = os.path.realpath(os.path.join(APP_DIR, unquote(path).lstrip("/")))
        ext = os.path.splitext(target)[1].lower()
        if not target.startswith(APP_DIR + os.sep) or ext not in STATIC_TYPES or not os.path.isfile(target):
            return self.send(404, b"Not found", "text/plain; charset=utf-8")
        with open(target, "rb") as f:
            body = f.read()
        # the snapshot viewer (index.html) carries its own CSP meta with inline scripts
        extra = [] if os.path.basename(target) == "index.html" else [("Content-Security-Policy", CSP)]
        self.send(200, body, STATIC_TYPES[ext], extra)

    def route(self, path, q, body):
        name = path[len("/api/"):]
        fn = getattr(self, ("get_" if body is None else "post_") + name, None)
        if not fn:
            return self.fail(404, "Unknown endpoint.")
        try:
            out = fn(q if body is None else body)
            if out is not None:
                self.json(out)
        except fs.FsError as e:
            self.fail(e.status, e.message)
        except PermissionError:
            self.fail(403, "Windows denied access to that item.")
        except FileNotFoundError:
            self.fail(404, "That item no longer exists.")
        except OSError as e:
            self.fail(500, f"{type(e).__name__}: {e.strerror or 'file system error'}")

    # ---------- helpers ----------
    def path_of(self, d, key="path", root_key="root"):
        return self.app.policy.resolve(d.get(root_key, "0"), d.get(key, ""))

    def item(self, root_id, path, st=None, link=False):
        e = fs.entry(path, st, link)
        e["path"] = self.app.policy.rel(root_id, path)
        e["root"] = root_id
        return e

    def paths_of(self, d):
        items = d.get("items")
        if not isinstance(items, list) or not items or len(items) > 10000:
            raise fs.FsError(400, "Select one or more items.")
        return [self.app.policy.resolve(d.get("root", "0"), p) for p in items if isinstance(p, str)]

    # ---------- GET ----------
    def get_session(self, q):
        st = self.app.store.state()
        return {"csrf": self.app.csrf, "roots": [{"id": r["id"], "name": r["name"], "path": r["path"]} for r in self.app.policy.roots],
                "favorites": st.get("favorites", []), "trash": fs.TRASH_SUPPORTED, "sep": os.sep}

    def get_list(self, q):
        p = self.path_of(q)
        res = fs.list_dir(p)
        root = q.get("root", "0")
        res["path"] = base = self.app.policy.rel(root, p)
        prefix = base + "/" if base else ""  # one relpath per folder, not per entry: halves big-folder listing time
        for e in res["entries"]:
            e["path"] = prefix + e["name"]
            e["root"] = root
        return res

    def get_stat(self, q):
        p = self.path_of(q)
        if q.get("path"):
            fs.check_source(p)
        return self.item(q.get("root", "0"), p)

    def get_size(self, q):
        p = self.path_of(q)
        return fs.dir_size(p, budget_s=min(float(q.get("budget", 4)), 15))

    def get_preview(self, q):
        p = self.path_of(q)
        fs.check_source(p)
        return fs.preview(p)

    def get_raw(self, q):
        p = self.path_of(q)
        fs.check_source(p)
        ext = os.path.splitext(p)[1].lower().lstrip(".")
        if fs.preview(p)["kind"] != "image":
            raise fs.FsError(415, "Only image previews are served.")
        with open(p, "rb") as f:
            body = f.read()
        self.send(200, body, fs.IMAGE_TYPES[ext], [("Content-Security-Policy", "default-src 'none'"),
                                                  ("Content-Disposition", "inline")])

    def get_search(self, q):
        root = q.get("root", "0")
        p = self.path_of(q)
        res = fs.search(p, q.get("q", "")[:200])
        res["results"] = [self.item(root, path, st, False) for path, st in res["results"]]
        return res

    def get_jobs(self, q):
        jobs = sorted(self.app.store.jobs.values(), key=lambda j: -j.started)[:50]
        return {"jobs": [j.view() for j in jobs]}

    def get_journal(self, q):
        out = []
        for r in self.app.store.journal(100):
            names = [os.path.basename(i.get("to") or i.get("from", "")) for i in r["items"]]
            out.append({"id": r["id"], "time": r["time"], "op": r["op"], "names": names[:20], "count": len(names),
                        "undone": r["undone"], "undoable": r["op"] in ("move", "rename", "copy", "mkdir") and not r["undone"]})
        return {"journal": out}

    def get_spatial(self, q):
        return {"info": spatial.info(self.app.state_dir)}

    def get_spatialdata(self, q):
        p = os.path.join(spatial.out_dir(self.app.state_dir), "universe_data.json")
        if not os.path.isfile(p):
            raise fs.FsError(409, "The spatial view has not been built yet. Open it from the explorer to build it.")
        with open(p, "rb") as f:
            self.send(200, f.read(), "application/json")

    def get_locate(self, q):
        """An absolute path shown in the spatial view -> (location, relative path), with every explorer check."""
        root, rel = self.app.policy.locate(q.get("abs", ""))
        return {"root": root, "path": rel}

    def get_opener(self, q):
        return fs.opener(self.path_of(q))

    def get_index(self, q):
        return {"info": self.app.index.info(q.get("root", "0"))}

    def _indexed(self, q):
        root = q.get("root", "0")
        p = self.path_of(q)  # validates the folder
        if not self.app.index.info(root):
            raise fs.FsError(409, "This location has not been indexed yet.")
        return root, self.app.policy.rel(root, p)

    def get_storage(self, q):
        root, rel = self._indexed(q)
        return {"info": self.app.index.info(root), **self.app.index.storage(root, rel)}

    def get_duplicates(self, q):
        root, rel = self._indexed(q)
        return {"info": self.app.index.info(root), **self.app.index.duplicates(root, rel)}

    # ---------- POST ----------
    def post_index(self, d):
        root = d.get("root", "0")
        name = self.app.policy.root(root)["name"]
        return {"job": self.app.store.run("index", f"Index {name}", lambda j: self.app.index.build(root, j)).id}

    def post_spatial(self, d):
        return {"job": self.app.store.run("spatial", "Build spatial view", lambda j: spatial.build(self.app.policy, self.app.state_dir, j)).id}

    def post_dedupe(self, d):
        """Recycle chosen copies of one duplicate group. The kept copy and every chosen copy are re-hashed first."""
        if d.get("confirm") is not True:
            raise fs.FsError(428, "Confirm sending duplicates to the Recycle Bin.")
        if not fs.TRASH_SUPPORTED:
            raise fs.FsError(501, "The Recycle Bin is only supported on Windows.")
        root, sha, keep = d.get("root", "0"), d.get("sha"), d.get("keep")
        items = d.get("items")
        if not isinstance(sha, str) or not isinstance(keep, str) or not isinstance(items, list) or not items:
            raise fs.FsError(400, "Choose a copy to keep and the copies to recycle.")
        if keep in items:
            raise fs.FsError(400, "The copy you keep cannot also be recycled.")
        group = {i["path"] for g in self.app.index.duplicates(root, "", limit=10**9)["groups"] if g["sha"] == sha for i in g["items"]}
        if keep not in group or not set(items) <= group:
            raise fs.FsError(409, "Those files are not in this duplicate group; re-index first.")
        keep_p = self.app.policy.resolve(root, keep)
        paths = [self.app.policy.resolve(root, p) for p in items]
        for p in [keep_p, *paths]:
            fs.check_source(p)

        def work(job):
            job.current = "checking contents"
            index.verify_same([keep_p, *paths], sha)  # never recycle unless the kept copy is still identical
            fs.do_trash(paths, job)
            self.app.index.forget(root, [self.app.policy.rel(root, i["from"]) for i in job.done])
        label = f"Recycle {len(paths)} duplicate{'s' * (len(paths) != 1)}"
        return {"job": self.app.store.run("trash", label, work, journal_op="trash").id}

    def post_plan(self, d):
        dest = self.app.policy.resolve(d.get("dest_root", d.get("root", "0")), d.get("dest", ""))
        return fs.plan(self.paths_of(d), dest, d.get("op"))

    def _transfer(self, d, op):
        items = self.paths_of(d)
        dest = self.app.policy.resolve(d.get("dest_root", d.get("root", "0")), d.get("dest", ""))
        conflict = d.get("conflict", "skip")
        if conflict not in ("skip", "keep_both"):
            raise fs.FsError(400, "Conflict choice must be skip or keep both.")
        p = fs.plan(items, dest, op)
        bad = {x["name"] for x in p["problems"]}
        if bad and len(bad) == len(items):
            raise fs.FsError(409, p["problems"][0]["error"])
        items = [i for i in items if os.path.basename(i) not in bad]
        fn = fs.do_copy if op == "copy" else fs.do_move
        label = f"{'Copy' if op == 'copy' else 'Move'} {len(items)} item{'s' * (len(items) != 1)}"
        job = self.app.store.run(op, label, lambda j: fn(items, dest, conflict, j), journal_op=op)
        for x in p["problems"]:
            job.error(x["name"], x["error"])
        return {"job": job.id}

    def post_copy(self, d):
        return self._transfer(d, "copy")

    def post_move(self, d):
        return self._transfer(d, "move")

    def post_trash(self, d):
        if d.get("confirm") is not True:
            raise fs.FsError(428, "Confirm sending items to the Recycle Bin.")
        if not fs.TRASH_SUPPORTED:
            raise fs.FsError(501, "The Recycle Bin is only supported on Windows.")
        items = self.paths_of(d)
        if any(fs.norm(i) == fs.norm(self.app.policy.root(d.get("root", "0"))["path"]) for i in items):
            raise fs.FsError(403, "A location itself cannot be deleted.")
        label = f"Recycle {len(items)} item{'s' * (len(items) != 1)}"
        return {"job": self.app.store.run("trash", label, lambda j: fs.do_trash(items, j), journal_op="trash").id}

    def post_open(self, d):
        if d.get("confirm") is not True:
            raise fs.FsError(428, "Confirm opening the file in its app.")
        fs.open_file(self.path_of(d))
        return {"ok": True}

    def post_rename(self, d):
        src = self.path_of(d)
        if fs.same_name(src, self.app.policy.root(d.get("root", "0"))["path"]):
            raise fs.FsError(403, "A location itself cannot be renamed.")
        fs.check_source(src)
        dst = os.path.join(os.path.dirname(src), fs.check_name(str(d.get("name", ""))))
        if os.path.basename(src) == os.path.basename(dst):
            return {"ok": True}
        fs.rename_checked(src, dst)
        op = self.app.store.log("rename", [{"from": src, "to": dst}])
        return {"ok": True, "op": op, "path": self.app.policy.rel(d.get("root", "0"), dst)}

    def post_mkdir(self, d):
        parent = self.path_of(d)
        if not os.path.isdir(parent):
            raise fs.FsError(404, "That folder no longer exists.")
        name = fs.check_name(str(d.get("name", "New folder")))
        if os.path.lexists(os.path.join(parent, name)):
            name = fs.unique_name(parent, name)
        dst = os.path.join(parent, name)
        os.mkdir(dst)
        op = self.app.store.log("mkdir", [{"to": dst}])
        return {"ok": True, "op": op, "name": name}

    def post_cancel(self, d):
        job = self.app.store.jobs.get(str(d.get("job")))
        if not job:
            raise fs.FsError(404, "Unknown job.")
        job.cancel()
        return {"ok": True}

    def post_undo(self, d):
        rec = self.app.store.find(str(d.get("op")))
        for it in rec["items"]:  # journal paths are re-checked like client input
            for k in ("from", "to"):
                if it.get(k):
                    self.app.policy.locate(it[k])
        fs.undo(self.app.store, rec, confirm=d.get("confirm") is True)
        return {"ok": True}

    def post_favorite(self, d):
        root, rel = str(d.get("root", "0")), self.app.policy.rel(d.get("root", "0"), self.path_of(d))
        st = self.app.store.state()
        favs = [f for f in st.get("favorites", []) if not (f["root"] == root and f["path"] == rel)]
        if d.get("on"):
            favs.append({"root": root, "path": rel})
        st["favorites"] = favs[-100:]
        self.app.store.save_state(st)
        return {"favorites": st["favorites"]}


def serve(roots, state_dir, port=8765, open_browser=False, ready=None):
    handler = type("BoundHandler", (Handler,), {})  # one app per server, so tests can run several
    httpd = ThreadingHTTPServer(("127.0.0.1", port), handler)
    try:
        handler.app = app = App(roots, state_dir, httpd.server_address[1])
    except ValueError:
        httpd.server_close()
        raise
    url = f"http://127.0.0.1:{app.port}/launch?t={app.launch}"
    if ready:
        ready(app, url, httpd)
    else:
        print(f"AtlasSpace is running. Open this link (it signs you in for this session):\n{url}", flush=True)
    if open_browser:
        threading.Timer(0.5, webbrowser.open, (url,)).start()
    try:
        httpd.serve_forever(poll_interval=0.2)
    except KeyboardInterrupt:
        pass
    finally:
        httpd.server_close()


def main():
    ap = argparse.ArgumentParser(description="AtlasSpace explorer (local only).")
    ap.add_argument("--root", action="append", required=True, help="a folder you allow AtlasSpace to browse (repeatable)")
    ap.add_argument("--port", type=int, default=8765)
    ap.add_argument("--state-dir", default=os.path.join(os.path.expanduser("~"), ".atlasspace"),
                    help="where favorites and the undo journal are kept")
    ap.add_argument("--open", action="store_true", help="open the browser")
    a = ap.parse_args()
    try:
        serve(a.root, a.state_dir, a.port, a.open)
    except ValueError as e:
        ap.error(str(e))


if __name__ == "__main__":
    main()
