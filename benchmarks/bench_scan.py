"""Time scan + analyze on synthetic trees. Writes only to a temp folder.

Usage: python -I benchmarks/bench_scan.py 1000 10000 100000
Prints one row per size: files, build s, scan s, analyze s, peak RSS of each step (MiB, Windows only).
"""
import os, random, subprocess, sys, tempfile, time

HERE = os.path.dirname(os.path.abspath(__file__))
SCANNER = os.path.join(HERE, "..", "scanner")
EXTS = ["pdf", "docx", "jpg", "png", "py", "txt", "zip", "mp4", "xlsx", "md"]
WORDS = ["project", "notes", "resume", "photo", "report", "backup", "course", "invoice", "model", "data"]


def build(root, n, rng):
    dirs = [root]
    for i in range(max(1, n // 40)):  # about 40 files per folder, nested up to 5 deep
        parent = rng.choice(dirs[-200:])
        if parent.count(os.sep) - root.count(os.sep) >= 5:
            parent = root
        d = os.path.join(parent, f"{rng.choice(WORDS)} {i}")
        os.makedirs(d)
        dirs.append(d)
    for i in range(n):
        size = rng.choice([0, 10, 100, 1000, 4000])
        data = (b"dup" * 2000)[:size] if i % 50 == 0 else rng.randbytes(size)  # 2% share content
        with open(os.path.join(rng.choice(dirs), f"{rng.choice(WORDS)}_{i}.{rng.choice(EXTS)}"), "wb") as f:
            f.write(data)


def timed(*args):
    t = time.perf_counter()
    p = subprocess.Popen([sys.executable, "-I", *args], stdout=subprocess.DEVNULL, stderr=subprocess.PIPE)
    peak = 0
    if os.name == "nt":
        import ctypes, ctypes.wintypes as w
        class PMC(ctypes.Structure):
            _fields_ = [("cb", w.DWORD), ("PageFaultCount", w.DWORD), ("PeakWorkingSetSize", ctypes.c_size_t)] + \
                       [(f"f{i}", ctypes.c_size_t) for i in range(7)]
        h = ctypes.windll.kernel32.OpenProcess(0x1000 | 0x0010, False, p.pid)
        m = PMC(); m.cb = ctypes.sizeof(m)
        while p.poll() is None:
            if ctypes.windll.psapi.GetProcessMemoryInfo(h, ctypes.byref(m), m.cb):
                peak = max(peak, m.PeakWorkingSetSize)
            time.sleep(0.05)
    err = p.communicate()[1]
    if p.returncode:
        raise SystemExit(err.decode(errors="replace"))
    return time.perf_counter() - t, peak / 2**20


if __name__ == "__main__":
    print("files | build s | scan s | scan MiB | analyze s | analyze MiB")
    for n in map(int, sys.argv[1:] or ["1000"]):
        with tempfile.TemporaryDirectory() as t:
            root, out = os.path.join(t, "root"), os.path.join(t, "out")
            os.makedirs(root)
            t0 = time.perf_counter(); build(root, n, random.Random(n)); b = time.perf_counter() - t0
            s, sm = timed(os.path.join(SCANNER, "scan_universe.py"), out, root)
            a, am = timed(os.path.join(SCANNER, "analyze_universe.py"), out)
            print(f"{n} | {b:.1f} | {s:.2f} | {sm:.0f} | {a:.2f} | {am:.0f}", flush=True)
