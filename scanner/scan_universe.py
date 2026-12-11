"""Read-only metadata scan for the Digital Universe view.

Never opens file contents: os.scandir + DirEntry.stat() read directory metadata only,
so OneDrive cloud-only placeholders are not hydrated. Symlinks/junctions are not followed.
Usage: python -I scan_universe.py <output_dir> <root> [<root> ...]
"""
import argparse, csv, json, os, re, stat, time
from collections import defaultdict

RECALL_ON_DATA_ACCESS = 0x400000
RECALL_ON_OPEN = 0x40000
OFFLINE = 0x1000
PINNED = 0x80000

CATS = {
    "Documents": "pdf doc docx odt rtf txt md tex ppt pptx odp xls xlsx ods csv epub pages key numbers",
    "Images": "jpg jpeg png gif bmp webp heic heif tif tiff svg ico raw cr2 nef arw dng psd ai",
    "Video": "mp4 mkv mov avi wmv webm m4v flv 3gp mts",
    "Audio": "mp3 wav flac aac m4a ogg wma opus",
    "Archives": "zip rar 7z tar gz tgz bz2 xz iso dmg cab",
    "Installers": "exe msi msix appx appinstaller apk bat cmd ps1 jar deb rpm",
    "Code": "py ipynb js ts tsx jsx html htm css scss java c cpp h hpp cs go rs rb php sh json yml yaml toml xml sql r m swift kt dart vue lock ini cfg",
    "3D & Design": "stl obj fbx blend glb gltf 3mf step stp iges igs dwg dxf skp max ma mb usdz fig sketch xd indd",
    "Data & Models": "parquet feather h5 hdf5 npy npz pkl pt pth onnx ckpt safetensors db sqlite sqlite3 mat arff pcap pcapng log tsv",
}
EXT2CAT = {e: c for c, exts in CATS.items() for e in exts.split()}
# Name-based only (no content read). Matching files get their names redacted in the visual.
SENSITIVE_WORDS = ("passport", "aadhaar", "aadhar", "pan card", "pancard", "ssn", "social security",
                   "bank", "statement", "tax", "w2", "w-2", "1099", "payslip", "pay slip", "salary",
                   "invoice", "receipt", "medical", "prescription", "health", "insurance", "visa",
                   "i-20", "i20", "ead", "green card", "license", "licence", "driving", "birth cert",
                   "password", "credential", "secret", "token", "private key", "wallet", "seed phrase",
                   "transcript", "marksheet", "offer letter", "lease", "loan", "credit", "debit")
SENSITIVE_EXTS = {"kdbx", "pem", "key", "pfx", "p12", "ppk", "env", "gpg", "asc", "ovpn"}
COLLAPSE_DIRS = {"node_modules", ".git", "__pycache__", ".venv", "venv", "site-packages", ".next", ".cache", "dist", "build"}


def category(ext):
    return EXT2CAT.get(ext, "Other")


# Short words must stand alone ("ead" is in "readme", "tax" in "syntax"); longer ones may sit inside a name.
_SHORT = re.compile(r"(?<![a-z])(?:" + "|".join(re.escape(w) for w in SENSITIVE_WORDS if len(w) <= 4) + r")s?(?![a-z])")
_LONG = tuple(w for w in SENSITIVE_WORDS if len(w) > 4)


def is_sensitive(name, ext):
    n = name.lower()
    return ext in SENSITIVE_EXTS or n.startswith("id_rsa") or bool(_SHORT.search(n)) or any(w in n for w in _LONG)


