"""Filesystem service for the explorer. Every client path goes through Policy.resolve().

Rules: only user-approved roots; no path component may be a symlink or junction; credential and system
folder names are hidden and refused; OneDrive cloud-only files are never opened (opening downloads them);
nothing is ever overwritten; delete means the Windows Recycle Bin, never a permanent delete.
"""
import ctypes, json, os, stat, sys, threading, time, uuid

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "scanner"))
from scan_universe import (OFFLINE, PINNED, RECALL_ON_DATA_ACCESS, RECALL_ON_OPEN,  # noqa: E402
                           category, is_sensitive)

DENY_NAMES = {".ssh", ".gnupg", ".aws", ".azure", ".kube", ".docker", ".atlasspace", "appdata",
              "$recycle.bin", "system volume information", "windowsapps"}
RESERVED = {"con", "prn", "aux", "nul", *(f"com{i}" for i in range(1, 10)), *(f"lpt{i}" for i in range(1, 10))}
BAD_CHARS = set('<>:"/\\|?*') | {chr(i) for i in range(32)}
TEXT_EXTS = set("txt md csv tsv log json yml yaml toml ini cfg xml html htm css js ts py r sql sh ps1 bat c h cpp java go rs".split())
IMAGE_TYPES = {"png": "image/png", "jpg": "image/jpeg", "jpeg": "image/jpeg", "gif": "image/gif", "webp": "image/webp", "bmp": "image/bmp"}
PARTIAL = ".atlasspace-partial"
CHUNK = 1 << 20


class FsError(Exception):
    def __init__(self, status, message):
        super().__init__(message)
        self.status, self.message = status, message


def norm(p):
    return os.path.normcase(os.path.normpath(p))


def check_name(name):
    """One path component typed by the user or sent by the client."""
    if not name or name in (".", "..") or len(name) > 255:
        raise FsError(400, "That name is not allowed.")
    if any(c in BAD_CHARS for c in name):
        raise FsError(400, 'Names cannot contain < > : " / \\ | ? * or control characters.')
    if name[-1] in ". " or os.path.splitext(name)[0].lower().rstrip(" ") in RESERVED:
        raise FsError(400, "Windows does not allow that name.")
    return name


def attrs(st):
    return getattr(st, "st_file_attributes", 0)


def is_cloud_only(st):
    a = attrs(st)
    return bool(a & (RECALL_ON_DATA_ACCESS | OFFLINE | RECALL_ON_OPEN)) and not a & PINNED


def system_dirs():
    env = ("WINDIR", "ProgramFiles", "ProgramFiles(x86)", "ProgramData")
    return [norm(os.environ[e]) for e in env if os.environ.get(e)]


class Policy:
    def __init__(self, roots):
        self.roots = []
        sysd = system_dirs()
        for i, r in enumerate(roots):
            real = os.path.realpath(os.path.abspath(r))
            if not os.path.isdir(real):
                raise ValueError(f"not a folder: {r}")
            n = norm(real)
            if any(s == n or s.startswith(n.rstrip(os.sep) + os.sep) or n.startswith(s + os.sep) for s in sysd):
                raise ValueError(f"refusing a system folder or a folder that contains one: {r}")
            self.roots.append({"id": str(i), "name": os.path.basename(real.rstrip(os.sep)) or real, "path": real})

    def root(self, root_id):
        for r in self.roots:
            if r["id"] == str(root_id):
                return r
        raise FsError(404, "Unknown location.")

    def resolve(self, root_id, rel):
        """(root id, relative path with / separators) -> absolute path inside that root, links refused."""
        root = self.root(root_id)["path"]
        parts = [p for p in str(rel or "").replace("\\", "/").split("/") if p]
        for p in parts:
            check_name(p)
            if p.lower() in DENY_NAMES:
                raise FsError(403, "That folder is protected.")
        path = os.path.join(root, *parts)
        if norm(os.path.realpath(path)) != norm(path):
            raise FsError(403, "That path goes through a link or junction, which AtlasSpace does not follow.")
        return path

    def locate(self, path):
        """Absolute path from our own journal -> (root id, rel), re-checked like client input."""
        n = norm(path)
        for r in self.roots:
            base = norm(r["path"])
            if n == base or n.startswith(base.rstrip(os.sep) + os.sep):
                rel = os.path.relpath(path, r["path"]).replace(os.sep, "/")
                rel = "" if rel == "." else rel
                if norm(self.resolve(r["id"], rel)) != n:
                    break
                return r["id"], rel
        raise FsError(403, "That path is outside your approved locations.")

    def rel(self, root_id, path):
        root = self.root(root_id)["path"]
        r = os.path.relpath(path, root)
        return "" if r == "." else r.replace(os.sep, "/")


