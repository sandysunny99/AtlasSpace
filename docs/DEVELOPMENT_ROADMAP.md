# Development roadmap

Not started. Each milestone needs the owner's go-ahead.

| Milestone | Tasks | Acceptance criteria | Priority |
|---|---|---|---|
| M0 Baseline | Recover, audit, clean, publish | This repository; tests pass | Done |
| M1 Foundation | `argparse` + validation; `with` for files; undo command from the log; refuse link destinations; vendor three.js; ruff + CI (tests, gitleaks); hostile-filename XSS test; rename `batch2_manifest` | CI green; undo restores a moved test file; hostile names render as text | High |
| M2 Storage & search | SQLite index; incremental scan; FTS5 search; large/old file reports | 100k-file synthetic tree indexed; rescan touches only changed folders; search < 200 ms (measured) | High |
| M3 Spatial experience | Desktop shell (ADR-001); React split of the app; semantic zoom; synced 2D/3D | 10k files interactive; frame time measured and reported | Medium |
| M4 AI intelligence | Local model classification; document text (Docling); embeddings; explainable search | Accuracy measured on a labelled sample; works with model off | Medium |
| M5 Agentic automation | Supervisor + workers; policy engine; approvals; activity panel | No file change without approval in tests; prompt-injection tests pass | Medium |
| M6 Beta | Installer, checksums, signing plan, SBOM, release notes | Installs on clean Windows VM; tests pass on release build | Low |

Risks: Rust rewrite cost (M3); model accuracy on personal data (M4); 3D performance above 100k files.
