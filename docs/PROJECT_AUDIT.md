# Project audit (v0.1)

Scope: every file in this repository, read in full. Line counts: scanner 653, app 1,172, tests 116.

## Architecture
See [ARCHITECTURE_CURRENT.md](ARCHITECTURE_CURRENT.md). Batch Python pipeline, file-based hand-off, static single-file app. No server, database, IPC or desktop runtime.

## Findings

| # | Severity | Area | Location | Finding | Impact | Fix / status | Check |
|---|---|---|---|---|---|---|---|
| 1 | High | Privacy | `scanner/apply_moves.py` (original) | Authorized roots were hardcoded personal paths | Leaks a username; tool unusable for anyone else | **Fixed**: roots read from `scan_meta.json` | test 6 |
| 2 | High | Privacy | `curate_batch2.py` | Hardcoded personal file names and paths | Personal data in a public repo | **Excluded** from repo | Publish scan |
| 3 | Medium | Privacy | `analyze_universe.py` rules | Employer name in a rule | Personal detail | **Fixed** | – |
| 4 | Medium | Supply chain | `app/index.html` | three.js loaded by dynamic `import()` from jsDelivr with no integrity check | A compromised CDN could run code in the page (which holds your file index) | Open: vendor the pinned file or use an import map with SRI | Roadmap M1 |
| 5 | Medium | Privacy | scan output | Output holds real paths and names | Accidental commit would publish them | `.gitignore` covers output and `app/data.json` | Publish scan |
| 6 | Medium | Reliability | `apply_moves.py` | No undo command; recovery is manual from the log | Slow recovery | Open | Roadmap M1 |
| 7 | Low | Robustness | all scripts | `sys.argv` used without validation | Unfriendly errors | Open: `argparse` | – |
| 8 | Low | Quality | `analyze_universe.py` | Several `open()` calls without `with` | File handles held until GC | Open | – |
| 9 | Low | Quality | `analyze_universe.py` | Reads optional `batch2_manifest.csv` (prototype name) | Confusing | Open: rename to `pending_manifest.csv` | – |
| 10 | Low | Maintainability | `app/index.html` | 160 KB single file, many responsibilities | Hard to test in parts | Open: split when moving to a build step | Roadmap M1 |
| 11 | Low | Compatibility | `scan_universe.py` | `DirEntry.is_junction()` needs Python 3.12+ | Crash on older Python | Documented | – |
| 12 | Info | Security | `app/index.html` | 49 `innerHTML` writes; data strings pass through `esc()` (172 uses) | XSS via crafted file names is mitigated, not proven | Open: audit each sink, add a test with a hostile name | Roadmap M1 |
| 13 | Info | Testing | – | No lint or type checking configured | – | Add ruff | Roadmap M1 |

## Security properties confirmed in code
- Scanner: `follow_symlinks=False`; symlinks and junctions skipped; cloud-only (recall) attributes skipped for hashing.
- Mover: refuses missing, changed, outside-root, cross-drive and existing-destination cases; never overwrites (`os.rename` on Windows fails if target exists, and existence is pre-checked); re-checks size and mtime after the move.
- No shell execution, no `eval`, no network calls in Python.
- App: no file writes; Copilot is rule-based, no model calls.

## Not audited
Behaviour on macOS/Linux; very long paths (>260 chars) and locked files on real disks beyond the private run.
