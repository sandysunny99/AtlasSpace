# AtlasSpace

**Intelligent Spatial File Management.** *Your digital universe, intelligently organized.*

AtlasSpace is a local file manager with a spatial view. The explorer browses the folders you approve, with tabs, a folder tree, list and grid views, previews, search, copy, move, rename, Recycle Bin, conflict handling, progress, cancel and undo. A read-only scanner adds a 3D landscape, a knowledge network and storage, duplicate and organization reports.

> **Status: Phase 3 (pre-release).** A Python local server plus a browser UI, not yet a packaged desktop app. See [Known limitations](docs/KNOWN_LIMITATIONS.md).

![Explorer (synthetic folders)](docs/images/explorer-list.png)

| Grid and image preview | Conflict handling | Folder size |
|---|---|---|
| ![Grid](docs/images/explorer-grid.png) | ![Conflict](docs/images/explorer-conflict.png) | ![Measure](docs/images/explorer-measure.png) |

## Why

Years of Downloads, Desktop and cloud-synced folders turn into a pile nobody wants to sort by hand. Existing disk tools show *size*; AtlasSpace also shows *meaning* (topics, projects, duplicates) and proposes safe, reversible moves.

## What works today (verified)

| Feature | Status | Evidence |
|---|---|---|
| Explorer: tabs, tree, list and grid, breadcrumbs, sorting, filters, multi-select, favorites, recent, command palette, context menus, shortcuts, drag and drop, resizable panels | Verified on synthetic folders | `tests/test_explorer_ui.py` (headless Chromium) |
| Copy, move, rename, new folder, Recycle Bin (confirmation), never overwrites (Skip or Keep both), progress, cancel, undo | Verified | `tests/test_server.py` |
| Storage and duplicates: index per location, space by folder and kind, largest and oldest files, duplicate groups, re-checked removal to the Recycle Bin | Verified on synthetic folders | `tests/test_index.py`, `test_explorer_ui.py` |
| Local server security: loopback only, session cookie, Host check, Origin and CSRF checks, approved folders only, links and junctions never followed, traversal refused | Verified | `tests/test_server.py` Security |
| Read-only metadata scan (no file contents, symlinks and junctions not followed, OneDrive cloud-only files not downloaded) | Verified | `tests/test_pipeline.py` checks every file's bytes and mtime are unchanged |
| Exact duplicate detection (SHA-256 of same-size candidates) | Verified | test 3 |
| Sensitive-name detection and redaction in the app | Verified | test 4 |
| Empty and generically named folder detection | Verified | test 5 |
| Rule-based topic classification and proposed moves | Implemented | Rules are filename/folder-name regexes, not content |
| Approved-only, non-overwriting moves with a reversible log | Verified | test 6 (outside-root, changed, missing, existing and unapproved cases all refused) |
| Moves refuse junction/symlink escapes; `--undo` reverses logged moves | Verified | `tests/test_moves.py` |
| Hostile file names render as text in every view | Verified | `tests/test_app_hostile_names.py` (needs Playwright; skipped otherwise) |
| Web app: 3D landscape, layers, storage top view, 3D knowledge network, 2D topology/radial fallbacks, file explorer, search, duplicate and storage reports, built-in self-test | Verified on synthetic data | In-app self-test 16/16, no console errors (headless Chromium) |

## Planned (not built)

Storage and duplicate views inside the explorer, incremental index, content and semantic search, local AI proposals, agents with approval, Tauri desktop app. See the [roadmap](docs/DEVELOPMENT_ROADMAP.md).

## Architecture

```mermaid
flowchart LR
  A[Folders you choose] -->|os.scandir, metadata only| B[scan_universe.py]
  B --> C[(file_index.csv\nfolder_index.json)]
  C --> D[analyze_universe.py\nclassify, hash duplicates, propose moves]
  D --> E[(universe_data.json\nREPORT.md, manifests)]
  E -->|copy as app/data.json| F[app/index.html\nthree.js WebGL + SVG]
  D --> G[proposed manifest]
  G -->|you approve IDs| H[apply_moves.py]
  H --> I[(movement_log.csv\nfrom/to for undo)]
```

The explorer: `app/explorer.*` → `atlasspace/server.py` (security gate, JSON API) → `atlasspace/fs.py` (policy, operations, jobs, journal). Details and the desktop decision record: [docs/ARCHITECTURE.md](docs/ARCHITECTURE.md).

## Tech stack

Python 3.12+ standard library only (scanner and local server). Vanilla HTML/CSS/JS, no framework and no build step; three.js r170 bundled for the spatial view. Tests: `unittest`, plus Playwright for browser tests.

## Quick start: explorer

