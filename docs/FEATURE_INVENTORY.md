# Feature inventory (v0.1)

Status key: **Verified** (tested here) · **Implemented, unverified** · **Partial** · **Not implemented** · **Planned**.

| Feature | Status | Notes |
|---|---|---|
| Folder navigation (in app) | Verified | Explorer tree, breadcrumbs, search |
| Directory scanning, recursive | Verified | `os.scandir`, metadata only |
| File previews | Not implemented | App never reads file contents |
| Metadata extraction | Partial | Size, times, extension, cloud-only flag; no EXIF or document metadata |
| 3D visualization | Verified (synthetic data) | Landscape, layers, storage top view, knowledge network (three.js WebGL) |
| 2D fallback | Verified | SVG topology and radial views; used when WebGL fails |
| Storage analytics | Verified | By type, category, location; treemap and sunburst |
| Search and filtering | Verified | Name/path/topic search; focuses the 3D object |
| Categorization | Implemented, unverified for accuracy | Name/folder regex rules; no content analysis; accuracy not measured |
| Drag-and-drop | Not implemented | |
| Move | Verified | Only via `apply_moves.py` with approved IDs |
| Rename | Not implemented | By design |
| Delete | Not implemented | By design |
| Duplicate detection | Verified | Exact (SHA-256); no near-duplicates |
| Organization recommendations | Implemented | Proposed manifest; "Proposed" view in app |
| Undo / recovery | Yes | `apply_moves.py --undo` reverses logged moves with the same checks |
| Persistent app state | Verified | UI settings in `localStorage` |
| AI classification | Not implemented | "Copilot" is deterministic keyword search over the index, no LLM |
| Real OS integration | Partial | Windows attributes for cloud-only files; no file watching, no shell integration |
