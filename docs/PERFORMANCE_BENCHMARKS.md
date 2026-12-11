# Performance benchmarks

Measured 2026-12-11 on the owner's Windows 11 laptop (Python 3.12.10, Microsoft Defender real-time protection on). Synthetic trees from `benchmarks/bench_scan.py` (about 40 files per folder, 5 file sizes from 0 to 4 KB, 2% identical content). Single run each; no warm-up.

| Files | Scan (s) | Scan peak RAM (MiB) | Analyze (s) | Analyze peak RAM (MiB) |
|---|---|---|---|---|
| 1,000 (Phase 1) | 0.53 | 14 | 17.67 | 21 |
| 10,000 (Phase 1) | 0.94 | 20 | 163.49 | 41 |
| 1,000 (Phase 2) | 0.53 | 14 | 2.57 | 26 |
| 10,000 (Phase 2) | 0.85 | 21 | 10.14 | 50 |
| 100,000 (Phase 2) | 6.02 | 82 | 134.40 | 263 |

Phase 2 hashes duplicate candidates on 8 threads, so the per-file open cost overlaps. Duplicate groups are unchanged (`tests/test_pipeline.py`). Single runs, not averaged.

Reference point from the private prototype (real folders, not reproducible here): 487,353 files scanned in 150.6 s.

## What the numbers say
- **Scan is fast** (metadata only): about 0.1 ms per file at 10k.
- **Analyze is slow on this data set, and the cause is file opening, not the algorithm.** A profile of the 1,000-file run: 13.4 s of 14.1 s is inside `sha256()`, and 11.8 s of that is `open()` itself (16 ms per call). Re-opening the same files takes 1.5 ms each, which points to antivirus on-access scanning of newly created files (Defender real-time protection is on). Reading the bytes took 1.5 s in total.
- The synthetic set exaggerates hashing: with only 5 distinct sizes, 724 of 1,000 files become same-size duplicate candidates. Real folders have far more distinct sizes.
- 100,000 files: analyze took 134 s and 263 MiB after the Phase 2 change. Before it, the measured rate projected about 27 minutes.

## Finding AS-15 (performance), mitigated in Phase 2
Duplicate candidates are grouped by size only, so every file sharing a size with another is opened and hashed in full. Zero-byte, cloud-only, sensitive and dependency files are already skipped (`analyze_universe.py:145`). Fix plan: group by (size, extension), hash the first 64 KiB first and fully hash only partial-hash matches (the approach used by common duplicate finders; verify against Czkawka's MIT `czkawka_core` before borrowing ideas). Then re-run this table.

## Not measured yet
App start-up, search latency, frame rate, GPU use, index size, AI latency. The app needs a real data set and a visible window for honest frame-time numbers.


## Explorer: very large folder (2026-12-11, Phase 4)
Windows 11 laptop, headless Chromium (Playwright 1.58.0), one synthetic folder of 50,000 empty files. Script: listing timed with `fetch`, opening timed from double-click to first drawn row, scrolling timed over 120 animation frames at 13,000 px per frame (a hard fling).

| Measure | Before | After |
|---|---|---|
| `/api/list` for 50,000 items (12.3 MB JSON) | 5.17 s | 2.24–2.69 s |
| Double-click to first rows | 8.15 s | 2.39 s |
| Rows in the page while scrolling | all 50,000 (after "Show all") | 44 |
| Frame time while flinging (median / p95) | not measured | 16.7–27 ms / 24–31 ms (varied between runs) |

Headless timing is indicative only; a visible window was not measured.
