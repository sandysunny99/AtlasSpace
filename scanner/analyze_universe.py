"""Build reports + artifact data from the read-only scan.

Reads only scan output, except SHA-256 hashing of same-size duplicate candidates
(opened 'rb', read-only; skips cloud-only, sensitive and dev-bundle files).
Writes only into the output folder.
Usage: python -I analyze_universe.py <output_dir>
"""
import argparse, csv, hashlib, json, os, re, time
from collections import Counter, defaultdict
from concurrent.futures import ThreadPoolExecutor

BS = "\\"
def _out_dir():
    ap = argparse.ArgumentParser(description="Classify, hash duplicates and write reports from a scan.")
    ap.add_argument("output_dir", help="folder written by scan_universe.py")
    d = ap.parse_args().output_dir
    if not os.path.isfile(os.path.join(d, "scan_meta.json")):
        ap.error(f"{d} has no scan_meta.json: run scan_universe.py first")
    return d


OUT = _out_dir() if __name__ == "__main__" else None
GENERIC = re.compile(r"^(new folder( \(\d+\))?|untitled.*|misc|temp|tmp|new|folder\d*)$", re.I)
SYSTEM_FILES = {"desktop.ini", "thumbs.db", ".ds_store"}  # never proposed for moving
TOKEN = re.compile(r"[a-z0-9]{3,}")
VERSIONY = re.compile(r"( - copy|\(\d+\)|_v\d+|\bv\d+\b|final|backup|old)", re.I)

# (area, sub-area, pattern) checked against a folder or file name, first match wins
RULES = [
    ("Education", "M.Tech", r"m\.? ?tech"),
    ("Education", "MS preparation", r"\bms prep|\bgre\b|toefl|ielts|\bsop\b|\blor\b"),
    ("Education", "Courses & notes", r"syllabus|lecture|semester|assignment|exam|question paper|notes|course|thesis|university|college"),
    ("Professional", "Resumes", r"resume|\bcv\b"),
    ("Professional", "Employment", r"relieving|offer letter|appraisal|payslip"),
    ("Professional", "Interview prep", r"interview"),
    ("Professional", "Case studies", r"case ?study|casestudy"),
    ("Professional", "Certifications & training", r"certif|training|badge"),
    ("Technology", "Security / SOC", r"\bsoc\b|siem|cyber|security|forensic|evidence|malware|pentest|vapt"),
    ("Technology", "Databases", r"sql|\bdba\b|postgres|mysql|oracle|mongo"),
    ("Technology", "Cloud", r"azure|\baws\b|\bgcp\b|cloud"),
    ("Technology", "AI / ML", r"\brag\b|\bllm|\bml\b|\bai\b|predict|machine learning|deep learning|model"),
    ("Technology", "Blockchain & payments", r"blockchain|crosspay|payment"),
    ("Technology", "Projects & code", r"project|playground|github|code|script|rainmeter|chatgpt|copilot"),
    ("Personal", "Device backups", r"lenovo|backup|phone link|quick share"),
    ("Personal", "CCTV", r"cc ?tv"),
    ("Personal", "Documents & scans", r"scan|attachment|personal|travel|ticket"),
    ("Multimedia", "Pictures & wallpapers", r"picture|photo|wallpaper|screenshot|camera|captures"),
    ("Multimedia", "Video & music", r"video|music|movie"),
    ("Other", "Installers", r"\bapps?\b|installer|setup"),
]
RULES = [(a, s, re.compile(p, re.I)) for a, s, p in RULES]
EXT_AREA = {"Images": ("Multimedia", "Pictures & wallpapers"), "Video": ("Multimedia", "Video & music"),
            "Audio": ("Multimedia", "Video & music"), "Code": ("Technology", "Projects & code"),
            "Data & Models": ("Technology", "AI / ML"), "3D & Design": ("Multimedia", "Design"),
            "Installers": ("Other", "Installers"), "Archives": ("Other", "Archives")}


def match(name):
    for a, s, p in RULES:
        if p.search(name):
            return a, s
    return None


