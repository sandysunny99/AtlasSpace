# Development roadmap

Phases follow the owner's brief (Dec 11). Phase 0 and 1 are done on branch `claude/atlasspace-v2-spatial-intelligence`. **Phase 2 waits for the owner's OK.**

## Phase 2 — Core stabilization (proposed next)
Small, test-first changes to the existing Python + single-file app. No framework migration.

| # | Task | Finding | Acceptance test |
|---|---|---|---|
| 1 | Mover resolves real paths and refuses link/junction destinations | AS-06 | New junction test fails today, passes after |
| 2 | `undo_moves.py` from the log, with the same safety checks | AS-07 | Move then undo restores path and SHA-256 |
| 3 | Staged duplicate hashing (size+ext, 64 KiB partial, then full) | AS-15 | Same duplicate groups as today on the test tree; 10k benchmark re-run and reported |
| 4 | Vendor three.js r170 + CSP | AS-04, AS-05 | App works with network off; no CSP errors |
| 5 | Hostile file-name fixture | AS-12 | `<img onerror>` name renders as text in every view |
| 6 | `argparse`, `with` blocks, rename `batch2_manifest` | AS-08–10 | Tests run with `-W error` |
| 7 | GitHub Actions: tests, ruff, gitleaks | AS-13 | CI green on the PR |
| 8 | 100k-file benchmark | – | Numbers added to PERFORMANCE_BENCHMARKS |

Estimate: about one working session. Every change goes through a pull request.

## Later phases (outline)
| Phase | Goal | Key decision before starting |
|---|---|---|
| 3 UI and explorer | Design tokens, React split, full 2D explorer, desktop shell | ADR-001 (Tauri vs keep browser + Python) |
| 4 Spatial | LOD, lazy loading, file-age terrain, 100k interactive | Galaxy mode yes/no |
| 5 AI | Full-text (FTS5), local embeddings, explainable search | Which local model, if any |
| 6 Agents | Typed state machine, policy engine, approvals | – |
| 7 Security and performance | Regression suite, real-disk edge cases | – |
| 8 Beta | Windows installer, signing plan, release | Licence chosen |
