"""Apply ONLY approved moves from the proposed manifest. Never deletes, overwrites or edits content.

Usage: python -I apply_moves.py <output_dir> <approved_ids_file> [manifest.csv]   (one reference ID per line)
       add --dry-run to only check.
Each move: source must exist with the scanned size, destination must be inside an authorized root and on the
same drive, no file of that name may exist there, then os.rename (fails rather than overwrite on Windows),
then size and modified time are re-checked. Every attempt is appended to movement_log.csv (reversible: to,from).
"""
import csv, json, os, sys, time

ROOTS = []  # authorized roots: read from <output_dir>/scan_meta.json in main()


def inside_roots(p):
    p = os.path.normcase(os.path.abspath(p))
    return any(p == os.path.normcase(r) or p.startswith(os.path.normcase(r) + os.sep) for r in ROOTS)


def main():
    out, ids_file = sys.argv[1], sys.argv[2]
    ROOTS[:] = json.load(open(os.path.join(out, "scan_meta.json"), encoding="utf-8"))["roots"]
    dry = "--dry-run" in sys.argv
    args = [a for a in sys.argv[3:] if not a.startswith("--")]
    manifest = args[0] if args else "proposed_movement_manifest.csv"
    approved = {l.strip() for l in open(ids_file, encoding="utf-8-sig") if l.strip()}
    sizes = {}
    with open(os.path.join(out, "virtual_index.csv"), encoding="utf-8") as f:
        for r in csv.DictReader(f):
            if r["id"] in approved:
                sizes[r["id"]] = int(r["size"])
    plan = [r for r in csv.DictReader(open(os.path.join(out, manifest), encoding="utf-8")) if r["id"] in approved]
    for r in plan:
        if r.get("size"):
            sizes[r["id"]] = int(r["size"])
    log_path = os.path.join(out, "movement_log.csv")
    new_log = not os.path.exists(log_path)
    with open(log_path, "a", newline="", encoding="utf-8") as lf:
        w = csv.writer(lf)
        if new_log:
            w.writerow(["time", "id", "from", "to", "result", "detail"])
        for r in plan:
            src = os.path.join(r["from_folder"], r["file"])
            dst_dir = r["to_folder"]
            dst = os.path.join(dst_dir, r["file"])
            res, detail = "skipped", ""
            if not os.path.isfile(src):
                detail = "source missing"
            elif os.path.getsize(src) != sizes.get(r["id"], -1):
                detail = "source changed since scan"
            elif not (inside_roots(src) and inside_roots(dst_dir)):
                detail = "destination not authorized"
            elif os.path.splitdrive(src)[0].lower() != os.path.splitdrive(dst)[0].lower():
                detail = "different drive (would copy)"
            elif os.path.exists(dst):
                detail = "name already exists at destination"
            elif dry:
                res, detail = "ok (dry run)", ""
            else:
                st = os.stat(src)
                created = not os.path.isdir(dst_dir)
                os.makedirs(dst_dir, exist_ok=True)
                try:
                    os.rename(src, dst)  # same volume rename; raises if dst exists
                    st2 = os.stat(dst)
                    ok = st2.st_size == st.st_size and int(st2.st_mtime) == int(st.st_mtime) and not os.path.exists(src)
                    res, detail = ("moved" if ok else "moved, CHECK FAILED"), ("created folder" if created else "")
                except OSError as e:
                    detail = f"{type(e).__name__}: {e}"
            w.writerow([time.strftime("%Y-%m-%d %H:%M:%S"), r["id"], src, dst, res, detail])
            print(res, "|", r["file"], "->", dst_dir, "|", detail)


if __name__ == "__main__":
    main()
