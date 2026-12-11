# Development roadmap

Revised with the owner on 2026-12-11. Principle: stabilise the explorer first, add intelligence second, migrate to a desktop app third.

| Phase | Goal | Status |
|---|---|---|
| 0–1 | Baseline, audit, research, plan | Done (PR 1) |
| 2 | Core stabilisation: mover junction fix, undo, hashing speed, CSP, CI | Done (PR 2) |
| 3 | **Full explorer and premium UI** on the Python backend, real file system, charcoal-orange design | Done on branch `claude/atlasspace-v2-spatial-intelligence`, awaiting review |
| 4 | Storage and spatial intelligence | In progress: index, storage, duplicates (tasks 1–4) and virtual scrolling (task 7, list view) done |
| 5 | Local AI intelligence | Planned |
| 6 | Agentic AtlasSpace | Planned |
| 7 | Desktop migration (Tauri + Python sidecar, ADR-007) | Planned |
| 8 | Security and beta release | Planned |

## Phase 4 — Storage and spatial intelligence (proposed)
| # | Task | Acceptance |
|---|---|---|
| 1 | SQLite index (stdlib `sqlite3`) fed by the scanner, incremental by mtime | Re-scan of an unchanged 100k tree is much faster than a full scan (measured) |
| 2 | Storage view in the explorer: treemap of the current folder, largest files, old files | Numbers match `dir_size` on test trees |
| 3 | Duplicates in the explorer: groups, keep-one suggestions, recycle with confirmation | Never recycles the last copy (test) |
| 4 | Partial hashing (first 64 KiB) before full hashes (AS-15 remainder) | Same groups as today; benchmark |
| 5 | Spatial view reads live index instead of a copied `data.json`; selecting in 3D selects in the explorer | Round-trip test |
| 6 | Relationship graph prototype; evaluate 3d-force-graph (MIT) against the current three.js code before adding it | Written comparison, no dependency unless it wins |
| 7 | Virtual scrolling for folders over 2,000 items; file-system watching for open folders | 50k-item folder stays responsive (measured) |
| 8 | Open-with hand-off to Windows, designed so no file is ever executed by AtlasSpace itself | Threat model entry and tests |

## Later phases
| Phase | Key items | Decisions before starting |
|---|---|---|
| 5 AI | FTS5 content search, local embeddings, sqlite-vec, classification and tagging proposals, summaries, OCR | Model choice and licences; resource limits |
| 6 Agents | Atlas Supervisor coordinating specialist services; proposals only, through `fs.plan` and user approval | Framework or plain Python |
| 7 Desktop | Tauri shell, Python sidecar, IPC instead of the HTTP port, code signing | Sidecar packaging (PyInstaller or embeddable Python) |
| 8 Beta | Regression and performance suite on real-size trees, installer, SBOM per release | Release channel |

## Experiments (not scheduled)
- **Galaxy mode** (deferred, not removed): drives as clusters, folders as systems. Build only if a prototype beats the landscape and graph views in a usability check.
- Directory clusters, semantic connections, spatial workspaces.