def entry(path, st=None, link=False):
    name = os.path.basename(path)
    st = st or os.stat(path, follow_symlinks=False)
    is_dir = stat.S_ISDIR(st.st_mode)
    ext = "" if is_dir else os.path.splitext(name)[1].lower().lstrip(".")
    a = attrs(st)
    return {"name": name, "type": "link" if link else ("dir" if is_dir else "file"), "ext": ext,
            "category": "Folder" if is_dir else category(ext), "size": 0 if is_dir else st.st_size,
            "mtime": int(st.st_mtime), "ctime": int(getattr(st, "st_birthtime", st.st_ctime)),
            "hidden": name.startswith(".") or bool(a & stat.FILE_ATTRIBUTE_HIDDEN if a else 0),
            "readonly": bool(a & stat.FILE_ATTRIBUTE_READONLY) if a else not os.access(path, os.W_OK),
            "cloud": is_cloud_only(st), "sensitive": not is_dir and is_sensitive(name, ext)}


def list_dir(path, limit=50000):
    try:
        it = list(os.scandir(path))
    except FileNotFoundError:
        raise FsError(404, "This folder no longer exists.") from None
    except NotADirectoryError:
        raise FsError(400, "That is a file, not a folder.") from None
    except PermissionError:
        raise FsError(403, "You do not have permission to open this folder.") from None
    out, unreadable = [], 0
    for e in it:
        if e.name.lower() in DENY_NAMES or e.name.endswith(PARTIAL):
            continue
        try:
            link = e.is_symlink() or e.is_junction()
            out.append(entry(e.path, e.stat(follow_symlinks=False), link))
        except OSError:
            unreadable += 1
        if len(out) >= limit:
            break
    return {"entries": out, "truncated": len(out) >= limit, "unreadable": unreadable}


def walk(path, deadline, max_entries):
    """Yield (DirEntry, stat) under path, depth first, never following links. Stops at the budget."""
    stack, seen = [path], 0
    while stack:
        try:
            it = list(os.scandir(stack.pop()))
        except OSError:
            continue
        for e in it:
            seen += 1
            if seen > max_entries or time.monotonic() > deadline:
                raise TimeoutError
            if e.name.lower() in DENY_NAMES or e.is_symlink() or e.is_junction():
                continue
            try:
                st = e.stat(follow_symlinks=False)
            except OSError:
                continue
            if stat.S_ISDIR(st.st_mode):
                stack.append(e.path)
            yield e, st


def dir_size(path, budget_s=4.0, max_entries=300000):
    """Total size plus each direct child's size. partial=True when the budget ran out."""
    deadline = time.monotonic() + budget_s
    total = files = folders = 0
    children = {}
    partial = False
    base = norm(path) + os.sep
    try:
        for e, st in walk(path, deadline, max_entries):
            top = norm(e.path)[len(base):].split(os.sep)[0]
            if stat.S_ISDIR(st.st_mode):
                folders += 1
                children.setdefault(top, 0)
                continue
            files += 1
            total += st.st_size
            children[top] = children.get(top, 0) + st.st_size
    except TimeoutError:
        partial = True
    names = {norm(n): n for n in os.listdir(path)} if os.path.isdir(path) else {}
    kids = sorted(({"name": names.get(k, k), "size": v} for k, v in children.items()), key=lambda c: -c["size"])
    return {"size": total, "files": files, "folders": folders, "partial": partial, "children": kids[:50]}


