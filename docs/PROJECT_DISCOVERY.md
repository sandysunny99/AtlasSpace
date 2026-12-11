# Project discovery

The prototype was built in a private Claude project between Dec 6 and Dec 10, 2026, under the working name "ATLAS" (earlier "Digital Universe"). It was never in git.

## What was found

| File/module | Purpose | Status | Dependencies | Decision |
|---|---|---|---|---|
| `scan_universe.py` | Read-only metadata scan | Working, used on ~487k real files | Python 3.12 stdlib | Keep → `scanner/` |
| `analyze_universe.py` | Classification, duplicate hashing, reports, app data | Working | stdlib | Keep; employer name removed from rules |
| `apply_moves.py` | Approved-only moves with log | Working, used for two approved batches (1 and 2) | stdlib | Keep; hardcoded personal roots replaced by `scan_meta.json` roots |
| `curate_batch2.py` | One-off hand-curated move list | Worked once | stdlib | **Excluded**: contains personal file names and paths |
| `universe-site/index.html` | The app (v4.3) | Working | three.js r170 (CDN) | Keep → `app/index.html`; renamed to AtlasSpace |
| `universe-site/data.json` | Real index for the app | Private data | – | **Excluded** (git-ignored) |
| `universe-scan-output/*` | Real scan output, reports, move logs | Private data | – | **Excluded**; left in place, untouched |
| Earlier app versions 1.0–4.0 | Superseded prototypes | Kept only in private Claude artifact history | – | Not published |
| Reports (Claude Docs) | Design, test and change reports per version | Private | – | Summarised here; not copied |

## Kind of project
A local Python pipeline plus a static web app, also published privately as a Claude artifact. It is **not** a desktop application yet.

## Preservation
The original working folder was not modified; the public repository was assembled as a separate copy. Nothing was deleted.
