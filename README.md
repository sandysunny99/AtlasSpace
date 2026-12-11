# AtlasSpace

**Intelligent Spatial File Management.** *Your digital universe, intelligently organized.*

AtlasSpace scans folders you choose, read-only, and shows them as an interactive 3D landscape, a knowledge network and a set of storage, duplicate and organization reports. It can propose a tidier folder structure, and it moves files only after you approve each move by ID.

> **Status: v0.1 baseline (prototype).** It is a set of Python scripts plus a single-file web app. It is not yet a packaged desktop application. See [Known limitations](docs/KNOWN_LIMITATIONS.md).

![3D landscape (synthetic demo data)](docs/images/landscape.png)

## Why

Years of Downloads, Desktop and cloud-synced folders turn into a pile nobody wants to sort by hand. Existing disk tools show *size*; AtlasSpace also shows *meaning* (topics, projects, duplicates) and proposes safe, reversible moves.

## What works today (verified)

| Feature | Status | Evidence |
|---|---|---|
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

Desktop packaging, incremental indexing, full-text and semantic search, local AI classification, near-duplicate images, agentic automation with approval. See the [roadmap](docs/DEVELOPMENT_ROADMAP.md).

## Architecture (current)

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

Details: [docs/ARCHITECTURE_CURRENT.md](docs/ARCHITECTURE_CURRENT.md).

## Tech stack

Python 3.12+ standard library only (scanner). Vanilla HTML/CSS/JS in one file (app), three.js r170 bundled in `app/vendor/`. No build step, no server, no database.

## Quick start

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
```

## Security and privacy

- Local only. The scanner makes no network calls; the app loads only files from its own folder (enforced by a Content-Security-Policy).
- Scan output contains your real paths and file names. It is git-ignored; never publish it.
- No delete operation exists. Moves never overwrite, stay on the same drive and inside the scanned roots, and are logged.

See [SECURITY.md](SECURITY.md) and the [threat model](docs/SECURITY_THREAT_MODEL.md).

## Documentation

| Doc | Contents |
|---|---|
| [PROJECT_DISCOVERY](docs/PROJECT_DISCOVERY.md) | What existed and what was kept |
| [REPOSITORY_AUDIT](docs/REPOSITORY_AUDIT.md) | Code, quality and security findings |
| [FEATURE_INVENTORY](docs/FEATURE_INVENTORY.md) | Every feature and its verified status |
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

Not chosen yet (Apache-2.0 recommended, see [LICENSE_REVIEW](docs/LICENSE_REVIEW.md)). Until a license is added, all rights are reserved by the author. Third-party notices: [THIRD_PARTY_NOTICES.md](THIRD_PARTY_NOTICES.md).