def load():
    with open(os.path.join(OUT, "scan_meta.json"), encoding="utf-8") as f:
        meta = json.load(f)
    with open(os.path.join(OUT, "folder_index.json"), encoding="utf-8") as f:
        folders = json.load(f)
    rows = []
    with open(os.path.join(OUT, "file_index.csv"), encoding="utf-8") as f:
        index = list(csv.DictReader(f))
    for r in index:
        for k in ("size", "ctime", "mtime"):
            r[k] = int(r[k])
        for k in ("cloud_only", "sensitive", "in_dev_bundle"):
            r[k] = r[k] == "True"
        rows.append(r)
    return meta, folders, rows


def root_of(path, roots):
    best = ""
    for r in roots:
        if (path == r or path.startswith(r + BS)) and len(r) > len(best):
            best = r
    return best


def folder_area(path, root, cache):
    """Nearest ancestor (up to root) whose name matches a rule. Returns (area, sub, matched_name)."""
    if path in cache:
        return cache[path]
    res = None
    if path != root:
        m = match(os.path.basename(path))
        res = (m[0], m[1], os.path.basename(path)) if m else folder_area(os.path.dirname(path), root, cache)
    cache[path] = res
    return res


HASH_CACHE = {}


def sha256(path, size, mtime):
    key = f"{path}|{size}|{mtime}"
    if key in HASH_CACHE:
        return HASH_CACHE[key]
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    HASH_CACHE[key] = h.hexdigest()
    return HASH_CACHE[key]


