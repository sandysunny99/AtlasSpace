# Test and validation (2026-12-11)

Environment: Windows 11, Python 3.12.10, Node 26.12.1, headless Chromium via Python Playwright.

| Command | Exit | Result |
|---|---|---|
| `python -I -m unittest discover -s tests -v` | 0 | 6/6 pass (read-only scan, totals, duplicate, sensitive redaction, empty/generic folders, move safety) |
| `node` syntax check of the app script | 0 | OK |
| App on synthetic data, in-app Self-test (headless Chromium) | – | 16/16 checks pass; 0 console errors |
| Secret scan (pattern search over every file staged for commit) | – | No keys, tokens or personal paths found (see PUBLISH_REPORT) |

Fixes applied during validation: one test fixture used the file's real size by mistake; corrected.

## Not run
- No linter or type checker is configured (none existed). Adding `ruff` is a roadmap item.
- No dependency audit: there are no installable dependencies (stdlib + one bundled script).
- 3D frame rate: not measured in a visible window. Unverified.
- macOS/Linux: not tested. Cloud-only detection is Windows-specific.
- Large-scale run on real data (~487k files, 150 s scan) was done in the private prototype, not in this repo's tests.
