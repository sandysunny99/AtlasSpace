# Feature gap analysis

Brief feature → what exists in v0.1 → gap. "Exists" means verified in this repo's tests or self-test.

| Area | Brief asks for | Exists today | Gap | Phase |
|---|---|---|---|---|
| Explorer | Tree, list, grid views | Tree + list (read-only) | Grid view | 3 |
| Explorer | Rename, copy, move, drag-and-drop | Move via approved manifest only | Interactive operations through a validated gateway | 3 (needs desktop shell) |
| Explorer | Previews, properties | Properties | Previews | 3 |
| Explorer | Tabs, favourites, tags, smart folders, command palette, shortcuts | Search palette (Ctrl K), smart collections (virtual) | Tabs, favourites, user tags | 3 |
| Explorer | Operation history and undo | Movement log; history view | Undo command (AS-07) | 2 |
| Universe | City mode | 3D Landscape (platforms + blocks) is this idea | Height = size option exists (metric height) | done / polish |
| Universe | Relationship graph | 3D Knowledge Network with typed, real relations | Semantic (AI-inferred) edges, kept visually separate | 5 |
| Universe | Storage terrain | Storage top view, treemap, sunburst | File-age layer | 4 |
| Universe | **Galaxy mode (drives as galaxies, folders as planets)** | Removed in v0.4 at the owner's request | **Conflicts with the owner's earlier "no space theme" instruction** | Decision needed |
| Universe | LOD, instancing, culling | Instancing, on-demand rendering, 28-children cap per level | LOD and lazy loading for 100k+ | 4 |
| Intelligence | Natural-language search with evidence | Rule-based Copilot over the index (real references only) | Full-text, embeddings, model | 5 |
| Organize | Classification, proposals with reason, approval | Regex classification, proposals with reason, approved-ID moves | Confidence calibration, conflict and risk columns, content-aware renaming | 2 / 5 |
| Storage | Usage, largest, empty folders, exact duplicates | All present | Similar images, growth over time, hardlink/sparse handling, staged hashing (AS-15) | 2 / 4 |
| Knowledge | Summaries, OCR, Q&A | None | All | 5 |
| Agents | Supervisor + specialists, typed state machine | None | All | 6 |
| Security | Canonical paths, link handling, CSP, typed IPC | Partial (see audit) | AS-04, AS-05, AS-06 | 2 |
| Packaging | Windows installer, SBOM, CI | SBOM (manual) | CI, installer | 2 / 8 |
| Design | Graphite + midnight blue, violet/cyan accents | Charcoal + orange (approved by the owner in v0.4) | **Palette change conflicts with the approved look** | Decision needed |