```powershell
python -I atlasspace/server.py --root "C:\Users\me\Documents" --root "C:\Users\me\Downloads" --open
```
It prints a one-time launch link (and opens it with `--open`). Only the folders given with `--root` are visible. Favorites and the undo history live in `~/.atlasspace`.

## Quick start: scan and spatial snapshot

```powershell
# 1. Scan (read-only). Keep the output folder outside the scanned roots (if inside, it is skipped).
python -I scanner/scan_universe.py out "C:\Users\me\Downloads" "C:\Users\me\Documents"
# 2. Analyze: classify, hash duplicates, write reports and app data
python -I scanner/analyze_universe.py out
# 3. View
copy out\universe_data.json app\data.json
python -I -m http.server 8000 --bind 127.0.0.1 --directory app
# open http://127.0.0.1:8000
```

Moving files is a separate, explicit step: see [Build and setup](docs/BUILD_AND_SETUP.md).

## Tests

```powershell
python -I -W error -m unittest discover -s tests -v
# optional: include the Recycle Bin test (sends one tiny temp file to the Recycle Bin)
$env:ATLASSPACE_TEST_TRASH = "1"; python -I -m unittest discover -s tests -v
```

## Security and privacy

- Local only. The server listens on 127.0.0.1, checks the Host header, and needs the session from its launch link; writes also need a CSRF token. Pages load only their own files (Content-Security-Policy).
- Only folders you pass with `--root` are reachable. Links and junctions are never followed; Windows, Program Files, credential folders (`.ssh`, `AppData`, ...) are refused.
- Nothing is overwritten. Delete means the Windows Recycle Bin, after a confirmation. Moves and renames can be undone.
- Scan output contains your real paths and file names. It is git-ignored; never publish it.

See [SECURITY.md](SECURITY.md) and the [threat model](docs/SECURITY_THREAT_MODEL.md).

## Documentation

| Doc | Contents |
|---|---|
| [PROJECT_DISCOVERY](docs/PROJECT_DISCOVERY.md) | What existed and what was kept |
| [REPOSITORY_AUDIT](docs/REPOSITORY_AUDIT.md) | Code, quality and security findings |
| [FEATURE_INVENTORY](docs/FEATURE_INVENTORY.md) | Every feature and its verified status |
| [ARCHITECTURE](docs/ARCHITECTURE.md) | Layers, security model, desktop ADR-007, AI interfaces |
| [UI_UX_DESIGN_SYSTEM](docs/UI_UX_DESIGN_SYSTEM.md) | Tokens, motion, keyboard, accessibility |
| [FEATURE_GAP_ANALYSIS](docs/FEATURE_GAP_ANALYSIS.md) | Brief vs today, by phase |
| [PERFORMANCE_BENCHMARKS](docs/PERFORMANCE_BENCHMARKS.md) | Measured scan and analyze times |
| [LICENSE_REVIEW](docs/LICENSE_REVIEW.md) / [DEPENDENCY_LICENSES](docs/DEPENDENCY_LICENSES.md) / [THIRD_PARTY_NOTICES](THIRD_PARTY_NOTICES.md) / [SBOM](docs/sbom.cdx.json) | Licences and notices |
| [ARCHITECTURE_CURRENT](docs/ARCHITECTURE_CURRENT.md) / [TARGET](docs/ARCHITECTURE_TARGET.md) | Now vs proposed |
| [TECHNOLOGY_SELECTION](docs/TECHNOLOGY_SELECTION.md) | Stack options and ADRs |
| [OPEN_SOURCE_RESEARCH](docs/OPEN_SOURCE_RESEARCH.md) | Related projects with checked licences |
| [AGENTIC_ARCHITECTURE](docs/AGENTIC_ARCHITECTURE.md) | Supervisor and workers design |
| [UI_UX_AUDIT](docs/UI_UX_AUDIT.md) / [REDESIGN](docs/UI_UX_REDESIGN.md) | Current UI and direction |
| [SECURITY_THREAT_MODEL](docs/SECURITY_THREAT_MODEL.md) | Threats and safeguards |
| [TEST_REPORT](docs/TEST_REPORT.md) | Commands run and results |
| [BUILD_AND_SETUP](docs/BUILD_AND_SETUP.md) | Setup and usage |
| [DEVELOPMENT_ROADMAP](docs/DEVELOPMENT_ROADMAP.md) | Milestones and acceptance criteria |
| [KNOWN_LIMITATIONS](docs/KNOWN_LIMITATIONS.md) | What it does not do |
| [PUBLISH_REPORT](docs/PUBLISH_REPORT.md) | How this baseline was published |

## License

Apache License 2.0. See [LICENSE](LICENSE) and [NOTICE](NOTICE). Third-party notices: [THIRD_PARTY_NOTICES.md](THIRD_PARTY_NOTICES.md); review: [LICENSE_REVIEW](docs/LICENSE_REVIEW.md).
