# Architecture

AtlasSpace is a local Python server plus a browser UI. Business logic lives in Python modules with no browser coupling, so a desktop shell can host the same backend later (ADR-007).

```mermaid
flowchart LR
  subgraph Browser["Browser (127.0.0.1 only)"]
    UI[app/explorer.html + explorer.js<br>explorer, inspector, palette, activity]
    SNAP[app/index.html<br>spatial snapshot, three.js]
  end
  subgraph Server["atlasspace/server.py (stdlib http.server)"]
    SEC[Security gate<br>Host check, session cookie,<br>Origin + CSRF on writes, JSON only]
    API[JSON API<br>list, stat, size, preview, raw, search,<br>plan, copy, move, rename, mkdir, trash, undo, jobs]
  end
  subgraph Core["atlasspace/fs.py (filesystem service)"]
    POL[Policy<br>approved roots, name rules,<br>no links, protected names]
    OPS[Operations<br>chunked copy, checked rename,<br>Recycle Bin, conflicts]
    JOB[Jobs<br>progress, cancel]
    JNL[(Journal + favorites<br>~/.atlasspace)]
  end
  SCN[scanner/*.py<br>read-only scan, analysis,<br>approved moves] --> SNAP
  UI --> SEC --> API --> POL --> OPS
  API --> JOB --> OPS
  OPS --> JNL
```

## Layers
| Layer | Module | Knows about the browser? | Future home |
|---|---|---|---|
| Presentation | `app/explorer.*`, `app/index.html` | Yes | Tauri webview (same files) |
| Local API + security gate | `atlasspace/server.py` | HTTP only | Tauri sidecar or IPC commands |
| Filesystem service, policy, jobs, journal | `atlasspace/fs.py` | No | Same module, or ported to Rust behind the same API |
| Scan and analysis | `scanner/*.py`, run by `atlasspace/spatial.py` for the live spatial view | No | Indexer service |
| File index, storage, duplicates | `atlasspace/index.py` (SQLite) | No | Same, shared with AI services |
| AI services, agents | not built | – | Interfaces below |

## Security model (Phase 3)
| Threat | Control | Test |
|---|---|---|
| Another site calling the API (CSRF) | SameSite=Strict HttpOnly cookie; writes need `X-AtlasSpace-CSRF` (only readable same-origin) and a same-origin `Origin`; `Sec-Fetch-Site` cross-site refused; JSON content type required | `test_server.Security` |
| DNS rebinding | Exact `Host` header (`127.0.0.1:<port>` or `localhost:<port>`), else 421 | `test_wrong_host_is_refused` |
| Exposure to the network | Binds 127.0.0.1 only; no option to change it | – |
| CORS | No CORS headers at all | `test_no_cors_headers` |
| Path traversal | Paths are (root id, relative path); every component checked (`..`, `:`, reserved names, control characters) | `test_traversal_and_bad_names` |
| Link / junction escape | A path is refused unless `realpath` equals the literal path, so no component may be a link | `test_junction_is_shown_but_not_followed` |
| System and credential folders | Roots that are or contain Windows, Program Files or ProgramData are refused; `.ssh`, `.gnupg`, `.aws`, `AppData` and similar are hidden and refused | `test_system_roots_refused`, `test_protected_folders_hidden_and_refused` |
| Data loss | No overwrite ever; copy writes to a temp name then renames; delete only via Recycle Bin with confirmation; move/rename undo with the same checks | `test_copy_conflicts_and_progress`, `test_move_and_undo` |
| XSS from file names or contents | UI builds DOM with `textContent` only; strict CSP (`script-src 'self'`, no inline); raw image responses carry `default-src 'none'`; SVG is never served raw | `test_explorer_never_parses_data_as_html` |
| Shell execution | No endpoint runs commands. `/api/open` hands one file to its Windows app (`os.startfile`) only for passive document and media types (allowlist), never programs, scripts, shortcuts, archives, web pages, SVG or macro or legacy Office files, never links or online-only files, and only with `confirm` plus the CSRF checks | `tests/test_open.py` |
| Cloud placeholders | Online-only files are never opened (no preview, no copy) | – |

## ADR-007: desktop packaging (decided: stay browser + Python for now)
Owner decision 2026-12-11: keep the browser + Python architecture through Phase 6; evaluate Tauri in Phase 7.

Figures below are qualitative. Installer sizes and memory use were **not measured** for AtlasSpace; they are typical ranges reported by each project and are **unverified** here.

| Option | App size | Memory | Native file access | Security model | AI integration | Packaging effort | Fit |
|---|---|---|---|---|---|---|---|
| Browser + Python (today) | Smallest (no runtime bundled) | Browser tab + Python | Full, via Python | Must defend the local HTTP port (done above) | Python ecosystem directly | None, but needs Python installed | Now |
| Tauri + Python sidecar | Small shell + bundled Python (PyInstaller or embeddable) | Webview + Python | Full, via sidecar | IPC instead of open port; capability allow-lists | Python ecosystem | Medium: sidecar signing, two processes | **Recommended for Phase 7** |
| Tauri + Rust backend | Smallest native app | Lowest | Full, native | Strongest (typed commands) | Rust bindings for llama.cpp/ONNX; Python-only libraries lost | High: rewrite `fs.py` and scanner | Later, module by module |
| Electron | Large (bundles Chromium) | Highest | Full, via Node | Needs careful isolation settings | Node or Python sidecar | Medium | Not preferred |
| PySide6 (Qt) | Large (Qt runtime) | Medium | Full | No web surface | Python directly | Medium; UI rewrite in Qt | Not preferred (would discard the web UI) |

Why the sidecar route: it reuses every tested Python module and the web UI unchanged, and replaces the riskiest part (a localhost HTTP port) with app-private IPC. Hot paths (hashing, walking) can move to Rust later behind the same interface.

## Interfaces prepared for AI and agents (not implemented)
Each future capability is a Python service that returns **proposals**, never performs changes. Proposals go through `fs.plan()` and the same Policy before the user approves them in the UI.

| Interface | Input | Output |
|---|---|---|
| `classify(entries)` | entries from `fs.entry` | category, tags, confidence, evidence |
| `search_semantic(query, root, path)` | text | ranked entries with the matching passage |
| `summarize(path)` | one file (not cloud-only, not sensitive) | summary with source offsets |
| `propose_organization(root, path)` | folder | list of `{op, items, dest, reason}` for `fs.plan` |
| Atlas Supervisor | user request | calls the above, merges proposals, never calls `do_*` directly |

Candidate building blocks to evaluate in Phase 5: SQLite FTS5 (stdlib `sqlite3`), sqlite-vec, Ollama or llama.cpp for local models, a small local embedding model. Each needs a licence check (models separately from runtimes).

## Graph library
See [ADR-008](ADR-008-graph-library.md): keep the in-house three.js graph for now.

## Galaxy mode
Deferred, not removed (owner decision 2026-12-11). The earlier galaxy view was already removed from the snapshot app in v0.4, so there is no partial implementation to preserve; the old `#galaxy` link still redirects to the 3D landscape. It is listed as an experiment in the roadmap, to be built only if it shows a usability benefit over the landscape and graph views.
