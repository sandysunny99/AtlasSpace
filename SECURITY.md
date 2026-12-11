# Security policy

## Reporting
Please open a private security advisory on this repository (Security → Report a vulnerability) rather than a public issue.

## Design guarantees
- The explorer server listens on 127.0.0.1 only, checks the Host header, needs the session cookie from its one-time launch link, and needs a CSRF token and a same-origin Origin on every write. It sends no CORS headers.
- Only folders given with `--root` are reachable. A path is refused if any part is a link or junction, contains `..`, a drive, a stream name or a reserved device name. System folders cannot be roots; credential folders (`.ssh`, `AppData`, ...) are hidden and refused.
- Nothing is ever overwritten. Delete means the Windows Recycle Bin, after confirmation. Duplicate removal re-hashes every copy first and keeps at least one.
- No endpoint runs commands. Opening a file in its app is limited to passive document and media types, after confirmation.
- The scanner and indexer read metadata; they hash only possible duplicates and never open online-only or sensitive-named files.
- Pages load only their own files (Content-Security-Policy) and build the DOM from text, never HTML.

## Known gaps
See [docs/SECURITY_THREAT_MODEL.md](docs/SECURITY_THREAT_MODEL.md).
