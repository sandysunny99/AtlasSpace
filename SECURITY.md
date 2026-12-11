# Security policy

## Reporting
Please open a private security advisory on this repository (Security → Report a vulnerability) rather than a public issue.

## Design guarantees in v0.1
- The scanner reads directory metadata only; it does not open file contents (except read-only SHA-256 hashing of duplicate candidates, which skips cloud-only and sensitive-named files).
- Symlinks and junctions are not followed.
- There is no delete operation. Moves need an explicit list of approved IDs, refuse to overwrite, refuse other drives and destinations outside the scanned roots, re-check size and mtime, and are logged.
- The app is read-only and runs locally. It loads only files from its own folder (Content-Security-Policy: self).

## Known gaps
See [docs/SECURITY_THREAT_MODEL.md](docs/SECURITY_THREAT_MODEL.md).