def search(path, query, limit=300, budget_s=4.0):
    q = query.casefold().strip()
    if not q:
        return {"results": [], "partial": False}
    out, partial = [], False
    try:
        for e, st in walk(path, time.monotonic() + budget_s, 500000):
            if q in e.name.casefold():
                out.append((e.path, st))
                if len(out) >= limit:
                    partial = True
                    break
    except TimeoutError:
        partial = True
    return {"results": out, "partial": partial}


def preview(path):
    st = os.stat(path, follow_symlinks=False)
    if stat.S_ISDIR(st.st_mode):
        return {"kind": "none", "reason": "Folder"}
    ext = os.path.splitext(path)[1].lower().lstrip(".")
    if is_cloud_only(st):
        return {"kind": "none", "reason": "Online-only file: not opened, so it is not downloaded."}
    if is_sensitive(os.path.basename(path), ext):
        return {"kind": "none", "reason": "Possibly sensitive (by name): preview is off."}
    if ext in IMAGE_TYPES and st.st_size <= 50 << 20:
        return {"kind": "image"}
    with open(path, "rb") as f:
        head = f.read(65536)
    if ext in TEXT_EXTS or (head and b"\0" not in head[:4096] and ext not in IMAGE_TYPES):
        try:
            text = head.decode("utf-8")
        except UnicodeDecodeError:
            text = head.decode("utf-8", errors="replace")
        return {"kind": "text", "text": text, "truncated": st.st_size > len(head)}
    return {"kind": "none", "reason": "No preview for this file type."}


# ---------------- operations ----------------

def unique_name(folder, name):
    stem, ext = os.path.splitext(name)
    for i in range(2, 10000):
        cand = f"{stem} ({i}){ext}"
        if not os.path.lexists(os.path.join(folder, cand)):
            return cand
    raise FsError(409, "Could not find a free name.")


def same_name(a, b):
    return norm(a) == norm(b)


def check_source(path):
    if not os.path.lexists(path):
        raise FsError(404, f"{os.path.basename(path)} no longer exists.")
    st = os.stat(path, follow_symlinks=False)
    if stat.S_ISLNK(st.st_mode) or (os.name == "nt" and os.path.isjunction(path)):
        raise FsError(403, "Links and junctions are read-only in AtlasSpace.")
    return st


def plan(items, dest_dir, op):
    """Problems that block the operation, and name conflicts the user must resolve (skip or keep both)."""
    if not os.path.isdir(dest_dir):
        raise FsError(404, "The destination folder does not exist.")
    conflicts, problems = [], []
    d = norm(dest_dir)
    for src in items:
        name = os.path.basename(src)
        try:
            st = check_source(src)
        except FsError as e:
            problems.append({"name": name, "error": e.message})
            continue
        s = norm(src)
        if stat.S_ISDIR(st.st_mode) and (d == s or d.startswith(s + os.sep)):
            problems.append({"name": name, "error": "A folder cannot go inside itself."})
        elif op == "move" and same_name(os.path.dirname(src), dest_dir):
            problems.append({"name": name, "error": "Already in this folder."})
        elif op == "move" and os.stat(dest_dir).st_dev != st.st_dev:
            problems.append({"name": name, "error": "Different drive: copy it instead (moves across drives are not supported yet)."})
        elif op == "copy" and is_cloud_only(st):
            problems.append({"name": name, "error": "Online-only file: copying would download it."})
        elif os.path.lexists(os.path.join(dest_dir, name)):
            conflicts.append(name)
    return {"conflicts": conflicts, "problems": problems}


def target_for(src, dest_dir, conflict):
    name = os.path.basename(src)
    dst = os.path.join(dest_dir, name)
    if not os.path.lexists(dst):
        return dst
    if conflict == "keep_both":
        return os.path.join(dest_dir, unique_name(dest_dir, name))
    return None  # skip


def copy_file(src, dst, job):
    tmp = dst + PARTIAL
    if os.path.lexists(dst) or os.path.lexists(tmp):
        raise FsError(409, f"{os.path.basename(dst)} already exists.")
    try:
        with open(src, "rb") as fi, open(tmp, "xb") as fo:
            while True:
                if job.cancelled():
                    raise InterruptedError
                b = fi.read(CHUNK)
                if not b:
                    break
                fo.write(b)
                job.add_bytes(len(b))
        os.utime(tmp, ns=(os.stat(src).st_atime_ns, os.stat(src).st_mtime_ns))
        if os.path.lexists(dst):
            raise FsError(409, f"{os.path.basename(dst)} appeared during the copy.")
        os.rename(tmp, dst)
    finally:
        if os.path.lexists(tmp):
            os.remove(tmp)  # our own unfinished copy, never a user file


