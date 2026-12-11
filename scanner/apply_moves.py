"""Apply ONLY approved moves from the proposed manifest, or undo them. Never deletes, overwrites or edits content.

Usage: python -I apply_moves.py <output_dir> <approved_ids_file> [manifest.csv] [--dry-run]
       python -I apply_moves.py <output_dir> <ids_file> --undo [--dry-run]
The IDs file has one reference ID per line.
Each move: source must exist (with the scanned size, for forward moves); source and destination must resolve,
after following any symlink or junction, inside an authorized root and on the same drive; no file of that name
may exist at the destination; then os.rename (fails rather than overwrite on Windows), then size and modified
time are re-checked. Every attempt is appended to movement_log.csv. --undo moves each ID's last successful
move back from "to" to "from" with the same checks.
"""
import argparse, csv, json, os, time

ROOTS = []  # authorized roots, resolved: read from <output_dir>/scan_meta.json in main()


def real(p):
    return os.path.normcase(os.path.realpath(os.path.abspath(p)))


def inside_roots(p):
    """True if p, with every existing symlink/junction on its path resolved, lies inside an authorized root."""
    p = real(p)
    return any(p == r or p.startswith(r.rstrip(os.sep) + os.sep) for r in ROOTS)


def move(src, dst, expected_size, dry):
    """Checks, then renames src to dst. Returns (result, detail)."""
    dst_dir = os.path.dirname(dst)
    if not os.path.isfile(src):
        return "skipped", "source missing"
    if expected_size is not None and os.path.getsize(src) != expected_size:
        return "skipped", "source changed since scan"
    if not (inside_roots(src) and inside_roots(dst_dir)):
        return "skipped", "destination not authorized"
    if os.path.splitdrive(real(src))[0] != os.path.splitdrive(real(dst))[0]:
        return "skipped", "different drive (would copy)"
    if os.path.lexists(dst):
        return "skipped", "name already exists at destination"
    if dry:
        return "ok (dry run)", ""
    st = os.stat(src)
    created = not os.path.isdir(dst_dir)
    try:
        os.makedirs(dst_dir, exist_ok=True)
        if not inside_roots(dst_dir):  # re-check after creating folders: a link could have appeared meanwhile
            return "skipped", "destination not authorized"
        os.rename(src, dst)  # same volume rename; raises if dst exists
        st2 = os.stat(dst)
    except OSError as e:
        return "skipped", f"{type(e).__name__}: {e}"
    ok = st2.st_size == st.st_size and int(st2.st_mtime) == int(st.st_mtime) and not os.path.exists(src)
    return ("moved" if ok else "moved, CHECK FAILED"), ("created folder" if created else "")


def forward_plan(out, manifest, approved):
    sizes = {}
    with open(os.path.join(out, "virtual_index.csv"), encoding="utf-8") as f:
        for r in csv.DictReader(f):
            if r["id"] in approved:
                sizes[r["id"]] = int(r["size"])
    with open(os.path.join(out, manifest), encoding="utf-8") as f:
        plan = [r for r in csv.DictReader(f) if r["id"] in approved]
    for r in plan:
        if r.get("size"):
            sizes[r["id"]] = int(r["size"])
        src = os.path.join(r["from_folder"], r["file"])
        yield r["id"], src, os.path.join(r["to_folder"], r["file"]), sizes.get(r["id"], -1), "moved"


def undo_plan(log_path, approved):
    last = {}
    if os.path.exists(log_path):
        with open(log_path, encoding="utf-8") as f:
            for r in csv.DictReader(f):
                if r["id"] in approved and (r["result"].startswith("moved") or r["result"] == "undone"):
                    last[r["id"]] = r
    for i, r in last.items():
        if r["result"].startswith("moved"):  # undone already: nothing to do
            yield i, r["to"], r["from"], None, "undone"


def main():
    ap = argparse.ArgumentParser(description="Apply approved moves, or undo them.")
    ap.add_argument("output_dir")
    ap.add_argument("ids_file")
    ap.add_argument("manifest", nargs="?", default="proposed_movement_manifest.csv")
    ap.add_argument("--dry-run", action="store_true")
    ap.add_argument("--undo", action="store_true")
    a = ap.parse_args()
    with open(os.path.join(a.output_dir, "scan_meta.json"), encoding="utf-8") as f:
        ROOTS[:] = [real(r) for r in json.load(f)["roots"]]
    with open(a.ids_file, encoding="utf-8-sig") as f:
        approved = {l.strip() for l in f if l.strip()}
    log_path = os.path.join(a.output_dir, "movement_log.csv")
    steps = list(undo_plan(log_path, approved) if a.undo else forward_plan(a.output_dir, a.manifest, approved))
    new_log = not os.path.exists(log_path)
    with open(log_path, "a", newline="", encoding="utf-8") as lf:
        w = csv.writer(lf)
        if new_log:
            w.writerow(["time", "id", "from", "to", "result", "detail"])
        for i, src, dst, size, verb in steps:
            res, detail = move(src, dst, size, a.dry_run)
            if res.startswith("moved") and verb == "undone":
                res = res.replace("moved", "undone")
            w.writerow([time.strftime("%Y-%m-%d %H:%M:%S"), i, src, dst, res, detail])
            print(res, "|", os.path.basename(src), "->", os.path.dirname(dst), "|", detail)


if __name__ == "__main__":
    main()
