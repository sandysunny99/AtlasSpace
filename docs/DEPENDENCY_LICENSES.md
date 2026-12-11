# Dependency licences

| Component | Version | Used by | How | Licence | Notes |
|---|---|---|---|---|---|
| Python standard library | 3.12 | scanner, tests | Runtime | PSF-2.0 | Not redistributed |
| three.js | r170 (0.170.0) | app | bundled `app/vendor/three.module.min.js` (npm tarball, sha512 verified) | MIT | See THIRD_PARTY_NOTICES |
| Playwright (Python) | installed locally | screenshots only | Dev tool, not in repo | Apache-2.0 (unverified version) | Not a project dependency |

There are no package manifests or lockfiles: the scanner uses only the standard library and the app has no build step. SBOM: [`sbom.cdx.json`](sbom.cdx.json).
