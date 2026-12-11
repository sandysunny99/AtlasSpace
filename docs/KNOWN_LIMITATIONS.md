# Known limitations (v0.1)

- Not a desktop app: you run Python scripts, then open a static page.
- Classification uses file and folder names only; accuracy has not been measured.
- Exact duplicates only (SHA-256); no similar images or documents.
- 3D needs WebGL; without it, the 2D views still work.
- The app shows at most 24,000 files and 28 children per folder level (the rest are grouped).
- `analyze_universe.py` reads an optional `pending_manifest.csv` (pending curated moves); the old name `batch2_manifest.csv` is still read.
- No input validation on CLI arguments (missing arguments raise a Python error).
- Windows-first; macOS/Linux untested.
- Single 160 KB HTML file: hard to maintain and test in parts.
