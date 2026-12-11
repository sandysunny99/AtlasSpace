# Changelog

## Unreleased — Phase 1 audit (branch `claude/atlasspace-v2-spatial-intelligence`)
- Audit with finding IDs AS-01…AS-15; AS-06 (junction escape in the mover) reproduced.
- Licence review from licence files, third-party notices, dependency list, CycloneDX SBOM.
- Benchmark script and first measurements (1k, 10k files).
- Research matrix expanded; feature gap analysis; Phase 2 plan.

## v0.1.0-baseline — 2026-12-11
- First public baseline from the private prototype ("ATLAS" 1.0 → 4.3, Dec 2026).
- Renamed to AtlasSpace (title and brand).
- `apply_moves.py` reads authorized roots from `scan_meta.json` instead of hardcoded personal paths.
- Removed an employer name from the classification rules.
- Added an end-to-end test on a synthetic folder tree.
- Excluded a one-off curation script that held personal file names, and all scan output.
