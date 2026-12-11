# Repository audit

Audited: every tracked file at `main` (baseline `621a3b2`), read in full. Scanner 653 lines, app 1,172 lines, tests 116 lines.

## Module decisions

| Module | Decision | Why |
|---|---|---|
| `scanner/scan_universe.py` | KEEP | Correct, read-only, link-safe, tested. Port to Rust only if ADR-001 is approved |
| `scanner/analyze_universe.py` | REFACTOR | Works, but one 455-line script mixes classification, hashing, reports and app data |
| `scanner/apply_moves.py` | KEEP + extend | Tested; needs undo and a link-destination check (AS-06) |
| `app/index.html` | REFACTOR (split) | Works and verified, but 160 KB in one file |
| CSV/JSON hand-off | REPLACE with SQLite | No incremental scans or fast search possible |
| Undo command | BUILD | Log exists, command does not |
| CI, lint | BUILD | None exist |
| Desktop shell | BUILD (after approval) | Not a desktop app today |

## Findings

| ID | Sev | Location | Root cause | Reproduce | Impact | Fix | Test | Status |
|---|---|---|---|---|---|---|---|---|
| AS-01 | High | `scanner/apply_moves.py:11` (pre-baseline) | Allowed roots were hardcoded personal paths | Read original file | Personal data; unusable for others | Roots from `scan_meta.json` | `test_6` | **Fixed** in baseline |
| AS-02 | High | `curate_batch2.py` (not in repo) | One-off script with personal file names | – | Personal data leak | Excluded | Pre-push scan | **Fixed** |
| AS-03 | Medium | `scanner/analyze_universe.py` rules (pre-baseline) | Employer name in a rule | – | Personal detail | Removed | – | **Fixed** |
| AS-04 | Medium | `app/index.html:401,413` | three.js loaded with dynamic `import()` from jsDelivr, no integrity check | Block jsDelivr: 3D fails | Supply chain; 3D needs internet | Vendor `three.module.min.js` r170 (MIT) next to the app | App loads with network off | Fixed (Phase 2): bundled `app/vendor/three.module.min.js`, npm sha512 verified |
| AS-05 | Medium | `app/index.html` | No Content-Security-Policy | View source | Weaker XSS defence | CSP meta allowing self only | No CSP errors in console | Fixed (Phase 2): CSP meta, self only |
| AS-06 | Medium | `scanner/apply_moves.py:14-16,61` | `inside_roots` checks the path string (`abspath`), not the resolved path (`realpath`) | See "AS-06 reproduction" below | A move can land outside the authorized roots through a junction | Resolve with `realpath`; refuse link/junction destinations | Junction test (Windows) | Fixed (Phase 2): realpath checks + re-check after mkdir; `tests/test_moves.py` |
| AS-07 | Medium | `scanner/apply_moves.py` | No undo command | – | Manual recovery | `undo_moves.py` driven by the log, same checks reversed | Move then undo restores path and bytes | Fixed (Phase 2): `apply_moves.py --undo`; tested |
| AS-08 | Low | `scan_universe.py:106`, `analyze_universe.py:12`, `apply_moves.py:20-23` | `sys.argv` without validation | Run with no args | Traceback instead of usage | `argparse` | CLI test | Fixed (Phase 2): argparse; `tests/test_cli.py` |
| AS-09 | Low | `analyze_universe.py:56,57,59,107,420,449` | `open()` without `with` | `-W error::ResourceWarning` | Handles held until GC | Use `with` | Tests with warnings as errors | Fixed (Phase 2): `with` blocks; tests run with `-W error` |
| AS-10 | Low | `analyze_universe.py:417` | Prototype file name `batch2_manifest.csv` | – | Confusing | Rename to `pending_manifest.csv` (read both for one release) | – | Fixed (Phase 2): `pending_manifest.csv` (old name still read) |
| AS-11 | Low | `scan_universe.py:70` | `DirEntry.is_junction()` needs Python 3.12 | Run on 3.11 | Crash | Documented requirement | – | Documented |
| AS-12 | Info | `app/index.html` (49 `innerHTML` sinks) | HTML built from data; `esc()` used 172 times | Name a file `<img src=x onerror=alert(1)>.txt`, scan, open app | XSS if any sink misses `esc()` | Audit each sink; hostile-name fixture | Playwright test | Tested (Phase 2): `tests/test_app_hostile_names.py`, no script runs in 15 views |
| AS-13 | Info | – | No lint, type check or CI | – | Regressions unnoticed | ruff + GitHub Actions (tests, gitleaks) | CI green | Fixed (Phase 2): `.github/workflows/ci.yml` (ruff, tests, gitleaks) |
| AS-14 | Info | `app/index.html` | 3D canvas not tested for accessibility | – | Screen-reader users get little from 3D | 2D views are the accessible path; keyboard and label tests | Playwright a11y check | Open |
| AS-15 | Medium | `scanner/analyze_universe.py:143-160` | Duplicate candidates grouped by size only and hashed one by one; each first open costs ~16 ms under antivirus | `benchmarks/bench_scan.py 10000` | 10k files took 163 s | Hash on threads; later, partial hash of the first 64 KiB | Same duplicate groups; benchmark | Mitigated (Phase 2): 8-thread hashing, 10k 163 s → 10 s, 100k 134 s; partial hashing still open |
| AS-16 | Low | `scanner/scan_universe.py` `is_sensitive` | Sensitive words matched as substrings, so "ead" hit "README" and "tax" hit "syntax" | Name a file README.md | Previews wrongly hidden, names wrongly redacted | Words of 4 letters or fewer must stand alone (plural allowed) | `tests/test_sensitive.py` | Fixed (Phase 3) |

## Confirmed safe behaviour
- Scanner: metadata only, `follow_symlinks=False`, symlinks and junctions skipped, OneDrive recall attributes respected.
- Mover: approved IDs only; refuses missing, changed, outside-root (by path string), cross-drive and existing-destination moves; re-checks size and mtime; logs every attempt.
- No delete, no shell execution, no `eval`, no network in Python. App Copilot is rule-based (no model).

## Hardcoded or mock data
None in the code paths. Tests and screenshots use synthetic trees, labelled as such.

## AS-06 reproduction (2026-12-11, temp folder only)
1. Temp tree: `root/src/a.txt`, `outside/`, and `root/link` = directory junction to `outside` (`mklink /J`).
2. Manifest moves `a.txt` from `root/src` to `root/link`; scan_meta roots = `[root]`.
3. `apply_moves.py` printed `moved`, and `a.txt` appeared in `outside/`.

The 105 moves made on the owner's real folders before this audit were re-checked: none of their destinations sits under a symlink or junction.