def main():
    meta, folders, rows = load()
    cache_path = os.path.join(OUT, "hash_cache.json")
    if os.path.exists(cache_path):
        with open(cache_path, encoding="utf-8") as f:
            HASH_CACHE.update(json.load(f))
    roots = meta["roots"]
    cache = {}

    # ---------- classify every file ----------
    for i, r in enumerate(rows):
        r["id"] = f"F{i:06d}"
        r["root"] = root_of(r["dir"], roots)
        rel = r["dir"][len(r["root"]):].strip(BS)
        r["depth"] = 0 if not rel else rel.count(BS) + 1
        r["top"] = rel.split(BS)[0] if rel else ""
        fa = folder_area(r["dir"], r["root"], cache)
        nm = match(os.path.splitext(r["name"])[0])
        if fa:
            r["area"], r["sub"], r["conf"], r["why"] = fa[0], fa[1], "high", f"in folder '{fa[2]}'"
        elif nm:
            r["area"], r["sub"], r["conf"], r["why"] = nm[0], nm[1], "medium", "file name keyword"
        elif r["category"] in EXT_AREA:
            a, s = EXT_AREA[r["category"]]
            r["area"], r["sub"] = a, s
            r["conf"] = "high" if r["category"] in ("Installers", "Archives") else "medium"
            r["why"] = f"file type ({r['ext'] or 'none'})"
        else:
            r["area"], r["sub"], r["conf"], r["why"] = "Needs review", "Unclassified", "low", "no evidence beyond file type"
        if r["sensitive"]:
            r["area"], r["sub"] = ("Personal", "Sensitive (names only, not opened)") if r["area"] == "Needs review" else (r["area"], r["sub"])
        if r["in_dev_bundle"]:
            r["status"] = "dependency"
        elif r["depth"] == 0:
            r["status"] = "loose"
        else:
            r["status"] = "organized"

    # ---------- duplicates ----------
    by_size = defaultdict(list)
    for r in rows:
        if r["size"] > 0 and not r["cloud_only"] and not r["sensitive"] and not r["in_dev_bundle"]:
            by_size[r["size"]].append(r)
    hashed = hash_err = 0
    hashed_bytes = 0
    by_hash = defaultdict(list)
    cands = [r for grp in by_size.values() if len(grp) > 1 for r in grp]

    def hash_one(r):
        try:
            return r, sha256(os.path.join(r["dir"], r["name"]), r["size"], r["mtime"])
        except OSError:
            return r, None
    # threads overlap the per-file open cost (antivirus scanning dominates on Windows); results are identical
    with ThreadPoolExecutor(max_workers=8) as ex:
        for r, h in ex.map(hash_one, cands):
            if h is None:
                hash_err += 1
                continue
            r["sha256"] = h
            hashed += 1; hashed_bytes += r["size"]
            by_hash[h].append(r)
    with open(cache_path, "w", encoding="utf-8") as f:
        json.dump(HASH_CACHE, f)
    dup_groups = []
    for grp in by_hash.values():
        if len(grp) > 1:
            gid = f"D{len(dup_groups):04d}"
            grp.sort(key=lambda r: (r["mtime"], len(r["dir"])))
            for r in grp:
                r["dup"] = gid
            names = {r["name"].lower() for r in grp}
            dup_groups.append({"id": gid, "match": "exact (SHA-256)", "same_name": len(names) == 1,
                               "size": grp[0]["size"], "copies": len(grp),
                               "wasted": grp[0]["size"] * (len(grp) - 1),
                               "files": [r["id"] for r in grp]})
    dup_groups.sort(key=lambda g: -g["wasted"])
    # same name, different content (versions) — never treated as disposable
    by_name = defaultdict(list)
    for r in rows:
        if not r["in_dev_bundle"] and r["size"] > 0:
            by_name[r["name"].lower()].append(r)
    name_groups = []
    for grp in by_name.values():
        if len(grp) > 1 and len({r.get("sha256") or (r["size"], r["mtime"]) for r in grp}) > 1 and len({r["size"] for r in grp}) > 1:
            name_groups.append({"name": "(sensitive name hidden)" if grp[0]["sensitive"] else grp[0]["name"],
                                "copies": len(grp), "files": [r["id"] for r in grp][:12]})
    name_groups.sort(key=lambda g: -g["copies"])

    # ---------- folders ----------
    fol = {}
    for p, a in folders.items():
        root = root_of(p, roots)
        rel = p[len(root):].strip(BS)
        depth = 0 if not rel else rel.count(BS) + 1
        name = os.path.basename(p) if rel else p
        dev = any(seg.lower() in ("node_modules", ".git", "__pycache__", ".venv", "venv", "site-packages", ".next", ".cache", "dist", "build") for seg in rel.split(BS))
        fa = folder_area(p, root, cache)
        fol[p] = {"path": p, "root": root, "rel": rel, "depth": depth, "name": name, "size": a["size"], "count": a["count"],
                  "cloud": a["cloud"], "cats": a["cats"], "dev": dev, "generic": bool(GENERIC.match(name)) if rel else False,
                  "area": fa[0] if fa else None, "sub": fa[1] if fa else None}
    empty = [f for f in fol.values() if f["count"] == 0 and f["rel"] and not f["dev"]]
    user_folders = [f for f in fol.values() if f["rel"] and not f["dev"]]
    generic = [f for f in user_folders if f["generic"]]
    # protected = existing user folders that already hold a coherent set (>=3 files) and have a meaningful name
    for f in fol.values():
        f["protected"] = bool(f["rel"]) and not f["dev"] and not f["generic"] and f["count"] >= 3
    # topic seen in more than one place (e.g. 'M.Tech' on Desktop and in Downloads)
    topic_places = defaultdict(set)
    for f in user_folders:
        if f["depth"] == 1:
            key = re.sub(r"[^a-z0-9]", "", f["name"].lower())
            topic_places[key].add(f["path"])
        if f["depth"] == 1 and f["sub"]:
            topic_places["sub:" + f["sub"]].add(f["path"])
    split_topics, seen_sets = [], set()
    for k, v in sorted(topic_places.items(), key=lambda kv: kv[0].startswith("sub:")):
        if len(v) > 1 and frozenset(v) not in seen_sets:
            seen_sets.add(frozenset(v)); split_topics.append({"topic": k.replace("sub:", ""), "folders": sorted(v)})

    # ---------- proposals (virtual only) ----------
    tops = {f["path"]: f for f in fol.values() if f["depth"] == 1 and not f["dev"]}
    proposals = []
    new_folders = Counter()
    names_in = defaultdict(set)
    for r in rows:
        names_in[r["dir"]].add(r["name"].lower())
    dup_where = defaultdict(list)
    for r in rows:
        if r.get("dup"):
            dup_where[r["dup"]].append(r["dir"])
    tentative = []
    for r in rows:
        r["dest"] = None
        if r["status"] != "loose":
            continue
        leave = None
        if r["name"].lower() in SYSTEM_FILES or r["ext"] in ("lnk", "url"):
            leave = "system file or shortcut: never moved"
        elif r["sensitive"] or r["conf"] == "low":
            leave = "uncertain or sensitive: leave untouched"
        elif r.get("dup") and any(d != r["dir"] for d in dup_where[r["dup"]]):
            other = next(d for d in dup_where[r["dup"]] if d != r["dir"])
            leave = f"exact copy already in {other}: kept as is, your call"
        if leave:
            r["dest_conf"], r["dest_why"] = "low", leave
            continue
        # prefer an existing folder in the same root: same sub-area (best name-token overlap), then same area
        stem = lambda text: {t.rstrip("s") for t in TOKEN.findall(text.lower())}
        toks = stem(r["name"])
        def best(cands, toks=toks, stem=stem):
            return max(cands, key=lambda c: (len(toks & stem(c["name"])), c["count"]))
        same = [t for t in tops.values() if t["root"] == r["root"] and t["sub"] == r["sub"]]
        if same:
            dest, why, new = best(same)["path"], f"existing folder for {r['sub']}", False
        else:
            label = r["sub"] if r["sub"] in ("Installers", "Archives") else r["sub"].split(" ")[0].split("/")[0]
            dest, why, new = r["root"] + BS + "_" + re.sub(r"[^\w .&-]", "", label).strip(), f"new folder for {r['sub']}", True
            tentative.append((r, None, "too few files for a new folder: leave untouched"))
        r["dest"], r["dest_conf"], r["dest_why"], r["_new"] = dest, r["conf"], why, new
    # a new folder is only worth it for 3+ files; otherwise fall back as recorded above
    count_new = Counter(r["dest"] for r in rows if r.get("_new"))
    for r, alt, why in tentative:
        if count_new[r["dest"]] < 3:
            r["dest"], r["_new"], r["dest_why"] = alt, False, why
            if alt is None:
                r["dest_conf"] = "low"
    for r in rows:
        if not r["dest"]:
            continue
        if r["name"].lower() in names_in.get(r["dest"], ()):  # never overwrite: name already taken there
            r["dest"], r["dest_conf"], r["dest_why"] = None, "low", "a file with this name already exists in the destination"
            continue
        if r.get("_new"):
            new_folders[r["dest"]] += 1
        proposals.append({"id": r["id"], "name": r["name"], "from": r["dir"], "to": r["dest"], "new_folder": bool(r.get("_new")),
                          "confidence": r["dest_conf"], "reason": f"{r['why']}; {r['dest_why']}", "size": r["size"]})

    # self-check: no proposal stays in place, overwrites a name, or moves a system file
    for p in proposals:
        assert p["to"] != p["from"] and p["name"].lower() not in names_in.get(p["to"], ()) and p["name"].lower() not in SYSTEM_FILES, p

    # ---------- health score (non-dependency files only) ----------
    user = [r for r in rows if not r["in_dev_bundle"]]
    n = len(user) or 1
    placed = sum(r["status"] == "organized" for r in user) / n
    categorized = sum(r["conf"] in ("high", "medium") for r in user) / n
    naming = 1 - len(generic) / (len([f for f in user_folders]) or 1)
    extra_copies = sum(g["copies"] - 1 for g in dup_groups)
    redundancy = 1 - extra_copies / n
    nav = sum(r["depth"] <= 6 for r in user) / n
    parts = [("Placement: files inside a folder, not loose at a root", 30, placed),
             ("Categorization: files classified with high/medium confidence", 25, categorized),
             ("Naming: folders without generic names (New folder, Untitled...)", 15, naming),
             ("Redundancy: 1 - extra exact copies / files", 15, redundancy),
             ("Navigation: files no deeper than 6 levels", 15, nav)]
    score = round(sum(w * v for _, w, v in parts))

    write_outputs(meta, rows, fol, dup_groups, name_groups, proposals, new_folders, empty, generic, split_topics,
                  parts, score, hashed, hashed_bytes, hash_err)