def copy_tree(src, dst, job):
    os.mkdir(dst)
    for e in sorted(os.scandir(src), key=lambda e: e.name):
        if job.cancelled():
            raise InterruptedError
        if e.is_symlink() or e.is_junction():
            job.error(e.name, "link skipped")
            continue
        if e.is_dir(follow_symlinks=False):
            copy_tree(e.path, os.path.join(dst, e.name), job)
        else:
            if is_cloud_only(e.stat(follow_symlinks=False)):
                job.error(e.name, "online-only file skipped")
                continue
            copy_file(e.path, os.path.join(dst, e.name), job)
            job.items_done += 1


def tree_bytes(paths):
    total = count = 0
    for p in paths:
        if os.path.isdir(p) and not os.path.islink(p):
            for _, st in walk(p, time.monotonic() + 10, 2_000_000):
                if not stat.S_ISDIR(st.st_mode):
                    total += st.st_size
                    count += 1
        elif os.path.isfile(p):
            total += os.path.getsize(p)
            count += 1
    return total, count


def do_copy(items, dest_dir, conflict, job):
    job.bytes_total, job.items_total = tree_bytes(items)
    done = job.done
    for src in items:
        if job.cancelled():
            break
        if not job.source_ok(src):
            continue
        dst = target_for(src, dest_dir, conflict)
        if dst is None:
            job.error(os.path.basename(src), "skipped (name exists)")
            continue
        job.current = os.path.basename(src)
        try:
            if os.path.isdir(src):
                copy_tree(src, dst, job)
            else:
                copy_file(src, dst, job)
                job.items_done += 1
            done.append({"to": dst})
        except InterruptedError:
            if os.path.isdir(dst):
                done.append({"to": dst, "partial": True})
            break
        except (FsError, OSError) as e:
            if os.path.isdir(dst):
                done.append({"to": dst, "partial": True})
            job.error(os.path.basename(src), getattr(e, "message", None) or str(e))


def rename_checked(src, dst):
    """Same-volume rename that never replaces an existing name.
    shortcut: check-then-rename has a tiny race on POSIX (os.rename replaces there); Windows refuses atomically."""
    if os.path.lexists(dst) and not same_name(src, dst):
        raise FsError(409, f"{os.path.basename(dst)} already exists.")
    st = os.stat(src, follow_symlinks=False)
    os.rename(src, dst)
    st2 = os.stat(dst, follow_symlinks=False)
    if st2.st_size != st.st_size or int(st2.st_mtime) != int(st.st_mtime):
        raise FsError(500, "Moved, but size or date changed: check the file.")


def do_move(items, dest_dir, conflict, job):
    job.items_total = len(items)
    for src in items:
        if job.cancelled():
            break
        if not job.source_ok(src):
            continue
        dst = target_for(src, dest_dir, conflict)
        if dst is None:
            job.error(os.path.basename(src), "skipped (name exists)")
            continue
        job.current = os.path.basename(src)
        try:
            rename_checked(src, dst)
        except (FsError, OSError) as e:
            job.error(os.path.basename(src), getattr(e, "message", None) or str(e))
            continue
        job.done.append({"from": src, "to": dst})
        job.items_done += 1


class _SHFILEOPSTRUCTW(ctypes.Structure):
    _fields_ = [("hwnd", ctypes.c_void_p), ("wFunc", ctypes.c_uint), ("pFrom", ctypes.c_wchar_p),
                ("pTo", ctypes.c_wchar_p), ("fFlags", ctypes.c_ushort), ("fAnyOperationsAborted", ctypes.c_int),
                ("hNameMappings", ctypes.c_void_p), ("lpszProgressTitle", ctypes.c_wchar_p)]


TRASH_SUPPORTED = os.name == "nt"


