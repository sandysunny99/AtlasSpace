# Build and setup

Requirements: Python 3.12+ (standard library only), a modern browser with WebGL. Windows is the tested platform.

## Scan and view
```powershell
python -I scanner/scan_universe.py out "C:\Users\me\Downloads"
python -I scanner/analyze_universe.py out
copy out\universe_data.json app\data.json
python -I -m http.server 8000 --bind 127.0.0.1 --directory app
```
`out/REPORT.md` summarises the scan. Analysis re-uses `out/hash_cache.json` on later runs.

## Moving files (optional, explicit)
1. Review `out/proposed_movement_manifest.csv` (or the app's Organization Review).
2. Put the IDs you approve, one per line, in a text file.
3. Dry run, then run:
```powershell
python -I scanner/apply_moves.py out approved.txt --dry-run
python -I scanner/apply_moves.py out approved.txt
# undo: moves each listed ID back to where it was, with the same checks
python -I scanner/apply_moves.py out approved.txt --undo --dry-run
python -I scanner/apply_moves.py out approved.txt --undo
```
Every attempt is appended to `out/movement_log.csv` with `from` and `to`.

## Tests
```powershell
python -I -m unittest discover -s tests -v
```
