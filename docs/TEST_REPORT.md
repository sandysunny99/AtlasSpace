# Test report

## Phase 3 (2026-12-11)
Environment: Windows 11 (the owner's laptop), Python 3.12.10, headless Chromium through Python Playwright 1.58.0. All tests use synthetic temp folders; none touch personal folders.

| Command | Result |
|---|---|
| `python -I -W error -m unittest discover -s tests -v` | **46 tests, all pass, 1 skipped** (the Recycle Bin test, opt-in). Run twice in a row, same result |
| Same with `ATLASSPACE_TEST_TRASH=1` (`test_server`, `-k trash`) | Pass: a tiny temp file went to the Recycle Bin |
| `ruff check .` | All checks passed |
| `node --check app/explorer.js` | OK |

| Suite | Tests | What it proves |
|---|---|---|
| `test_server.Security` | 12 | Wrong Host refused (DNS rebinding); API needs the session; cross-site fetch, missing CSRF, foreign Origin and non-JSON writes refused; no CORS headers; traversal and bad names (`..`, `C:/`, `:ads`, `CON`, NUL) refused; a junction to an outside folder is listed as a link but cannot be opened, previewed, copied into or renamed; `.ssh` hidden and refused; Windows folder and drive root refused as roots; static files cannot escape `app/`; sensitive names get no preview; raw only serves images with `default-src 'none'`; `explorer.js` has no HTML or eval sinks |
| `test_server.Operations` | 11 | Unicode names (accents, CJK, emoji) list, preview and search; rename conflict, reserved and slash names refused, rename undo; copy conflict Skip leaves the existing file untouched, Keep both adds "(2)", folder copy works, byte progress reported; folder into itself refused; move and undo; copy undo needs confirmation; cancel mid-copy leaves no partial file; new folder naming; favorites persist; recycle needs confirmation and refuses a root; read-only attribute shown; a folder with a deny ACE (set with `icacls` on a temp folder) returns "no permission" |
| `test_explorer_ui` | 7 | Keyboard: End, type-ahead, Enter, arrows, Backspace, Alt+Left; text preview; F2 rename with Unicode; Ctrl+C/Ctrl+V conflict dialog → Keep both; undo from the history panel; search in subfolders; command palette; grid with thumbnails and image preview; context menu; empty, error (folder deleted while open) and retry states; sensitive preview off; folder size bars; 390 px layout has no horizontal overflow and the sidebar opens as an overlay; reduced motion cuts transitions to 1 ms; no console errors or warnings |
| `test_sensitive` | 2 | New: short words like "ead" and "tax" no longer match inside "README" or "syntax" (AS-16) |
| Earlier suites | 14 | Pipeline, mover, CLI, hostile names in the snapshot app: unchanged, still pass |

Screenshots of the explorer (synthetic folders) are in `docs/images/explorer-*.png`, produced by `ATLASSPACE_SCREENSHOTS=docs/images` with the UI tests.

## Not verified
- Screen readers (NVDA, Narrator): not tested.
- Real Windows Explorer parity: long paths over 260 characters, OneDrive online-only files and network drives were not tested in Phase 3 (OneDrive detection is the scanner's tested logic, reused).
- Firefox and Safari: not tested; Chromium only.
- Very large folders (over 2,000 items render, then "Show all"): not load-tested in the UI.
- macOS and Linux: not tested. The Recycle Bin is Windows-only.
- GitHub Actions: the workflow runs the same tests on `windows-latest`; Phase 3's CI run is reported on the pull request.

## Phase 1–2
See git history of this file for the earlier tables (6 → 14 tests; benchmarks in PERFORMANCE_BENCHMARKS.md).
