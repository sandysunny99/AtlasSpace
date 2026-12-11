"""File index in SQLite (stdlib): metadata for every file under an approved root, plus duplicate hashes.

Re-indexing walks metadata again (fast) but re-hashes only files whose size or mtime changed.
Duplicates: same size -> same hash of the first 64 KiB -> same full SHA-256. Cloud-only and
sensitive-named files are never opened. Nothing here writes outside the state folder.
"""
import contextlib, hashlib, os, sqlite3, stat, threading, time
from concurrent.futures import ThreadPoolExecutor

from atlasspace import fs

HEAD = 64 * 1024
SCHEMA = """
CREATE TABLE IF NOT EXISTS files (
  root TEXT NOT NULL, rel TEXT NOT NULL, parent TEXT NOT NULL, name TEXT NOT NULL, ext TEXT NOT NULL,
  category TEXT NOT NULL, size INTEGER NOT NULL, mtime INTEGER NOT NULL, cloud INTEGER NOT NULL,
  sensitive INTEGER NOT NULL, head TEXT, sha TEXT, seen INTEGER NOT NULL, PRIMARY KEY (root, rel));
CREATE INDEX IF NOT EXISTS files_size ON files(root, size);
CREATE INDEX IF NOT EXISTS files_sha ON files(root, sha);
CREATE INDEX IF NOT EXISTS files_parent ON files(root, parent);
CREATE TABLE IF NOT EXISTS roots (root TEXT PRIMARY KEY, path TEXT NOT NULL, indexed_at INTEGER, files INTEGER,
  seconds REAL, hashed INTEGER, reused INTEGER);
"""


def digest(path, limit=None):
    h = hashlib.sha256()
    left = limit
    with open(path, "rb") as f:
        while left is None or left > 0:
            b = f.read(1 << 20 if left is None else min(1 << 20, left))
            if not b:
                break
            h.update(b)
            if left is not None:
                left -= len(b)
    return h.hexdigest()