def scan(roots, outdir, skip_names=frozenset()):
    now = time.time()
    outdir_norm = os.path.normcase(os.path.abspath(outdir))
    rows, errors = [], []
    dirs = defaultdict(lambda: {"size": 0, "count": 0, "cloud": 0, "cats": defaultdict(int)})
    skipped_links = 0
    root_norms = {os.path.normcase(os.path.abspath(r)) for r in roots}
    for root in roots:
        stack = [(root, False)]
        while stack:
            path, in_collapsed = stack.pop()
            p_norm = os.path.normcase(os.path.abspath(path))
            # skip our own output, and nested roots (e.g. OneDrive\Desktop under OneDrive) so nothing is counted twice
            if p_norm == outdir_norm or (path != root and p_norm in root_norms):
                continue
            dirs[path]  # register every folder, so empty ones show up with count 0
            try:
                entries = list(os.scandir(path))
            except OSError as e:
                errors.append({"path": path, "error": type(e).__name__})
                continue
            for ent in entries:
                if ent.name.lower() in skip_names:  # e.g. the explorer's protected folders (.ssh, AppData)
                    continue
                try:
                    if ent.is_symlink() or ent.is_junction():
                        skipped_links += 1
                        continue
                    st = ent.stat(follow_symlinks=False)
                except OSError as e:
                    errors.append({"path": ent.path, "error": type(e).__name__})
                    continue
                if stat.S_ISDIR(st.st_mode):
                    stack.append((ent.path, in_collapsed or ent.name.lower() in COLLAPSE_DIRS))
                    continue
                attrs = st.st_file_attributes
                cloud_only = bool(attrs & (RECALL_ON_DATA_ACCESS | OFFLINE | RECALL_ON_OPEN)) and not attrs & PINNED
                ext = os.path.splitext(ent.name)[1].lower().lstrip(".")
                cat = category(ext)
                sens = is_sensitive(ent.name, ext)
                rel_root = root
                rows.append({
                    "root": rel_root, "dir": path, "name": ent.name, "ext": ext, "category": cat,
                    "size": st.st_size, "ctime": int(getattr(st, "st_birthtime", st.st_ctime)), "mtime": int(st.st_mtime),
                    "cloud_only": cloud_only, "sensitive": sens, "in_dev_bundle": in_collapsed,
                })
                # roll file into every ancestor dir up to its root
                d = path
                while True:
                    a = dirs[d]
                    a["size"] += st.st_size; a["count"] += 1; a["cloud"] += cloud_only; a["cats"][cat] += 1
                    if os.path.normcase(d) == os.path.normcase(root):
                        break
                    parent = os.path.dirname(d)
                    if parent == d:
                        break
                    d = parent
    return rows, dirs, errors, skipped_links, now


def main():
    ap = argparse.ArgumentParser(description="Read-only metadata scan of the given folders.")
    ap.add_argument("output_dir")
    ap.add_argument("roots", nargs="+", help="folders to scan")
    a = ap.parse_args()
    outdir, roots = a.output_dir, [os.path.abspath(r) for r in a.roots]
    missing = [r for r in roots if not os.path.isdir(r)]
    if missing:
        ap.error("not a folder: " + ", ".join(missing))
    os.makedirs(outdir, exist_ok=True)
    t0 = time.time()
    rows, dirs, errors, skipped_links, _ = write_scan(outdir, roots)
    print(f"files={len(rows)} folders={len(dirs)} errors={len(errors)} links_skipped={skipped_links} secs={time.time()-t0:.1f}")


def write_scan(outdir, roots, skip_dir=None, skip_names=frozenset()):
    """Scan and write file_index.csv, folder_index.json and scan_meta.json into outdir."""
    t0 = time.time()
    rows, dirs, errors, skipped_links, now = scan(roots, skip_dir or outdir, skip_names)
    with open(os.path.join(outdir, "file_index.csv"), "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0].keys()) if rows else ["root"])
        w.writeheader(); w.writerows(rows)
    dir_out = {d: {"size": a["size"], "count": a["count"], "cloud": a["cloud"], "cats": dict(a["cats"])} for d, a in dirs.items()}
    with open(os.path.join(outdir, "folder_index.json"), "w", encoding="utf-8") as f:
        json.dump(dir_out, f)
    with open(os.path.join(outdir, "scan_meta.json"), "w", encoding="utf-8") as f:
        json.dump({"scanned_at_unix": int(now), "roots": roots, "files": len(rows), "folders": len(dirs),
                   "errors": errors[:500], "error_count": len(errors), "skipped_links": skipped_links,
                   "seconds": round(time.time() - t0, 1)}, f, indent=1)
    return rows, dirs, errors, skipped_links, now


if __name__ == "__main__":
    main()
