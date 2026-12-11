# Open-source research

**Method (2026-12-11):** licence and activity from the GitHub REST API; for the projects flagged in the brief, the licence files themselves were read (see [LICENSE_REVIEW.md](LICENSE_REVIEW.md)). **Source code was not read** for any project, so the "Use for AtlasSpace" column is a plan, not a verified module path. "NOASSERTION/NONE" means GitHub could not detect a single licence.

Decision key: **Adopt** (use as a dependency), **Adapt** (reimplement the idea, no code copied), **Study**, **Reject**.

## File management and storage

| Repository | Licence | Last push | Use for AtlasSpace | Cost | Decision |
|---|---|---|---|---|---|
| [spacedriveapp/spacedrive](https://github.com/spacedriveapp/spacedrive) | Apache-2.0 since 2026-08-21 (FSL before, AGPL earlier) | 2026-12-07 | Indexing and content-addressed storage design | Large Rust codebase | Study (only post-`bcc124765c` code if ever reused) |
| [files-community/Files](https://github.com/files-community/Files) | MIT | 2026-12-10 | Windows explorer UX: tabs, tags, previews | C#/WinUI, not our stack | Study |
| [tagspaces/tagspaces](https://github.com/tagspaces/tagspaces) | AGPL-3.0 / commercial | 2026-12-06 | Sidecar tag files idea | – | Study, no code |
| [qarmin/czkawka](https://github.com/qarmin/czkawka) | MIT (core, cli, gui); GPL-3.0 (krokiet, cedinia) | 2026-12-07 | Staged duplicate hashing, similar images | Rust | Adapt from MIT `czkawka_core` only |
| [KDE/filelight](https://github.com/KDE/filelight) | GPL-2.0/3.0 | 2026-12-10 | Radial usage chart (already built in 2D) | – | Study |
| [doublecmd/doublecmd](https://github.com/doublecmd/doublecmd) | GPL-2.0 | 2026-12-10 | Dual-pane operations | – | Study (the brief's `DoubleCommander/doublecmd` URL does not exist) |
| [windirstat/windirstat](https://github.com/windirstat/windirstat) | GPL-3.0 | 2026-12-11 | Treemap (already built) | – | Study |
| [jessek/hashdeep](https://github.com/jessek/hashdeep) | Public domain + Tiger code terms | 2025-09-20 | Hash audit mode | – | Study |
| [ajeetdsouza/zoxide](https://github.com/ajeetdsouza/zoxide) | MIT | 2026-12-03 | "Frecency" ranking for recent folders | Small | Adapt |
| [sahib/rmlint](https://github.com/sahib/rmlint) | GPL-3.0 | 2026-11-12 | Duplicate heuristics | – | Study |
| [filebrowser/filebrowser](https://github.com/filebrowser/filebrowser) | Apache-2.0 | archived | – | – | Reject (archived) |

## AI-powered organization

| Repository | Licence | Last push | Use for AtlasSpace | Decision |
|---|---|---|---|---|
| [tfeldmann/organize](https://github.com/tfeldmann/organize) | MIT | 2026-12-01 | Declarative rule file format | Adapt |
| [QiuYannnn/Local-File-Organizer](https://github.com/QiuYannnn/Local-File-Organizer) | MIT (code; models separate) | 2024-10-21 (inactive) | Local model classification flow | Study |
| [jakecyr/file-organizer](https://github.com/jakecyr/file-organizer) | MIT | 2026-12-11 | | Study |
| [vamshimorlawar/deskpilot](https://github.com/vamshimorlawar/deskpilot) | MIT | 2026-08-18 | | Study |
| [electleaf/Desktop-Janitor](https://github.com/electleaf/Desktop-Janitor) | none detected | 2026-06-23 | | Reject (no licence) |
| [EwertonDCSilv/files-organizer](https://github.com/EwertonDCSilv/files-organizer) | NOASSERTION | 2026-07-26 | | Study only after licence check |
| [ollama/ollama](https://github.com/ollama/ollama) | MIT | 2026-12-11 | Optional local model runtime (external process) | Adopt later (M4), optional |
| [ggml-org/llama.cpp](https://github.com/ggml-org/llama.cpp) | MIT | 2026-12-11 | Embedded alternative to Ollama | Study |
| [microsoft/onnxruntime](https://github.com/microsoft/onnxruntime) | MIT | 2026-12-11 | Small embedding models in-process | Study (M4) |
| [AnswerDotAI/RAGatouille](https://github.com/AnswerDotAI/RAGatouille) | Apache-2.0 | 2025-05-17 | ColBERT retrieval | Reject for now (heavy Python stack, slowing activity) |
| [docling-project/docling](https://github.com/docling-project/docling) | MIT | 2026-12-10 | PDF/DOCX text extraction | Study (M4) |
| [tesseract-ocr/tesseract](https://github.com/tesseract-ocr/tesseract) | Apache-2.0 | 2026-12-10 | Optional OCR for screenshots | Study (M4) |

## 3D and visualization

| Repository | Licence | Last push | Use for AtlasSpace | Decision |
|---|---|---|---|---|
| [mrdoob/three.js](https://github.com/mrdoob/three.js) | MIT | 2026-12-10 | Renderer (in use, r170) | **Adopted**; vendor the file (AS-04) |
| [pmndrs/react-three-fiber](https://github.com/pmndrs/react-three-fiber) | MIT | 2026-12-08 | Only if the UI moves to React | Study (Phase 3) |
| [pmndrs/drei](https://github.com/pmndrs/drei) | MIT | 2026-12-08 | With R3F | Study |
| [vasturiano/3d-force-graph](https://github.com/vasturiano/3d-force-graph) | MIT | 2026-11-27 | Own force layout already works and is tested for determinism | Study |
| [vasturiano/r3f-forcegraph](https://github.com/vasturiano/r3f-forcegraph) | MIT | 2025-07-03 | | Study |
| [vasturiano/react-force-graph](https://github.com/vasturiano/react-force-graph) | MIT | 2026-11-27 | | Study |
| [d3/d3](https://github.com/d3/d3) | ISC | 2026-11-23 | 2D charts if they grow | Study |
| [apache/echarts](https://github.com/apache/echarts) | Apache-2.0 | 2026-12-10 | Alternative for storage charts | Study |
| [jacomyal/sigma.js](https://github.com/jacomyal/sigma.js) | MIT | 2026-11-27 | Large 2D graphs (100k nodes) | Study |
| [juliangarnier/anime](https://github.com/juliangarnier/anime) | MIT | 2026-12-08 | Motion | Study (CSS + own easing work today) |
| [motiondivision/motion](https://github.com/motiondivision/motion) | MIT | 2026-12-11 | Motion with React | Study (Phase 3) |
| [BabylonJS/Babylon.js](https://github.com/BabylonJS/Babylon.js) | Apache-2.0 | 2026-12-10 | Would replace working three.js code | Reject |

## Native desktop and processing (for the Tauri path, ADR-001)

| Repository | Licence | Last push | Use | Decision |
|---|---|---|---|---|
| [tauri-apps/tauri](https://github.com/tauri-apps/tauri) | Apache-2.0 (API detection) | 2026-12-11 | Desktop shell with capability permissions | Adopt if ADR-001 approved |
| [BurntSushi/walkdir](https://github.com/BurntSushi/walkdir) | Unlicense OR MIT | 2026-12-09 | Directory walking | Adopt (Rust path) |
| `ignore` crate (in [BurntSushi/ripgrep](https://github.com/BurntSushi/ripgrep)) | Unlicense OR MIT | 2026-11-24 | Parallel walking with exclusions | Study vs walkdir |
| [BurntSushi/ripgrep](https://github.com/BurntSushi/ripgrep) | Unlicense OR MIT | 2026-11-24 | Content search | Study (FTS5 may be enough) |
| [notify-rs/notify](https://github.com/notify-rs/notify) | CC0-1.0 (`notify` crate) | 2026-12-09 | File watching | Adopt (Rust path) |
| [BLAKE3-team/BLAKE3](https://github.com/BLAKE3-team/BLAKE3) | Apache-2.0 (API) | 2026-12-01 | Faster hashing | Adopt (Rust path) |
| [asg017/sqlite-vec](https://github.com/asg017/sqlite-vec) | Apache-2.0 (API) | 2026-05-18 | Vector search in SQLite | Study (M4) |
| [quickwit-oss/tantivy](https://github.com/quickwit-oss/tantivy) | MIT | 2026-12-10 | Full-text engine | Study (only if FTS5 is too slow) |
| [Byron/jwalk](https://github.com/Byron/jwalk) | MIT | archived | | Reject (archived) |

## Development and UI

| Repository | Licence | Last push | Use | Decision |
|---|---|---|---|---|
| [affaan-m/ECC](https://github.com/affaan-m/ECC) | MIT | 2026-12-10 | Claude Code skills | Not installed; hooks must be reviewed first |
| [nextlevelbuilder/ui-ux-pro-max-skill](https://github.com/nextlevelbuilder/ui-ux-pro-max-skill) | MIT | 2026-12-10 | Design guidance skill | Study |
| [shadcn-ui/ui](https://github.com/shadcn-ui/ui) | MIT | 2026-12-10 | Components (React path) | Study (Phase 3) |
| [radix-ui/primitives](https://github.com/radix-ui/primitives) | MIT | 2026-12-11 | Accessible primitives (React path) | Study (Phase 3) |
| uiverse.io, kombai.com | Site terms, not checked | – | Visual reference | Reference only |

## Additional projects found
None added beyond the brief's list in this pass; a wider search is a Phase 2 task.


## Phase 3 revisit (2026-12-11): what to reuse, and how
Licences from the GitHub licence API on this date. Approach-level notes from each project's README and documentation; **source code was not read**, so module-level reuse is still unverified.

| Project | Licence | Idea taken (no code copied) | Where |
|---|---|---|---|
| files-community/Files | MIT | Tabs per folder, side inspector, conflict prompt with Skip / Keep both, activity list for long operations | Explorer layout and `fs.plan` |
| spacedriveapp/spacedrive | Apache-2.0 since 2026-08-21 (FSL and AGPL before) | Library index separate from the file system; jobs with progress and cancel | `Store.run` jobs; Phase 4 index |
| qarmin/czkawka (core MIT) | MIT core | Staged duplicate search: size, then partial hash, then full hash | Phase 4 task 4 |
| tagspaces/tagspaces | AGPL-3.0 | Tags kept outside the files (sidecar idea), reference only | Phase 5 tagging design |
| QiuYannnn/Local-File-Organizer | MIT | Local model proposes names and folders; user reviews before anything moves | Phase 5, through `fs.plan` |
| vasturiano/3d-force-graph | MIT | Force-directed 3D graph on three.js | Phase 4 task 6 (compare before adopting) |
| BurntSushi/ripgrep | Unlicense OR MIT | Fast parallel walking with ignore rules; time and count budgets | `fs.walk` budgets; Rust path in Phase 7 |
| affaan-m/ECC | MIT | Development workflow skills; not installed | – |
| nextlevelbuilder/ui-ux-pro-max-skill | MIT | Design guidance (contrast, spacing, motion rules); not installed | UI_UX_DESIGN_SYSTEM |
