# Open-source research

Licence, last push and archive state come from the GitHub REST API on 2026-12-11. **I did not read these projects' source**, so "relevant modules" and quality judgements are not filled in; treat any statement about internals as unverified until someone reads the code. "NOASSERTION/NONE" means GitHub could not detect a licence; check the repository's own files before reuse.

| Repository | Licence (API) | Last push | Notes | Decision |
|---|---|---|---|---|
| [spacedriveapp/spacedrive](https://github.com/spacedriveapp/spacedrive) | Apache-2.0 | 2026-12-07 | Rust file indexer/explorer | Research further (indexing design) |
| [files-community/Files](https://github.com/files-community/Files) | MIT | 2026-12-10 | C# Windows explorer | Reference for Windows UX |
| [kimlimjustin/xplorer](https://github.com/kimlimjustin/xplorer) | AGPL-3.0 | 2026-06-25 | | Reference only (AGPL) |
| [filebrowser/filebrowser](https://github.com/filebrowser/filebrowser) | Apache-2.0 | 2026-07-31 | **Archived** | Reject |
| [doublecmd/doublecmd](https://github.com/doublecmd/doublecmd) | GPL-2.0 | 2026-12-10 | Pascal | Reference only |
| [qarmin/czkawka](https://github.com/qarmin/czkawka) | NOASSERTION | 2026-12-07 | Duplicates, similar images | Research: check licence files; candidate as external tool |
| [windirstat/windirstat](https://github.com/windirstat/windirstat) | GPL-3.0 | 2026-12-11 | Treemap | Reference only |
| [KDE/filelight](https://github.com/KDE/filelight) | NONE | 2026-12-10 | Radial view | Reference only |
| [adileo/squirreldisk](https://github.com/adileo/squirreldisk) | AGPL-3.0 | 2026-10-18 | Sunburst | Reference only |
| [sahib/rmlint](https://github.com/sahib/rmlint) | GPL-3.0 | 2026-11-12 | Duplicates | Reference only |
| [tfeldmann/organize](https://github.com/tfeldmann/organize) | MIT | 2026-12-01 | Rule engine (Python) | Adapt ideas: rule file format |
| [electleaf/Desktop-Janitor](https://github.com/electleaf/Desktop-Janitor) | NONE | 2026-06-23 | | Reject unless licence clarified |
| [EwertonDCSilv/files-organizer](https://github.com/EwertonDCSilv/files-organizer) | NOASSERTION | 2026-07-26 | | Research licence first |
| [vamshimorlawar/deskpilot](https://github.com/vamshimorlawar/deskpilot) | MIT | 2026-08-18 | | Research further |
| [mrdoob/three.js](https://github.com/mrdoob/three.js) | MIT | 2026-12-10 | **In use** (r170) | Adopt (already) |
| [pmndrs/react-three-fiber](https://github.com/pmndrs/react-three-fiber) | MIT | 2026-12-08 | | Adopt if the app moves to React (M3) |
| [pmndrs/drei](https://github.com/pmndrs/drei) | MIT | 2026-12-08 | | With R3F |
| [BabylonJS/Babylon.js](https://github.com/BabylonJS/Babylon.js) | Apache-2.0 | 2026-12-10 | | Reject: would replace working three.js code |
| [d3/d3](https://github.com/d3/d3) | ISC | 2026-11-23 | | Optional for 2D charts |
| [jacomyal/sigma.js](https://github.com/jacomyal/sigma.js) | MIT | 2026-11-27 | 2D WebGL graphs | Research for 100k-node graphs |
| [vasturiano/3d-force-graph](https://github.com/vasturiano/3d-force-graph) | MIT | 2026-11-27 | | Not needed now (own force layout works) |
| [tauri-apps/tauri](https://github.com/tauri-apps/tauri) | Apache-2.0 | 2026-12-11 | | Candidate desktop runtime (see ADR-001) |
| [Byron/jwalk](https://github.com/Byron/jwalk) | MIT | 2026-08-05 | **Archived** | Prefer `walkdir` or `ignore` crates (verify) |
| [notify-rs/notify](https://github.com/notify-rs/notify) | NONE (check files) | 2026-12-09 | File watching | Candidate |
| [BLAKE3-team/BLAKE3](https://github.com/BLAKE3-team/BLAKE3) | Apache-2.0 | 2026-12-01 | Fast hashing | Candidate |
| [asg017/sqlite-vec](https://github.com/asg017/sqlite-vec) | Apache-2.0 | 2026-05-18 | Vector search in SQLite | Candidate (M4) |
| [ollama/ollama](https://github.com/ollama/ollama) | MIT | 2026-12-11 | Local LLM runtime | Optional (M4) |
| [docling-project/docling](https://github.com/docling-project/docling) | MIT | 2026-12-10 | Document parsing | Candidate (M4) |
| [affaan-m/ECC](https://github.com/affaan-m/ECC) | MIT | 2026-12-10 | Claude Code skills | Not installed; review hooks before any use |

Not checked: SQLite FTS5 (part of SQLite), Transformers.js, Sentence Transformers, FastEmbed, LanceDB, Tika, PyMuPDF (AGPL, unverified), Tesseract, ExifTool, ripgrep, Motion, Anime.js, GSAP, Radix, shadcn/ui. Design galleries (Uiverse, Kombai, UI/UX Pro Max) were not reviewed.

GPL/AGPL projects are listed as reference only: copying their code would bind AtlasSpace to that licence, and no licence has been chosen yet.
