"""Live data for the spatial view (app/index.html): runs the existing scanner and analyzer over the approved
locations, in-process, writing only into <state dir>/spatial. Same read-only rules as the scanner: metadata only,
links and junctions skipped, hashing only possible duplicates, never online-only or sensitive-named files."""
import contextlib, io, json, os, sys, threading, time

from atlasspace import fs

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "scanner"))
import analyze_universe  # noqa: E402
import scan_universe  # noqa: E402

LOCK = threading.Lock()  # the analyzer keeps its folder in a module global


def out_dir(state_dir):
    return os.path.join(state_dir, "spatial")


def info(state_dir):
    p = os.path.join(out_dir(state_dir), "universe_data.json")
    if not os.path.isfile(p):
        return None
    with open(os.path.join(out_dir(state_dir), "scan_meta.json"), encoding="utf-8") as f:
        meta = json.load(f)
    return {"built_at": int(os.path.getmtime(p)), "files": meta["files"], "folders": meta["folders"], "seconds": meta["seconds"]}


def build(policy, state_dir, job):
    out = out_dir(state_dir)
    os.makedirs(out, exist_ok=True)
    roots = [r["path"] for r in policy.roots]
    with LOCK:
        t0 = time.time()
        job.current = "reading folders"
        # skip the whole state folder (it can sit inside a root) and the explorer's protected names
        scan_universe.write_scan(out, roots, skip_dir=state_dir, skip_names=frozenset(fs.DENY_NAMES))
        if job.cancelled():
            return
        job.current = "classifying and finding duplicates"
        analyze_universe.OUT = out
        with contextlib.redirect_stdout(io.StringIO()):  # the analyzer prints a summary line; keep logs free of data
            analyze_universe.main()
        job.message = f"Spatial view built from {len(roots)} location{'s' * (len(roots) != 1)} in {time.time() - t0:.1f} s"
