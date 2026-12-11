# Known limitations (after Phase 3)

## Explorer
- Runs as a local server plus a browser tab, not yet a desktop app (Tauri planned for Phase 7, see ARCHITECTURE ADR-007). Needs Python 3.12+.
- Files open in their Windows app only for documents, pictures, audio and video (see `fs.OPEN_EXTS`). Programs, scripts, shortcuts, archives, web pages, SVG, macro-enabled and legacy Office files (.doc, .xls, .ppt) are refused. Opening was tested with the launcher replaced; a real app start was not automated.
- Moves across drives are refused; copy, then recycle the original.
- Recycle Bin is Windows-only; restoring is done in the Windows Recycle Bin (undo of a recycle is not offered).
- Undo covers move, rename, copy and new folder, from the history panel. It refuses when something has changed since.
- Previews: text (first 64 KB) and images (PNG, JPEG, GIF, WebP, BMP up to 50 MB). No PDF, Office, video or audio preview yet. SVG is never previewed (it can contain scripts).
- Search matches file names under the current folder, stops at 300 results or 4 seconds, and says so. No content search yet.
- Folder size stops after 4 seconds on very large trees and labels the result as a minimum.
- List view scrolls virtually (only visible rows are drawn). Grid view still renders the first 2,000 cards, then "Show all".
- A folder lists at most 50,000 items (the status bar says when it has more). Opening a 50,000-item folder took about 2.4 s on the owner's laptop, most of it in the server reading file details.
- No file-system watching: the view refreshes after your own operations, on F5 and when the window regains focus.
- Links and junctions are shown but never followed; they cannot be renamed, moved or recycled from AtlasSpace.
- Not tested with screen readers, in Firefox or Safari, on macOS or Linux, with network drives or with paths over 260 characters.

## Storage and duplicates (Phase 4)
- The index is built on request (Re-index); it does not watch for changes. Results say when they were indexed.
- Exact duplicates only. Empty files, online-only files and files with sensitive names are never compared.
- Duplicates are found within one location, not across locations.
- The panel shows the 200 groups that free the most space.

## Spatial view from the explorer
- Built on request, for all locations at once; it does not refresh by itself. A full build re-reads every folder (the duplicate hash cache is kept between builds).
- It is the same snapshot app: at most 24,000 files are shown in it, and sensitive file names stay hidden.

## Scanner and snapshot view
- Classification uses file and folder names only; accuracy has not been measured.
- Exact duplicates only (SHA-256); no similar images or documents.
- 3D needs WebGL; without it, the 2D views still work.
- The snapshot app shows at most 24,000 files and 28 children per folder level.
- Single 160 KB HTML file for the snapshot app: hard to maintain in parts.
