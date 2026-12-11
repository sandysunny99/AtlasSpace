# Dependency licences

| Component | Version | Used by | How | Licence | Notes |
|---|---|---|---|---|---|
| Python standard library | 3.12 | scanner, tests | Runtime | PSF-2.0 | Not redistributed |
| three.js | r170 (0.170.0) | app | bundled `app/vendor/three.module.min.js` (npm tarball, sha512 verified) | MIT | See THIRD_PARTY_NOTICES |
| Python standard library | 3.12 | explorer server (`http.server`, `ctypes`, `secrets`) | Runtime | PSF-2.0 | Not redistributed |
| Windows shell32 `SHFileOperationW` | OS | Recycle Bin | Called at runtime | Part of Windows | Not redistributed |
| Playwright (Python) | 1.58.0 (pinned in CI) | browser tests, screenshots | Dev/test only, not shipped | Apache-2.0 (installed package metadata) | Downloads Chromium in CI |
| ruff | 0.16.3 (pinned in CI) | lint | Dev only | MIT (installed package metadata) | – |

There are no package manifests or lockfiles: the scanner uses only the standard library and the app has no build step. SBOM: [`sbom.cdx.json`](sbom.cdx.json).
