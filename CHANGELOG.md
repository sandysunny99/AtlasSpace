# Changelog

## Unreleased — Phase 4 (part 1): storage and duplicates
- `atlasspace/index.py`: SQLite index (stdlib) per approved location; re-indexing keeps hashes of unchanged files (same size and mtime).
- Duplicates found in three stages: same size, same SHA-256 of the first 64 KiB, then same full SHA-256. Empty, online-only and sensitive-named files are never opened (closes the rest of AS-15).
- Insights panel (Ctrl+Shift+S, Ctrl+Shift+D, or the bars button): storage by subfolder and by kind, largest and oldest files; duplicate groups with a chosen copy to keep.
- Dedupe re-hashes the kept copy and every copy to remove just before recycling; if anything changed, nothing is recycled. Two-step confirmation in the UI; `confirm` required by the API.
- Big folders: list view draws only the rows on screen (fixed 32 px rows); keyboard, select-all and type-ahead reach rows that are not drawn. Folder listing cap raised from 20,000 to 50,000 items.
- Faster listing: one relative-path computation per folder instead of per entry (50k-item folder: 5.2 s to 2.2 s on the server); sorted view memoised per tab with a shared `Intl.Collator` (50k folder opens in about 2.4 s instead of 8 s in headless Chromium).
- Open in app: double-click, Enter, the inspector or the context menu opens documents and media in their Windows app after a confirmation (once per type per tab, if you tick it). The server refuses every other type, links and online-only files.
- Live spatial view: the explorer's "Spatial view" builds the 3D landscape and reports from the approved locations (scanner and analyzer run in-process, output only in the state folder, protected folders and links skipped) and opens `index.html?live=1`. "Show in explorer" in the 3D view selects that folder or file in the explorer (path handed over in sessionStorage, checked again by the server).
- ADR-008: keep the in-house three.js graph; 3d-force-graph would add at least 13 packages and need three.js r179+.
- 14 new tests (61 total); screenshots `docs/images/explorer-storage.png`, `explorer-duplicates.png`.

## Phase 3: explorer and premium UI
- Licence: Apache-2.0 (`LICENSE`, `NOTICE`), approved by the owner.
- `atlasspace/server.py`: local server on 127.0.0.1 with launch-link session, Host, Origin and CSRF checks, strict CSP, JSON API.
- `atlasspace/fs.py`: approved roots, link/junction and traversal refusal, protected folders, chunked copy with progress and cancel, checked rename and move, Recycle Bin (Windows), Skip/Keep both conflicts, journal with undo, favorites.
- `app/explorer.*`: tabs, folder tree, list and grid, breadcrumbs, sorting and filters, multi-select, inspector with previews and folder size, command palette, context menus, keyboard shortcuts, drag and drop, resizable panels, activity panel, narrow-screen layout, reduced motion.
- Sensitive-name rule no longer flags ordinary names such as README or syntax (AS-16).
- 32 new tests (46 total); screenshots in `docs/images/explorer-*.png`.
- Docs: ARCHITECTURE (with desktop ADR-007), UI_UX_DESIGN_SYSTEM, licence review, roadmap, test report, known limitations.

## Unreleased — Phase 2 stabilization (branch `claude/atlasspace-v2-spatial-intelligence`)
- Mover resolves links and junctions before the authorized-root check (AS-06), and `--undo` reverses logged moves (AS-07).
- Duplicate hashing runs on 8 threads: 10k-file analyze 163 s → 10 s (AS-15).
- three.js r170 bundled in `app/vendor/` (npm sha512 checked) and a Content-Security-Policy (AS-04, AS-05).
- Hostile-file-name browser test; fixed a frame-loop crash after WebGL context loss.
- argparse with clear errors, files closed with `with`, `pending_manifest.csv` (AS-08..10).
- CI: tests, ruff, gitleaks (AS-13).

## Unreleased — Phase 1 audit (branch `claude/atlasspace-v2-spatial-intelligence`)
- Audit with finding IDs AS-01…AS-15; AS-06 (junction escape in the mover) reproduced.
- Licence review from licence files, third-party notices, dependency list, CycloneDX SBOM.
- Benchmark script and first measurements (1k, 10k files).
- Research matrix expanded; feature gap analysis; Phase 2 plan.

## v0.1.0-baseline — 2026-12-11
- First public baseline from the private prototype ("ATLAS" 1.0 → 4.3, Dec 2026).
- Renamed to AtlasSpace (title and brand).
- `apply_moves.py` reads authorized roots from `scan_meta.json` instead of hardcoded personal paths.
- Removed an employer name from the classification rules.
- Added an end-to-end test on a synthetic folder tree.
- Excluded a one-off curation script that held personal file names, and all scan output.
