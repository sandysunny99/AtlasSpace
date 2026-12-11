# Security threat model

Assets: the user's files; the index (paths and names are personal data); the movement log.

| Threat | Today (v0.1) | Planned |
|---|---|---|
| Accidental data loss | No delete; approved-only moves; no overwrite; same drive; size/mtime re-check | Undo command; recycle bin only with approval |
| Path traversal / out-of-root writes | Destination must be inside scanned roots (`inside_roots`, normcase + abspath) | Canonicalize with `realpath` too; protected system folders list |
| Symlink / junction escape | Not followed when scanning; mover does not check if a destination folder is a link | Refuse link/junction destinations |
| Concurrent change | Size check before move; mtime after | Lock detection; journal for partial failure |
| Cloud files downloaded by accident | Recall attributes skipped for hashing | Same in native core |
| Publishing personal data | Output git-ignored; repo scanned before push | CI secret scan (gitleaks) |
| XSS from hostile file names in app | Strings escaped with `esc()` | Test with hostile names; CSP |
| Compromised CDN | Fixed: three.js bundled from the npm tarball (sha512 checked); CSP allows self only | – |
| Prompt injection via file names/contents | No model in use | Treat as data; validate model output against index; deterministic policy |
| Model-generated unsafe paths | n/a | Policy engine rejects anything not in index/roots |

Privacy: no telemetry; nothing leaves the machine except the three.js request.