def recycle(path):
    """Send one item to the Windows Recycle Bin. FOF_WANTNUKEWARNING: Windows asks before any permanent delete."""
    if not TRASH_SUPPORTED:
        raise FsError(501, "The Recycle Bin is only supported on Windows.")
    FO_DELETE, ALLOWUNDO, NOCONFIRM, SILENT, NOERRORUI, NUKEWARN = 3, 0x40, 0x10, 0x4, 0x400, 0x4000
    op = _SHFILEOPSTRUCTW(None, FO_DELETE, os.path.abspath(path) + "\0", None,
                          ALLOWUNDO | NOCONFIRM | SILENT | NOERRORUI | NUKEWARN, 0, None, None)
    rc = ctypes.windll.shell32.SHFileOperationW(ctypes.byref(op))
    if rc or op.fAnyOperationsAborted or os.path.lexists(path):
        raise FsError(500, f"Windows could not move {os.path.basename(path)} to the Recycle Bin (code {rc}).")


def do_trash(items, job):
    job.items_total = len(items)
    for p in items:
        if job.cancelled():
            break
        if not job.source_ok(p):
            continue
        job.current = os.path.basename(p)
        try:
            recycle(p)
        except FsError as e:
            job.error(os.path.basename(p), e.message)
            continue
        job.done.append({"from": p})
        job.items_done += 1


# ---------------- open in the default Windows app ----------------
# Only passive document and media types. Never programs, scripts, shortcuts, installers, archives, web pages
# (they can run script), macro-capable or legacy Office formats. Windows picks the app by extension, so a
# program renamed to .pdf still opens in the PDF viewer, not as a program.
OPEN_EXTS = set("pdf txt md csv log rtf docx xlsx pptx odt ods odp epub png jpg jpeg gif webp bmp tif tiff heic "
                "mp3 wav flac m4a aac ogg wma mp4 mkv mov avi wmv webm m4v".split())
LAUNCH = getattr(os, "startfile", None)  # tests replace this; never a shell command


def opener(path):
    """Why a file can or cannot be opened, and which app Windows would use."""
    st = check_source(path)
    ext = os.path.splitext(path)[1].lower().lstrip(".")
    if stat.S_ISDIR(st.st_mode):
        return {"allowed": False, "reason": "Folders open inside AtlasSpace."}
    if ext not in OPEN_EXTS:
        return {"allowed": False, "reason": f"AtlasSpace does not open .{ext or '(no extension)'} files, so it never starts programs, scripts or macros."}
    if is_cloud_only(st):
        return {"allowed": False, "reason": "Online-only file: opening it would download it, so AtlasSpace leaves it alone."}
    if LAUNCH is None:
        return {"allowed": False, "reason": "Opening files in their app is only supported on Windows."}
    return {"allowed": True, "app": app_name(ext)}


def app_name(ext):
    if os.name != "nt":
        return ""
    buf, n = ctypes.create_unicode_buffer(260), ctypes.c_ulong(260)
    # AssocQueryStringW(ASSOCF_NONE, ASSOCSTR_FRIENDLYAPPNAME, ".ext", NULL, out, &len): read-only registry lookup
    ok = ctypes.windll.shlwapi.AssocQueryStringW(0, 4, "." + ext, None, buf, ctypes.byref(n)) == 0
    return buf.value if ok else ""


def open_file(path):
    info = opener(path)
    if not info["allowed"]:
        raise FsError(415, info["reason"])
    LAUNCH(path)  # os.startfile: ShellExecute "open" with the file as the only argument


# ---------------- jobs, journal, state ----------------

class Job:
    def __init__(self, kind, label):
        self.id, self.kind, self.label = uuid.uuid4().hex[:12], kind, label
        self.state, self.current, self.message = "running", "", ""
        self.bytes_total = self.bytes_done = self.items_total = self.items_done = 0
        self.errors, self.started, self.op_id, self.done = [], time.time(), None, []
        self._cancel = threading.Event()
        self._lock = threading.Lock()

    def cancelled(self):
        return self._cancel.is_set()

    def cancel(self):
        self._cancel.set()

    def add_bytes(self, n):
        with self._lock:
            self.bytes_done += n

    def error(self, name, msg):
        self.errors.append({"name": name, "error": msg})

    def source_ok(self, src):
        try:
            check_source(src)
            return True
        except FsError as e:
            self.error(os.path.basename(src), e.message)
            return False

    def view(self):
        return {k: getattr(self, k) for k in ("id", "kind", "label", "state", "current", "message", "bytes_total",
                                              "bytes_done", "items_total", "items_done", "errors", "started", "op_id")}