def human(b):
    for u in ("B", "KB", "MB", "GB", "TB"):
        if b < 1024 or u == "TB":
            return f"{b:.1f} {u}" if u != "B" else f"{b} B"
        b /= 1024


def disp(r):
    return f"(sensitive .{r['ext']} file, name hidden)" if r["sensitive"] else r["name"]


def write_outputs(meta, rows, fol, dups, name_groups, proposals, new_folders, empty, generic, split_topics, parts, score, hashed, hashed_bytes, hash_err):
    ts = time.strftime("%Y-%m-%d %H:%M %Z", time.localtime(meta["scanned_at_unix"]))
    byid = {r["id"]: r for r in rows}
    user = [r for r in rows if not r["in_dev_bundle"]]
    # CSV indexes
    with open(os.path.join(OUT, "virtual_index.csv"), "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(["id", "original_path", "size", "created", "modified", "type", "area", "sub_area", "confidence", "evidence", "status", "duplicate_group", "suggested_destination"])
        for r in rows:
            w.writerow([r["id"], r["dir"] + BS + (r["name"] if not r["sensitive"] else "[name hidden]"), r["size"],
                        time.strftime("%Y-%m-%d", time.localtime(r["ctime"])), time.strftime("%Y-%m-%d", time.localtime(r["mtime"])),
                        r["category"], r["area"], r["sub"], r["conf"], r["why"], r["status"], r.get("dup", ""), r.get("dest") or ""])
    with open(os.path.join(OUT, "proposed_movement_manifest.csv"), "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(["id", "file", "from_folder", "to_folder", "new_folder", "confidence", "reason", "status"])
        for p in proposals:
            w.writerow([p["id"], p["name"], p["from"], p["to"], p["new_folder"], p["confidence"], p["reason"], "PROPOSED - NOT APPROVED, NOT MOVED"])
    with open(os.path.join(OUT, "duplicates.csv"), "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(["group", "match", "size", "copies", "wasted_bytes", "path"])
        for g in dups:
            for fid in g["files"]:
                r = byid[fid]
                w.writerow([g["id"], g["match"], g["size"], g["copies"], g["wasted"], r["dir"] + BS + r["name"]])

    # Markdown report
    cat = Counter(); catsz = Counter(); area = Counter(); areasz = Counter()
    for r in user:
        cat[r["category"]] += 1; catsz[r["category"]] += r["size"]; area[r["area"]] += 1; areasz[r["area"]] += r["size"]
    total = sum(r["size"] for r in rows)
    dev_n = len(rows) - len(user)
    L = ["# Digital Universe report", "", f"Snapshot scanned {ts}. Read-only: nothing was moved, renamed, deleted or edited.", "",
         "## Scope", "", "| Root | Files | Size | Cloud-only (not downloaded) |", "|---|--:|--:|--:|"]
    for root in meta["roots"]:
        rr = [r for r in rows if r["root"] == root]
        L.append(f"| {root} | {len(rr):,} | {human(sum(r['size'] for r in rr))} | {sum(r['cloud_only'] for r in rr):,} |")
    L += ["", f"Total: {len(rows):,} files, {len(fol):,} folders, {human(total)}. {dev_n:,} files sit in software dependency folders (node_modules, .git, venv...) and are left alone and excluded from scoring.",
          f"Scan errors: {meta['error_count']}. Links/junctions skipped: {meta['skipped_links']}.", "",
          f"## Organization health: {score}/100", "", "| Criterion | Weight | Value | Points |", "|---|--:|--:|--:|"]
    for name, wgt, v in parts:
        L.append(f"| {name} | {wgt} | {v:.1%} | {wgt * v:.1f} |")
    L += ["", "## Files by type (excluding dependencies)", "", "| Type | Files | Size |", "|---|--:|--:|"]
    L += [f"| {c} | {cat[c]:,} | {human(catsz[c])} |" for c, _ in cat.most_common()]
    L += ["", "## Files by area (semantic, metadata-only)", "", "| Area | Files | Size |", "|---|--:|--:|"]
    L += [f"| {a} | {area[a]:,} | {human(areasz[a])} |" for a, _ in area.most_common()]
    tops = sorted([f for f in fol.values() if f["depth"] == 1], key=lambda f: -f["size"])
    L += ["", "## Existing structure (top-level folders)", "", "| Folder | Files | Size | Area | Protected |", "|---|--:|--:|---|---|"]
    L += [f"| {f['path']} | {f['count']:,} | {human(f['size'])} | {f['sub'] or '-'} | {'yes' if f['protected'] else 'no'} |" for f in tops]
    L += ["", "## Largest files", "", "| File | Size | Folder |", "|---|--:|---|"]
    L += [f"| {disp(r)} | {human(r['size'])} | {r['dir']} |" for r in sorted(user, key=lambda r: -r["size"])[:25]]
    L += ["", "## Exact duplicates", "", f"Hashed {hashed:,} same-size candidates ({human(hashed_bytes)}), {hash_err} unreadable. {len(dups):,} groups, {sum(g['copies'] - 1 for g in dups):,} extra copies, {human(sum(g['wasted'] for g in dups))} reclaimable if you chose to. Nothing was removed. Cloud-only, sensitive and dependency files were not hashed.", "",
          "| Group | Copies | Size each | Example |", "|---|--:|--:|---|"]
    L += [f"| {g['id']} | {g['copies']} | {human(g['size'])} | {byid[g['files'][0]]['name']} |" for g in dups[:30]]
    L += ["", f"Same name, different content (likely versions, keep): {len(name_groups):,} names. Top: " + ", ".join(f"{g['name']} x{g['copies']}" for g in name_groups[:10]), "",
          "## Same topic in several places (review, no auto-merge)", ""]
    L += [f"- **{t['topic']}**: " + " ; ".join(t["folders"]) for t in split_topics]
    L += ["", "## Folders needing attention", "", f"- Empty folders: {len(empty)}" + ("" if not empty else " (e.g. " + "; ".join(f["path"] for f in empty[:8]) + ")"),
          f"- Generic names: {len(generic)}" + ("" if not generic else " (" + "; ".join(f["path"] for f in generic[:10]) + ")"), "",
          "## Proposed relocations (virtual only, need your approval)", "",
          f"{len(proposals)} loose files have a confident destination; new folders proposed: " + (", ".join(f"{k} ({v})" for k, v in new_folders.items()) or "none"), "",
          "| File | From | To | Confidence |", "|---|---|---|---|"]
    L += [f"| {p['name']} | {p['from']} | {p['to']} | {p['confidence']} |" for p in proposals[:80]]
    if len(proposals) > 80:
        L.append(f"| ... {len(proposals) - 80} more in proposed_movement_manifest.csv | | | |")
    L += ["", "## Limits", "", "- Classification uses names, folders and types only; no document contents were read.",
          "- Files with sensitive-looking names are listed without their names and never opened.",
          "- OneDrive cloud-only files were not downloaded; they are counted from metadata and not hashed.",
          "- Similar images and near-duplicate documents were not detected (that needs content analysis)."]
    with open(os.path.join(OUT, "REPORT.md"), "w", encoding="utf-8") as f:
        f.write("\n".join(L))

    # ---------- artifact data ----------
    fid = {}
    keep = []
    nkids = Counter()
    for f in sorted(fol.values(), key=lambda f: (f["depth"], -f["size"])):
        parent = os.path.dirname(f["path"]) if f["rel"] else None
        if f["rel"] and parent not in fid:
            continue
        if f["depth"] > 6 or (f["dev"] and os.path.basename(os.path.dirname(f["path"])).lower() in ("node_modules", ".git", "site-packages", "venv", ".venv")):
            continue
        if f["rel"] and nkids[parent] >= 150:
            continue
        nkids[parent] += 1
        fid[f["path"]] = len(keep)
        keep.append({"p": fid.get(parent), "n": f["name"], "path": f["path"], "d": f["depth"], "s": f["size"], "c": f["count"],
                     "cl": f["cloud"], "cats": f["cats"], "dev": f["dev"], "pr": f["protected"], "g": f["generic"], "a": f["area"], "sub": f["sub"]})
    # notable files
    pick = {}
    def add(r, why):
        if r["dir"] in fid:
            pick.setdefault(r["id"], (r, set()))[1].add(why)
    for r in user:
        if r["status"] == "loose": add(r, "loose")
    for r in sorted(user, key=lambda r: -r["size"])[:250]: add(r, "large")
    for r in sorted(user, key=lambda r: -r["mtime"])[:150]: add(r, "recent")
    per = defaultdict(list)
    for r in user:
        per[r["dir"]].append(r)
    for d, lst in per.items():
        if d in fid:
            for r in sorted(lst, key=lambda r: -r["size"])[:40]:
                add(r, "sample")
    # duplicates last: added first they filled the 24k cap and crowded out normal files
    for r in user:
        if r.get("dup"): add(r, "dup")
    # pending hand-curated batch (not yet approved), names of sensitive files hidden
    byp = {(r["dir"], r["name"]): r for r in rows}
    # pending_manifest.csv; batch2_manifest.csv is the prototype's name, still read for old output folders
    mp = next((p for p in (os.path.join(OUT, n) for n in ("pending_manifest.csv", "batch2_manifest.csv")) if os.path.exists(p)), None)
    pending = []
    if mp:
        with open(mp, encoding="utf-8") as f:
            curated = list(csv.DictReader(f))
        for m in curated:
            r = byp.get((m["from_folder"], m["file"]))
            if m["status"].startswith("PROPOSED"):
                pending.append({"id": m["id"], "n": disp(r) if r else m["file"], "from": m["from_folder"], "to": m["to_folder"],
                                "why": m["reason"], "s": int(m["size"] or 0), "fid": r["id"] if r else None})
    files = []
    for r, why in list(pick.values())[:24000]:
        files.append({"id": r["id"], "f": fid[r["dir"]], "n": disp(r), "e": r["ext"], "t": r["category"], "s": r["size"], "ct": r["ctime"], "mt": r["mtime"],
                      "a": r["area"], "sub": r["sub"], "cf": r["conf"], "why": r["why"], "st": r["status"], "dup": r.get("dup"),
                      "cl": r["cloud_only"], "sens": r["sensitive"], "dest": r.get("dest"), "dw": r.get("dest_why"), "tags": sorted(why)})
    # area aggregates for proposed view
    agg = defaultdict(lambda: {"files": 0, "size": 0, "folders": set()})
    for r in user:
        k = (r["area"], r["sub"]); agg[k]["files"] += 1; agg[k]["size"] += r["size"]
        if r["top"]:
            agg[k]["folders"].add(r["root"] + BS + r["top"])
    areas = [{"a": a, "sub": s, "files": v["files"], "size": v["size"], "folders": sorted(v["folders"])[:20]} for (a, s), v in agg.items()]
    timeline = Counter(time.strftime("%Y-%m", time.localtime(r["mtime"])) for r in user)
    moves, log_path = [], os.path.join(OUT, "movement_log.csv")
    if os.path.exists(log_path):
        with open(log_path, encoding="utf-8") as f:
            last = {m["id"]: m for m in csv.DictReader(f) if m["result"].startswith(("moved", "undone"))}
        moves = [m for m in last.values() if m["result"].startswith("moved")]  # undone moves are not shown
    data = {"scannedAt": meta["scanned_at_unix"], "scannedAtText": ts, "roots": meta["roots"], "totals": {
                "files": len(rows), "userFiles": len(user), "devFiles": len(rows) - len(user), "folders": len(fol), "bytes": total,
                "cloud": sum(r["cloud_only"] for r in rows), "sensitive": sum(r["sensitive"] for r in rows), "empty": len(empty),
                "generic": len(generic), "protected": sum(f["protected"] for f in fol.values()), "errors": meta["error_count"],
                "dupGroups": len(dups), "dupExtra": sum(g["copies"] - 1 for g in dups), "dupBytes": sum(g["wasted"] for g in dups),
                "hashed": hashed, "proposals": len(proposals), "newFolders": dict(new_folders), "unclassified": sum(r["conf"] == "low" for r in user),
                "loose": sum(r["status"] == "loose" for r in user)},
            "score": score, "scoreParts": [[n, w, round(v, 4)] for n, w, v in parts],
            "byType": {c: [cat[c], catsz[c]] for c in cat}, "areas": areas, "timeline": sorted(timeline.items()),
            "folders": keep, "files": files, "dups": dups[:400], "versions": name_groups[:60], "splitTopics": split_topics,
            "emptyFolders": [f["path"] for f in empty[:200]], "genericFolders": [f["path"] for f in generic], "pending": pending,
            "moves": moves}
    with open(os.path.join(OUT, "universe_data.json"), "w", encoding="utf-8") as f:
        json.dump(data, f, separators=(",", ":"))
    print(f"score={score} folders_kept={len(keep)} files_kept={len(files)} dups={len(dups)} proposals={len(proposals)} hashed={hashed} ({human(hashed_bytes)}) errs={hash_err}")


if __name__ == "__main__":
    main()