class Index:
    def __init__(self, state_dir, policy):
        self.path = os.path.join(state_dir, "index.db")
        self.policy = policy
        self.lock = threading.Lock()
        with self.db() as c:
            c.executescript(SCHEMA)

    @contextlib.contextmanager
    def db(self):
        """One connection per call, committed and always closed (sqlite3's own context manager does not close)."""
        c = sqlite3.connect(self.path, timeout=30)
        c.row_factory = sqlite3.Row
        try:
            with c:
                yield c
        finally:
            c.close()

    def info(self, root_id):
        with self.db() as c:
            r = c.execute("SELECT * FROM roots WHERE root=?", (root_id,)).fetchone()
        return dict(r) if r else None

    # ---------- build ----------
    def build(self, root_id, job):
        """Walk the root (no links, no protected folders), update rows, hash duplicate candidates."""
        with self.lock:
            return self._build(root_id, job)

    def _build(self, root_id, job):
        t0 = time.time()
        base = self.policy.root(root_id)["path"]
        stamp = int(t0 * 1000)
        with self.db() as c:
            old = {r["rel"]: (r["size"], r["mtime"], r["head"], r["sha"])
                   for r in c.execute("SELECT rel, size, mtime, head, sha FROM files WHERE root=?", (root_id,))}
        rows, stack = [], [base]
        job.current = "reading folders"
        while stack:
            if job.cancelled():
                return
            d = stack.pop()
            try:
                it = list(os.scandir(d))
            except OSError:
                continue
            for e in it:
                if e.name.lower() in fs.DENY_NAMES or e.name.endswith(fs.PARTIAL) or e.is_symlink() or e.is_junction():
                    continue
                try:
                    st = e.stat(follow_symlinks=False)
                except OSError:
                    continue
                if stat.S_ISDIR(st.st_mode):
                    stack.append(e.path)
                    continue
                rel = os.path.relpath(e.path, base).replace(os.sep, "/")
                ext = os.path.splitext(e.name)[1].lower().lstrip(".")
                rows.append([root_id, rel, rel.rpartition("/")[0], e.name, ext, fs.category(ext), st.st_size,
                             int(st.st_mtime), int(fs.is_cloud_only(st)), int(fs.is_sensitive(e.name, ext)), None, None, stamp])
            job.items_done = len(rows)
        # keep hashes for unchanged files
        for r in rows:
            o = old.get(r[1])
            if o and o[0] == r[6] and o[1] == r[7]:
                r[10], r[11] = o[2], o[3]
        hashed, reused = self._hash(base, rows, job)
        if job.cancelled():
            return
        job.current = "saving"
        with self.db() as c:
            c.execute("DELETE FROM files WHERE root=?", (root_id,))
            c.executemany("INSERT INTO files VALUES (?,?,?,?,?,?,?,?,?,?,?,?,?)", rows)
            c.execute("INSERT OR REPLACE INTO roots VALUES (?,?,?,?,?,?,?)",
                      (root_id, base, int(time.time()), len(rows), round(time.time() - t0, 2), hashed, reused))
        job.message = f"{len(rows)} files indexed; {hashed} hashed, {reused} reused"

    def _hash(self, base, rows, job):
        """Stage 1: size groups. Stage 2: hash of first 64 KiB. Stage 3: full hash only where heads match."""
        def eligible(r):
            return r[6] > 0 and not r[8] and not r[9]
        by_size = {}
        for r in rows:
            if eligible(r):
                by_size.setdefault(r[6], []).append(r)
        cands = [r for g in by_size.values() if len(g) > 1 for r in g]
        need_head = [r for r in cands if r[10] is None]
        reused = len(cands) - len(need_head)
        job.current, job.items_total, job.items_done = "comparing file starts", len(need_head), 0
        hashed = 0

        def run(items, fn, col):
            nonlocal hashed
            with ThreadPoolExecutor(max_workers=8) as ex:
                for r, h in ex.map(lambda r: (r, fn(r)), items):
                    if job.cancelled():
                        break
                    r[col] = h
                    hashed += h is not None
                    job.items_done += 1

        def head(r):
            try:
                return digest(os.path.join(base, *r[1].split("/")), HEAD)
            except OSError:
                return None
        run(need_head, head, 10)
        groups = {}
        for r in cands:
            if r[10]:
                groups.setdefault((r[6], r[10]), []).append(r)
        full = [r for g in groups.values() if len(g) > 1 for r in g if r[11] is None]
        for r in full:
            if r[6] <= HEAD:  # the head hash already covers the whole file
                r[11] = r[10]
        full = [r for r in full if r[11] is None]
        job.current, job.items_total, job.items_done = "hashing possible duplicates", len(full), 0

        def whole(r):
            try:
                return digest(os.path.join(base, *r[1].split("/")))
            except OSError:
                return None
        run(full, whole, 11)
        return hashed, reused

    def forget(self, root_id, rels):
        with self.db() as c:
            c.executemany("DELETE FROM files WHERE root=? AND rel=?", [(root_id, r) for r in rels])

    # ---------- queries ----------
    def _scope(self, rel):
        rel = rel.strip("/")
        return ("", "%") if not rel else (rel, rel.replace("\\", "\\\\").replace("%", "\\%").replace("_", "\\_") + "/%")

    def storage(self, root_id, rel):
        exact, like = self._scope(rel)
        where = "root=? AND (? = '' OR parent=? OR rel LIKE ? ESCAPE '\\')"
        args = (root_id, exact, exact, like)
        with self.db() as c:
            tot = c.execute(f"SELECT COUNT(*) n, COALESCE(SUM(size),0) s FROM files WHERE {where}", args).fetchone()
            cats = c.execute(f"SELECT category, COUNT(*) n, SUM(size) size FROM files WHERE {where} GROUP BY category ORDER BY size DESC", args).fetchall()
            largest = c.execute(f"SELECT rel, name, size, mtime, category FROM files WHERE {where} ORDER BY size DESC LIMIT 50", args).fetchall()
            oldest = c.execute(f"SELECT rel, name, size, mtime, category FROM files WHERE {where} AND size > 0 ORDER BY mtime ASC LIMIT 50", args).fetchall()
            rows = c.execute(f"SELECT rel, size FROM files WHERE {where}", args).fetchall()
        prefix = exact + "/" if exact else ""
        kids = {}
        for r in rows:
            first = r["rel"][len(prefix):].split("/")[0]
            k = kids.setdefault(first, {"name": first, "size": 0, "files": 0, "dir": "/" in r["rel"][len(prefix):]})
            k["size"] += r["size"]
            k["files"] += 1
        return {"files": tot["n"], "size": tot["s"], "categories": [dict(r) for r in cats],
                "largest": [dict(r) for r in largest], "oldest": [dict(r) for r in oldest],
                "children": sorted(kids.values(), key=lambda k: -k["size"])[:200]}

    def duplicates(self, root_id, rel, limit=200):
        exact, like = self._scope(rel)
        where = "root=? AND sha IS NOT NULL AND (? = '' OR parent=? OR rel LIKE ? ESCAPE '\\')"
        with self.db() as c:
            rows = c.execute(f"SELECT sha, size, rel, name, mtime FROM files WHERE {where} ORDER BY sha, rel",
                             (root_id, exact, exact, like)).fetchall()
        groups = {}
        for r in rows:
            groups.setdefault(r["sha"], {"sha": r["sha"], "size": r["size"], "items": []})["items"].append(
                {"path": r["rel"], "name": r["name"], "mtime": r["mtime"]})
        out = [g for g in groups.values() if len(g["items"]) > 1]
        for g in out:
            g["wasted"] = g["size"] * (len(g["items"]) - 1)
        out.sort(key=lambda g: -g["wasted"])
        return {"groups": out[:limit], "group_count": len(out), "wasted": sum(g["wasted"] for g in out)}


def verify_same(paths, sha):
    """Re-hash now: every path must still exist and match the indexed hash."""
    for p in paths:
        if not os.path.isfile(p) or os.path.islink(p):
            raise fs.FsError(409, f"{os.path.basename(p)} changed or is gone; re-index first.")
        st = os.stat(p)
        if fs.is_cloud_only(st):
            raise fs.FsError(409, f"{os.path.basename(p)} is online-only; it will not be opened.")
        if digest(p) != sha:
            raise fs.FsError(409, f"{os.path.basename(p)} no longer matches; re-index first.")