class Store:
    """App state outside the user's folders: journal (for undo) and favorites."""
    def __init__(self, state_dir):
        os.makedirs(state_dir, exist_ok=True)
        self.journal_path = os.path.join(state_dir, "journal.jsonl")
        self.state_path = os.path.join(state_dir, "state.json")
        self.lock = threading.Lock()
        self.jobs = {}

    def run(self, kind, label, fn, journal_op=None):
        job = Job(kind, label)
        self.jobs[job.id] = job

        def work():
            state = None
            try:
                fn(job)
            except FsError as e:
                state, job.message = "failed", e.message
            except Exception as e:  # report, never crash the server thread
                state, job.message = "failed", f"{type(e).__name__}: {e}"
            finally:
                if journal_op and job.done:  # journal whatever finished, so it can be undone
                    job.op_id = self.log(journal_op, job.done)
                # state last: clients treat "not running" as final
                job.state = state or ("cancelled" if job.cancelled() else "done" if not job.errors else "done with problems")
        threading.Thread(target=work, daemon=True).start()
        return job

    def log(self, op, items):
        rec = {"id": uuid.uuid4().hex[:12], "time": int(time.time()), "op": op, "items": items, "undone": False}
        with self.lock, open(self.journal_path, "a", encoding="utf-8") as f:
            f.write(json.dumps(rec) + "\n")
        return rec["id"]

    def journal(self, n=200):
        if not os.path.exists(self.journal_path):
            return []
        with self.lock, open(self.journal_path, encoding="utf-8") as f:
            recs = [json.loads(line) for line in f if line.strip()]
        undone = {r["undo_of"] for r in recs if r.get("undo_of")}
        out = [dict(r, undone=r["id"] in undone) for r in recs if not r.get("undo_of")]
        return out[-n:][::-1]

    def find(self, op_id):
        for r in self.journal(100000):
            if r["id"] == op_id:
                return r
        raise FsError(404, "Unknown operation.")

    def mark_undone(self, op_id):
        with self.lock, open(self.journal_path, "a", encoding="utf-8") as f:
            f.write(json.dumps({"id": uuid.uuid4().hex[:12], "time": int(time.time()), "undo_of": op_id}) + "\n")

    def state(self):
        if not os.path.exists(self.state_path):
            return {"favorites": []}
        with open(self.state_path, encoding="utf-8") as f:
            return json.load(f)

    def save_state(self, s):
        tmp = self.state_path + ".tmp"
        with self.lock:
            with open(tmp, "w", encoding="utf-8") as f:
                json.dump(s, f)
            os.replace(tmp, self.state_path)  # our own state file, not a user file


def undo(store, rec, confirm=False):
    """Reverse a logged move/rename (checks as forward) or send a copy's results to the Recycle Bin."""
    if rec["undone"]:
        raise FsError(409, "Already undone.")
    if rec["op"] in ("move", "rename"):
        for it in reversed(rec["items"]):
            if not os.path.lexists(it["to"]):
                raise FsError(409, f"{os.path.basename(it['to'])} is no longer where it was moved.")
            if os.path.lexists(it["from"]) and not same_name(it["from"], it["to"]):
                raise FsError(409, f"Something new is named {os.path.basename(it['from'])}: undo would replace it.")
            os.makedirs(os.path.dirname(it["from"]), exist_ok=True)
            rename_checked(it["to"], it["from"])
    elif rec["op"] in ("copy", "mkdir"):
        if not confirm:
            raise FsError(428, "Undoing a copy sends the copies to the Recycle Bin. Confirm to continue.")
        for it in rec["items"]:
            if os.path.lexists(it["to"]):
                recycle(it["to"])
    else:
        raise FsError(400, "This operation cannot be undone here. Restore items from the Recycle Bin.")
    store.mark_undone(rec["id"])
