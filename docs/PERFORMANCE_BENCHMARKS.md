# Performance benchmarks

Measured 2026-12-11 on the owner's Windows 11 laptop (Python 3.12.10, Microsoft Defender real-time protection on). Synthetic trees from `benchmarks/bench_scan.py` (about 40 files per folder, 5 file sizes from 0 to 4 KB, 2% identical content). Single run each; no warm-up.

| Files | Scan (s) | Scan peak RAM (MiB) | Analyze (s) | Analyze peak RAM (MiB) |
|---|---|---|---|---|
| 1,000 | 0.53 | 14 | 17.67 | 21 |
| 10,000 | 0.94 | 20 | 163.49 | 41 |
| 100,000 | not run | – | – | – |

Reference point from the private prototype (real folders, not reproducible here): 487,353 files scanned in 150.6 s.

## What the numbers say
- **Scan is fast** (metadata only): about 0.1 ms per file at 10k.
- **Analyze is slow on this data set, and the cause is file opening, not the algorithm.** A profile of the 1,000-file run: 13.4 s of 14.1 s is inside `sha256()`, and 11.8 s of that is `open()` itself (16 ms per call). Re-opening the same files takes 1.5 ms each, which points to antivirus on-access scanning of newly created files (Defender real-time protection is on). Reading the bytes took 1.5 s in total.
- The synthetic set exaggerates hashing: with only 5 distinct sizes, 724 of 1,000 files become same-size duplicate candidates. Real folders have far more distinct sizes.
- 100,000 files was not run: at the measured rate analyze would take about 27 minutes, dominated by the effect above. To be run once AS-15 is fixed.

## Finding AS-15 (performance)
Duplicate candidates are grouped by size only, so every file sharing a size with another is opened and hashed in full. Zero-byte, cloud-only, sensitive and dependency files are already skipped (`analyze_universe.py:145`). Fix plan: group by (size, extension), hash the first 64 KiB first and fully hash only partial-hash matches (the approach used by common duplicate finders; verify against Czkawka's MIT `czkawka_core` before borrowing ideas). Then re-run this table.

## Not measured yet
App start-up, search latency, frame rate, GPU use, index size, AI latency. The app needs a real data set and a visible window for honest frame-time numbers.
